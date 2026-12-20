"""Drydock · real weather and a separate stroke-only comparison at identical clocks."""
import argparse
from base64 import b64decode
from io import BytesIO
import json
from math import atan2
from pathlib import Path
import shutil

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import breakwater_views as replay
from keelturn_views import ROOT, WORLD, OPEN, LOAD, VERIFY, ENGINES, player, sha, measure

OUT=ROOT/'drydock/views'
WORK=Path('.local-check/drydock-views')
TICKS=(303,306,311)
# A2's exact crouched observer, then standing visitors on walkable surfaces.
VIEWS={
    'entry':replay.observer('a2-rail'),
    'stairs':(21.18,3.2,14.96,22.50,17.05),
    'door':(20.18,3.2,16.94,17.9,17),
    'window':(20.75,5.65,18.83,18.1,18.78),
    'outside':(13.9,3.2,21.24,10,15),
    'ice':(-17.1,0,14.6,-19.93,13.6),
    'loft':(-17.43,1.6,-12.33,-19,-17.7),
    'hall':(1,0,1,6.95,2.76)
}

# First render intact. Only in the diagnostic repeat, omit the rain stroke.
SNAP="""async ({q,gpu})=>{
  const {canvas,depot,ctx}=view;
  const c=document.createElement('canvas');c.width=640;c.height=360;
  const reader=c.getContext('2d',{willReadFrequently:true});
  reader.globalCompositeOperation='copy';
  function draw(){
    view.movement.reset();depot.lastView=null;
    view.render(q.camera,q.actors,q.camera.yaw,q.timeMs,false,[],[],[],null);
    if(canvas.width!==640||canvas.height!==360||depot.gl.getError()||
       Boolean(view.software)===gpu)throw Error('Renderer switched');
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,640,360).data;
  }
  const digest=async pixels=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',pixels)),
    b=>b.toString(16).padStart(2,'0')).join('');
  if(gpu)view.software=null;
  view.depot=gpu?depot:null;
  const stroke=ctx.stroke;
  try {
    draw();
    const regular=draw(),image=canvas.toDataURL().split(',')[1],shelter=view.sheltered;
    let omitted=0;
    ctx.stroke=function(...args){
      if(this.strokeStyle==='#dcf5ff'){omitted++;return;}
      return stroke.apply(this,args);
    };
    const dry=draw();
    const rain=[];
    for(let j=0;j<dry.length;j+=4){
      const delta=Math.max(...[0,1,2].map(i=>Math.abs(dry[j+i]-regular[j+i])));
      if(delta)rain.push([j/4,delta]);
    }
    if(!omitted&&rain.length)throw Error('Unstable reference');
    return {image,rgba:await digest(regular),dry:await digest(dry),omitted,shelter,rain};
  }finally{view.depot=depot;delete ctx.stroke;}
}"""


def poses(page):
    route,meta=replay.path_data(replay.source('after'))
    run=route['a2']
    samples=[]
    for f in run['frames'][:TICKS[-1]+1]:
        bot=player('a2',[f[k] for k in ('x','y','z','yaw')])
        bot.update(team=run['team'],isMoving=f['isMoving'],wallContactSequence=f['contacts'])
        samples.append(dict(bot=bot,time=4500+f['ms']+f['dt']))
    gait=page.evaluate(replay.GAIT,samples)
    shots={}
    for key,pose in VIEWS.items():
        if isinstance(pose,dict):
            camera=pose
        else:
            x,y,z,u,v=pose
            camera=player('c1',(x,y,z,atan2(u-x,v-z)))
        assert page.evaluate(VERIFY,[[camera[k] for k in ('x','y','z')]])==[True],key
        for tick in TICKS:
            actor={**samples[tick]['bot'],**gait[tick]}
            shots[key+'-'+str(tick)]=dict(camera=camera,timeMs=samples[tick]['time'],
                                          actors=[actor] if key=='entry' else [])
    ref=json.loads((replay.OUT/'comparison.json').read_bytes())['rows']['a2-rail']
    assert shots['entry-306']==dict(camera=ref['camera'],timeMs=16618,actors=[ref['after']['actor']])
    return shots,meta['ledgerSha256']


def capture(stage,url,folder):
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        p.goto(url.rstrip('/')+'/health')
        p.evaluate(OPEN)
        rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
        shots,digest=poses(p)
        rows={}
        print(stage,rev,flush=True)
        for mode in ENGINES:
            unique={}
            for key,q in shots.items():
                tag=mode+'-'+key
                snap=p.evaluate(SNAP,dict(q=q,gpu=mode=='webgl'))
                raw=b64decode(snap.pop('image'))
                mask=snap.pop('rain')
                snap.update(count=len(mask),strong=sum(d>=16 for _,d in mask),
                            peak=max((d for _,d in mask),default=0))
                image=Image.open(BytesIO(raw)).convert('RGBA')
                assert sha(image.tobytes())==snap['rgba'] and image.size==(640,360)
                if snap['rgba'] not in unique:
                    path=folder/(tag+'.webp')
                    image.save(path,lossless=True,method=1)
                    unique[snap['rgba']]=path.name
                if stage=='before' and key=='entry-306':
                    original=replay.OUT/'after'/(mode+'-a2-rail.webp')
                    assert image.tobytes()==Image.open(original).convert('RGBA').tobytes()
                snap['file']=unique[snap['rgba']]
                snap['sha256']=sha((folder/snap['file']).read_bytes())
                snap['mask']=[idx for idx,_ in mask]
                rows[tag]=snap
                print(tag,snap['count'],snap['peak'],flush=True)
        report=dict(chrome=browser.version,mapRevision=rev,sourceLedger=digest,shots=shots,rows=rows)
        (folder/'run.json').write_bytes(json.dumps(report,separators=(',',':')).encode())


SIDES=('before','after')


def difference(root,row):
    images=[]
    for side in SIDES:
        rec=row[side]
        file=root/rec['file']
        assert file.resolve().is_relative_to(root.resolve())
        assert sha(file.read_bytes())==rec['sha256']
        image=Image.open(file).convert('RGBA')
        assert image.size==(640,360) and sha(image.tobytes())==rec['rgba']
        images.append(image.convert('RGB'))
        assert rec['count']==len(set(rec['mask']))==len(rec['mask'])
        assert all(0<=i<640*360 for i in rec['mask'])
        assert (rec['count']==0)==(rec['rgba']==rec['dry'])
    assert row['before']['dry']==row['after']['dry']
    r,g,b=ImageChops.difference(*images).split()
    delta=ImageChops.lighter(r,ImageChops.lighter(g,b))
    mask=set(row['before']['mask']) | set(row['after']['mask'])
    assert all(i in mask for i,d in enumerate(delta.tobytes()) if d)
    return measure(delta)


def guards(rows):
    # Local screen witnesses, pixel centres sampled in the saved 640 × 360 views.
    tests={
        'loft-header':('loft',lambda x,y:220<=x<390 and y<50+(x-210)*.067),
        'loft-post':('loft',lambda x,y:212<=x<221 and 213<=y<285),
        'ice-sill':('ice',lambda x,y:250<=x<330 and y>353),
        'outside-sign':('ice',lambda x,y:205<=x<234 and 25<=y<=99),
        'window-book':('window',lambda x,y:y>=267),
        'door-walls':('door',lambda x,y:x<155 or x>=480),
        'market-walls':('hall',lambda x,y:x<190 or x>=454)}
    return {name:{mode:sum(test(i%640,i//640)
                            for t in TICKS for i in rows[f'{mode}-{view}-{t}']['after']['mask'])
                  for mode in ENGINES} for name,(view,test) in tests.items()}


def compare(verify):
    dest=OUT/'comparison.json'
    old=replay.OUT/'after'
    if verify:
        report=json.loads(dest.read_bytes())
    else:
        runs={s:json.loads((WORK/s/'run.json').read_bytes()) for s in SIDES}
        report=dict(size=[640,360],ticks=TICKS,shots=runs['before']['shots'],editions={},rows={})
        unique={}
        for s,run in runs.items():
            assert run['shots']==report['shots']
            report['editions'][s]={k:run[k] for k in ('chrome','mapRevision','sourceLedger')}
            for tag,rec in run['rows'].items():
                if rec['rgba'] not in unique:
                    path=OUT/s/rec['file']
                    path.parent.mkdir(exist_ok=True,parents=True)
                    shutil.copyfile(WORK/s/rec['file'],path)
                    unique[rec['rgba']]=path.relative_to(OUT).as_posix()
                rec['file']=unique[rec['rgba']]
                report['rows'].setdefault(tag,{})[s]=rec
    rows=report['rows']
    assert report['editions']['before']['chrome']==report['editions']['after']['chrome']
    assert len(rows)==len(VIEWS)*len(TICKS)*len(ENGINES)
    _,meta=replay.path_data(replay.source('after'))
    assert {s['sourceLedger'] for s in report['editions'].values()}=={meta['ledgerSha256']}
    assert report['shots']['entry-306']['timeMs']==16618
    files={r[side]['file'] for r in rows.values() for side in SIDES}
    assert len(files)==len({r[s]['rgba'] for r in rows.values() for s in SIDES})
    assert files=={p.relative_to(OUT).as_posix() for p in OUT.glob('*/*.webp')}
    for mode in ENGINES:
        ref=rows[mode+'-entry-306']['before']
        assert ref['rgba']==sha(Image.open(old/(mode+'-a2-rail.webp')).convert('RGBA').tobytes())
        for key in VIEWS:
            values=[]
            for t in TICKS:
                pair=rows[f'{mode}-{key}-{t}']
                diff=difference(OUT,pair)
                if verify:
                    assert pair['diff']==json.loads(json.dumps(diff))
                else:
                    pair['diff']=diff
                a,b=pair['before'],pair['after']
                if key in ('outside','stairs'):
                    assert a['rgba']==b['rgba'] and bool(a['count'])==(key=='outside')
                if key=='entry':
                    assert a['count']>0 and b['count']==0
                values.append((a['count'],b['count']))
            print(mode,key,values)
            if key in ('door','window','ice','loft','hall'):
                assert all(a==0 and b>0 for a,b in values)
    ground=guards(rows)
    print(ground)
    assert all(sum(v.values())==0 for k,v in ground.items() if k!='outside-sign')
    if verify:
        assert report['guardPixels']==ground
    else:
        report['guardPixels']=ground
        dest.write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
    print(len(rows),'pairs',len(files),'WebPs',sum((OUT/f).stat().st_size for f in files),'bytes')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['before','after','compare','verify'])
    ap.add_argument('--url')
    args=ap.parse_args()
    if args.stage in ('before','after'):
        port=5081 if args.stage=='before' else 7241
        capture(args.stage,args.url or f'http://127.0.0.1:{port}',WORK/args.stage)
    else:
        compare(args.stage=='verify')
