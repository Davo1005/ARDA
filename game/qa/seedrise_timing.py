"""Compare Pinroll and Seedrise in foreground tabs, including the first draw after planting."""
from argparse import ArgumentParser
import json
from math import ceil, isfinite
from pathlib import Path
from statistics import median
from playwright.sync_api import sync_playwright
from seedrise_views import WORLD, OPEN, LOAD_800, ROOT, cameras

MODES = {'narrow':(360,204),'webgl':(800,450),'canvas':(640,360)}
SETUP = """async ({mode,w,h}) => {
  window.ordinary=view.scene;
  window.exhibit=(await import('/exhibit-switch.js')).showExhibit;
  view.canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
  view.smoothSmallScreens=mode==='narrow';
  if(mode==='canvas')view.depot=null;
}"""
LOOP = """async ({pose,zoom,joined,changed})=>{
  const actor={...pose,id:'kiln-camera',crouching:zoom===2};
  view.exploreMagnified=zoom===2;
  const frame=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
  await frame();
  let start=await frame();
  if(changed)exhibit(view,joined?ordinary.joinedTrayScene():ordinary);
  const switched=performance.now()-start;
  const rows=[];
  for(let i=-4; i<24; ++i){
    view.render(actor,[],actor.yaw+.035*Math.sin(i*.26),4500+i*1000/60,false);
    const submitted=performance.now();
    const next=await frame();
    if(document.visibilityState!=='visible')throw Error('hidden');
    rows.push([+(submitted-start).toFixed(3),+(next-start).toFixed(3)]);
    start=next;
  }
  const count=view.scene.meshes.find(m=>m.id==='frontline-salvage').faces.length;
  if(count!==(joined&&changed?581:621))throw Error('incorrect tray');
  return {switchMs:+switched.toFixed(3),first:rows[0],samples:rows.slice(4),
          size:[view.canvas.width,view.canvas.height],canvas:!!view.software};
}"""


def stats(values):
    values=list(values)
    return dict(n=len(values),median=round(median(values),3),p95=sorted(values)[ceil(.95*len(values))-1])


def plan():
    for iteration in range(6):
        for zoom in ((1,2) if iteration%2==0 else (2,1)):
            for side in ('repair','grow'):
                yield dict(iteration=iteration,zoom=zoom,side=side,
                           order=['before','after'] if (iteration+zoom)%2 else ['after','before'])


def summarize(mode,rows):
    assert len(rows)==24
    for row,case in zip(rows,plan()):
        assert all(row[k]==v for k,v in case.items())
        for tag in case['order']:
            b=row[tag]
            assert b['size']==list(MODES[mode]) and b['canvas']==(mode=='canvas')
            assert len(b['samples'])==24
            assert all(0<=a<=c and c>0 and isfinite(c) for a,c in [b['first'],*b['samples']])
    result={}
    for tag in ('before','after'):
        result[tag]=dict(render=stats(p[0] for r in rows for p in r[tag]['samples']),
                         interval=stats(p[1] for r in rows for p in r[tag]['samples']),
                         first=stats(r[tag]['first'][1] for r in rows),
                         sceneChange=stats(r[tag]['switchMs'] for r in rows))
    for key,index in [('renderDelta',0),('intervalDelta',1)]:
        def block(r,tag):
            return median(v[index] for v in r[tag]['samples'])
        result[key]=round(median(block(r,'after')-block(r,'before') for r in rows),3)
    return result


def capture(urls):
    data={'versions':{},'modes':{}}
    with sync_playwright() as pw:
        for mode,(w,h) in MODES.items():
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                data['browser']=browser.version
                pages={}
                for tag,url in urls.items():
                    page=pages[tag]=browser.new_page()
                    page.goto(url.rstrip('/')+'/health')
                    page.evaluate(OPEN)
                    rev=page.evaluate(LOAD_800,WORLD)
                    assert data['versions'].setdefault(tag,rev)==rev
                    page.evaluate(SETUP,dict(mode=mode,w=w,h=h))
                rows=[]
                for case in plan():
                    row=case.copy()
                    for tag in case['order']:
                        page=pages[tag]
                        page.bring_to_front()
                        row[tag]=page.evaluate(LOOP,dict(pose=cameras()[case['side']],zoom=case['zoom'],
                                                        joined=case['side']=='repair',changed=tag=='after'))
                    rows.append(row)
                summary=summarize(mode,rows)
                data['modes'][mode]=dict(rows=rows,summary=summary)
                print(mode,summary,flush=True)
    return data


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('capture','verify'))
    ap.add_argument('--before',default='http://127.0.0.1:5081')
    ap.add_argument('--after',default='http://127.0.0.1:7288')
    ap.add_argument('--output',type=Path,default=ROOT/'timing.json')
    args=ap.parse_args()
    if args.task=='capture':
        data=capture(dict(before=args.before,after=args.after))
    else:
        data=json.loads(args.output.read_bytes())
    sector=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]
    assert data['versions']=={k:sector[k] for k in ('before','after')}
    for name in MODES:
        mode=data['modes'][name]
        assert summarize(name,mode['rows'])==mode['summary']
    if args.task=='capture':
        args.output.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print('Verified 24 blocks in each of three modes')
