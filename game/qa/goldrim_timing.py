"""Time the Dyer's Cut carving with fixed output sizes and alternating builds."""
from argparse import ArgumentParser
import json
from math import ceil, isfinite
from pathlib import Path
from statistics import median
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/goldrim'
WORLD='marrakesh'
from airwave_views import OPEN, LOAD_800

MODES = {'narrow':(360,204),'webgl':(800,450),'canvas':(640,360)}
SETUP = """async ({mode,w,h}) => {
  view.canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
  view.smoothSmallScreens=mode==='narrow';
  if(mode==='canvas')view.depot=null;
}"""
LOOP = """async ({pose,zoom})=>{
  const actor={...pose,id:'porter',crouching:false};
  view.exploreMagnified=zoom===2;
  const frame=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
  await frame();
  let start=await frame();
  const rows=[];
  for(let i=-4; i<24; ++i){
    view.render(actor,[],actor.yaw+(pose.turn ? .018*Math.sin(i*.26):0),4500+i*40,false);
    const submitted=performance.now();
    const next=await frame();
    if(document.visibilityState!=='visible')throw Error('hidden');
    rows.push([+(submitted-start).toFixed(3),+(next-start).toFixed(3)]);
    start=next;
  }
  return {first:rows[0],samples:rows.slice(4),
          size:[view.canvas.width,view.canvas.height],canvas:!!view.software};
}"""


def stats(values):
    values=list(values)
    return dict(n=len(values),median=round(median(values),3),p95=sorted(values)[ceil(.95*len(values))-1])


def plan():
    for iteration in range(4):
        for zoom in ((1,2) if iteration%2==0 else (2,1)):
            for side in ('still','turn','step'):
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
            assert all(0<=a<=c and c>0 and isfinite(c) for a,c in [b['first'],*b['samples']]),b
    result={}
    for tag in ('before','after'):
        result[tag]=dict(render=stats(p[0] for r in rows for p in r[tag]['samples']),
                         interval=stats(p[1] for r in rows for p in r[tag]['samples']),
                         first=stats(r[tag]['first'][1] for r in rows))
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
                        z=case['zoom']
                        held=case['side']=='still'
                        drop=.055 if z==1 and held and (tag=='after' or mode=='webgl') else 0
                        pose=dict(x=8.233,y=0,z=-16.7+(.25 if case['side']=='step' else 0),
                                  yaw=3.141592653589793,exploreEyeDrop=drop,turn=not held)
                        row[tag]=page.evaluate(LOOP,dict(pose=pose,zoom=z))
                    rows.append(row)
                summary=summarize(mode,rows)
                data['modes'][mode]=dict(rows=rows,summary=summary)
                print(mode,summary,flush=True)
    return data


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('capture','verify'))
    ap.add_argument('--before',default='http://127.0.0.1:5081')
    ap.add_argument('--after',default='http://127.0.0.1:7295')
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
