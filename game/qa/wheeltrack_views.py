"""Match the live first cyan seat on the east deck exit in the two releases."""
import argparse
import gzip
import json
from math import atan2
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from clasp_views import save, sha
from frontline_render_check import OPEN
from prismline_art import LOAD, FRAME
from quillbend_views import measure

# Post-step feet and facing are the recorded world coordinates. Let the
# normal client tracker derive leg animation from the received positions.
GAIT="""async trace=>{
  const {RivalMotion}=await import('/rival-motion.js');
  const walk=new RivalMotion();
  return trace.map(({tick,x,y,z,yaw})=>{
    const timeMs=4500+1000*tick/60;
    const actor={id:'c1',team:'cyan',modelId:'fitter',activeSlot:19,
      x,y,z,yaw,grounded:true,isMoving:true,crouching:false,spawnSequence:1};
    if(tick%3===0)walk.observe(actor,timeMs);
    const {walkPhase,walkAmount}=walk.sample(timeMs);
    return {actor:{...actor,walkPhase,walkAmount},timeMs};
  });
}"""


def read(path):
    content=path.read_bytes()
    if path.suffix=='.gz':
        content=gzip.decompress(content)
    data=json.loads(content)
    assert data['mode']=='normal'
    runner=next(q for q in data['trials'] if q['team']=='cyan' and q['slot']==1)
    assert [q['tick'] for q in runner['trace']]==list(range(runner['at']+1))
    return data,runner,sha(content)


def camera(x,z,u,v,crouch=False):
    return dict(id='observer',team='amber',x=x,y=0,z=z,yaw=atan2(u-x,v-z),crouching=crouch)

VIEWS={
    18:camera(17.47,-9.45,17.23,-13.2,True),
    48:camera(15.10,-7.49,17.23,-10.12,True),
    78:camera(15.26,-5.61,17.20,-8.18,True),
    95:camera(17.41,-5.22,17.40,-8.00,True),
}
# The clean pass proves the backgrounds match at the same animation time.
# Capture the rendered image synchronously before any WebGL buffer discard.
RENDER=(FRAME.replace('({q,gpu})=>','async ({q,gpu})=>')
        .replace('],support,salient}', '''],support,salient,
    background:Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',base)),
      b=>b.toString(16).padStart(2,'0')).join('')}'''))
VALID="""c=>{
  const {x,z}=c;
  return Math.max(Math.abs(x),Math.abs(z))<view.layout.halfSize-.45 &&
    !view.layout.blocks.some(b=>Math.abs(x-b.x)<b.w/2+.45 && Math.abs(z-b.z)<b.d/2+.45)
    && (view.floorAt.heightAt.supportAt(x,z)??0)===0;
}"""


def capture(browser,url,path,folder):
    data,runner,digest=read(path)
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'montreal')
    assert data['mapRevision']==revision
    gait=page.evaluate(GAIT,runner['trace'])
    folder.mkdir(parents=True,exist_ok=True)
    records={}
    for tick,eye in VIEWS.items():
        assert page.evaluate(VALID,eye),tick
        actor=gait[tick]['actor']
        pose=runner['trace'][tick]
        assert all(actor[k]==pose[k] for k in ('x','y','z','yaw'))
        q=dict(camera=eye,actors=[actor],active=False,timeMs=gait[tick]['timeMs'])
        frame=page.evaluate(RENDER,dict(q=q,gpu=True))
        support=frame['support']
        xs,ys=[p%640 for p in support],[p//640 for p in support]
        rect=[min(xs),min(ys),max(xs)+1,max(ys)+1]
        assert len(frame['salient'])>1000 and 0<rect[0]<rect[2]<640,tick
        assert 0<rect[1]<rect[3]<360,(tick,rect)
        rec=dict(actor=actor,contacts=pose['contacts'],cursor=pose['cursor'],
                 pixels=len(support),strong=len(frame['salient']),boundsLTRB=rect,
                 background=frame['background'])
        save(folder,str(tick),frame['pixels'],rec)
        records[str(tick)]=rec
    page.close()
    return dict(server=data['server'],mapRevision=revision,traceSha256=digest,
                start=runner['from'],arrival=runner['at'],contacts=runner['contacts'],
                turn=next(p['tick'] for p in runner['trace'] if p['cursor']==runner['last']+1),
                shots=records)


def compare(out,editions):
    a,b=editions['before'],editions['after']
    assert a['mapRevision']==b['mapRevision'] and a['server']!=b['server']
    assert a['start']==b['start']
    assert a['turn']==91
    assert a['contacts']==1 and b['contacts']==0
    assert a['arrival']==108 and b['arrival']==95 and b['turn']==78
    rows={}
    for tick,eye in VIEWS.items():
        key=str(tick)
        old,new=a['shots'][key],b['shots'][key]
        assert old['background']==new['background']
        pictures=[]
        for name,record in [('before',old),('after',new)]:
            path=out/name/(key+'.webp')
            assert sha(path.read_bytes())==record['sha256']
            with Image.open(path) as img:
                assert img.size==(640,360)
                pictures.append(img.convert('RGB'))
        r,g,blue=ImageChops.difference(*pictures).split()
        delta=measure(ImageChops.lighter(r,ImageChops.lighter(g,blue)))
        assert delta['strong']>1000,tick
        dx=new['actor']['x']-old['actor']['x']
        dz=new['actor']['z']-old['actor']['z']
        rows[key]=dict(tick=tick,msAfterStart=round((tick+1)*1000/60,3),
                       camera=eye,dx=dx,dz=dz,difference=delta,
                       before=old,after=new)
    summary={n:{k:v for k,v in data.items() if k!='shots'} for n,data in editions.items()}
    report=dict(hz=60,seat='C1',editions=summary,rows=rows)
    (out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(summary)
    print([(k,v['difference']['pixels']) for k,v in rows.items()])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('routes',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        editions={key:capture(browser,url,args.routes/(key+'-seats.json.gz'),args.out/key)
                  for key,url in [('before',args.before),('after',args.after)]}
    compare(args.out,editions)


if __name__=='__main__':
    main()
