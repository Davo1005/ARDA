"""Replay the two bends in the east sailmakers' loft at native post-step poses."""
import argparse
import gzip
from math import atan2, hypot
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from sailcloth_sight import ROOT, VERIFY, WORLD, player, GAIT
from wheeltrack_views import OPEN, LOAD, RENDER, save, sha, measure

# Reduce the two pixel lists on-device to keep the replay protocol small.
DRAW="""async args=>{
   const {pixels,background,support,salient} = await ("""+RENDER+""")(args);
   let l=640,t=360,r=0,b=0;
   for(const i of support){const x=i%640,y=(i/640)|0;
     l=Math.min(l,x);t=Math.min(t,y);r=Math.max(r,x+1);b=Math.max(b,y+1)}
   return {pixels,background,count:support.length,strong:salient.length,box:[l,t,r,b]};
}"""

OUT=ROOT/'keelturn/views'
ENGINES=('webgl','canvas')
# Each spectator is fixed on a walk surface. X, Y, Z, aim X/Z and stance.
LOW=(18.85,3.2,17.34,21.9,15.10,True)
TABLE=(20.1,3.2,17.52,21.75,14.95,True)
FOOT=(18.74,3.2,16.65,21.60,15.08,True)
UPPER=(19.54,5.65,18.67,22.69,19.07,True)
RETURN=(19.53,5.65,19.17,22.14,18.99,True)
VIEWS={
    'c2-entry':(1459,20,LOW),
    'a1-south':(813,20,FOOT),
    'c2-south':(1474,20,TABLE),
    'a1-ramp':(824,20,LOW),
    'c2-landing':(1588,21,RETURN),
    'a1-north':(939,21,UPPER),
    'c2-north':(1600,21,RETURN),
    'a1-return':(944,21,UPPER),
    'c1-control':(1228,21,RETURN),
}


WORLDS={
    WORLD:VIEWS,
    'yerevan':{'c2-station':(347,90,(-3.55,0,6.58,-3.49,3.26,True))},
    'marrakesh':{'a6-spawn':(569,51,(-9.36,0,-23.06,-8.37,-19.89,True))},
}


# Horizontal block coordinates from the served layouts. Rechecked on every capture.
BLOCKS={
    (WORLD,20):(21,14.22,6,.24),
    (WORLD,21):(21,19.78,6,.24),
    ('yerevan',90):(-2.8,2.6,.65,3.4),
    ('marrakesh',51):(-10.5,-19,3.25,1.4),
}


def ledger_path(world,stage):
    if world==WORLD:
        return OUT.parent/'traces'/(stage+'.json.gz')
    name='station' if world=='yerevan' else 'spawn'
    return OUT.parent/'turns'/f'{name}-{stage}.json.gz'


def read_book(path):
    data=path.read_bytes()
    if path.suffix=='.gz':
        data=gzip.decompress(data)
    doc=json.loads(data)
    return doc,dict(server=doc['server'],mapRevision=doc['mapRevision'],ledgerSha256=sha(data))


def clearance(f,b):
    # Native movement expands the axis-aligned block by 450 mm on each side.
    gaps=[abs(f[k]-b[k])-b[dim]/2-.45 for k,dim in [('x','w'),('z','d')]]
    assert max(gaps)>-1e-6
    return max(0,round(max(gaps)*1000,6))


def minimum(path,world,wall):
    block=dict(zip(('x','z','w','d'),BLOCKS[world,wall]))
    gap,t=min((clearance(f,block),f['tick']) for f in path)
    return dict(tick=t,clearanceMm=gap)


def shot_data(page,book,world):
    result={}
    for seat in sorted(set(k[:2] for k in WORLDS[world])):
        trace=book['traces'][seat]
        assert trace['model']=='fitter' and trace['activeSlot']==19
        frames=trace['frames']
        path=[]
        for tick,f in enumerate(frames):
            assert f['tick']==tick
            bot=player(seat,[f[k] for k in ('x','y','z','yaw')])
            bot.update(isMoving=f['isMoving'],team=trace['team'],wallContactSequence=f['contacts'])
            path.append(dict(tick=tick,actor=bot))
        gait=page.evaluate(GAIT,path)
        for key,(t,wall,pose) in WORLDS[world].items():
            if key[:2]!=seat:
                continue
            f=frames[t]
            actor={**path[t]['actor'],**{k:gait[t][k] for k in ('walkAmount','walkPhase')}}
            x,y,z,u,v,low=pose
            eye=player('a1' if seat[0]=='c' else 'c1',(x,y,z,atan2(u-x,v-z)),low)
            assert page.evaluate(VERIFY,[pose[:3]])==[True],(key,pose)
            assert hypot(x-f['x'],z-f['z'])>.9
            b=page.evaluate('i=>view.layout.blocks[i]',wall)
            assert tuple(b[c] for c in ('x','z','w','d'))==BLOCKS[world,wall]
            result[key]=dict(world=world,seat=seat,tick=t,wall=wall,actor=actor,camera=eye,
                             clearanceMm=clearance(f,b),
                             timeMs=4500+1000*t/60,contacts=f['contacts'],touch=f['contacts']>frames[t-1]['contacts'])
    return result


def capture(browser,stage,url,world,ledger,folder):
    book,meta=read_book(ledger)
    folder.mkdir(parents=True,exist_ok=True)
    p=browser.new_page(viewport=dict(width=640,height=360))
    p.goto(url.rstrip('/')+'/health')
    p.evaluate(OPEN)
    rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),world)
    assert rev==meta['mapRevision']
    data=shot_data(p,book,world)
    doc=dict(**meta,chrome=browser.version,rows=data)
    for engine in ENGINES:
        for key,row in data.items():
            q=dict(camera=row['camera'],actors=[row['actor']],timeMs=row['timeMs'],active=False)
            snap=p.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
            box=snap['box']
            rec=dict(pixels=snap['count'],strong=snap['strong'],boundsLTRB=box,background=snap['background'])
            save(folder,engine+'-'+key,snap['pixels'],rec)
            row[engine]=rec
            print(stage,engine,key,row['clearanceMm'],rec['strong'],box,flush=True)
    p.close()
    (folder/(world+'.json')).write_text(json.dumps(doc,indent=2)+'\n',encoding='utf8')


def compare(folder):
    out=dict(hz=60,width=640,height=360,worlds={},rows={})
    for world,views in WORLDS.items():
        records={}
        for stage in ('before','after'):
            doc=json.loads((folder/stage/(world+'.json')).read_text('utf8'))
            path=ledger_path(world,stage)
            book,meta=read_book(path)
            assert all(doc[k]==v for k,v in meta.items())
            for key,r in doc['rows'].items():
                frames=book['traces'][r['seat']]['frames']
                sample=frames[r['tick']]
                assert all(r['actor'][c]==sample[c] for c in ('x','y','z','yaw','isMoving'))
                assert r['contacts']==sample['contacts'] and r['touch']==(r['contacts']>frames[r['tick']-1]['contacts'])
                wall=r['wall']
                assert r['clearanceMm']==clearance(sample,dict(zip(('x','z','w','d'),BLOCKS[world,wall])))
                r['nearest']=minimum(frames,world,wall)
            records[stage]=doc.pop('rows')
            out['worlds'].setdefault(world,{})[stage]=doc
        a,b=out['worlds'][world].values()
        assert a['mapRevision']==b['mapRevision'] and a['server']!=b['server']
        assert a['chrome']==b['chrome'] and set(views)==records['before'].keys()==records['after'].keys()
        for key,(t,wall,pose) in views.items():
            old,new=[records[s][key] for s in ('before','after')]
            assert old['tick']==t and old['wall']==wall and old['seat']==key[:2]
            x,y,z,u,v,low=pose
            assert old['camera']==player('a1' if key[0]=='c' else 'c1',(x,y,z,atan2(u-x,v-z)),low)
            base={k:old.pop(k) for k in ('world','seat','tick','wall','timeMs','camera')}
            assert all(new.pop(k)==v for k,v in base.items())
            stats={}
            for engine in ENGINES:
                assert old[engine]['background']==new[engine]['background'],(key,engine)
                pair=[]
                for side,rec in [('before',old),('after',new)]:
                    f=folder/side/(engine+'-'+key+'.webp')
                    assert sha(f.read_bytes())==rec[engine]['sha256'] and rec[engine]['strong']>1000
                    image=Image.open(f).convert('RGB')
                    assert image.size==(640,360)
                    pair.append(image)
                r,g,b=ImageChops.difference(*pair).split()
                stats[engine]=measure(ImageChops.lighter(r,ImageChops.lighter(g,b)))
            if old['touch']:
                assert old['clearanceMm']==0 and new['nearest']['clearanceMm']>0
                assert min(v['strong'] for v in stats.values())>0
            assert not new['touch']
            assert old['touch']==(key in ('a1-south','c2-south','a1-north','c2-north','c2-station','a6-spawn'))
            out['rows'][key]=dict(**base,before=old,after=new,difference=stats)
            print(key,old['clearanceMm'],new['clearanceMm'],[v['strong'] for v in stats.values()])
    for stage in ('before','after'):
        assert len({m[stage]['server'] for m in out['worlds'].values()})==1
    return out


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['before','after','compare','verify'])
    ap.add_argument('--url')
    ap.add_argument('--world',choices=WORLDS)
    ap.add_argument('--trace',type=Path)
    ap.add_argument('--out',type=Path,default=OUT)
    args=ap.parse_args()
    if args.stage in ('compare','verify'):
        report=compare(args.out)
        path=args.out/'comparison.json'
        if args.stage=='compare':
            path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
        else:
            assert json.loads(path.read_text('utf8'))==json.loads(json.dumps(report))
    else:
        port=5081 if args.stage=='before' else 7240
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for world in ([args.world] if args.world else WORLDS):
                capture(browser,args.stage,args.url or f'http://127.0.0.1:{port}',world,
                        args.trace or ledger_path(world,args.stage),args.out/args.stage)
