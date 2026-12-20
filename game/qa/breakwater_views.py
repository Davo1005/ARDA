"""Breakwater · match real irregular movement steps at the two east stair corners."""
import argparse
import json
from math import atan2, hypot
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from keelturn_views import (ROOT, VERIFY, WORLD, player, OPEN, LOAD, DRAW, save, sha,
                            measure, read_book, clearance, ENGINES)

OUT=ROOT/'breakwater/views'
INTERVALS=[3,71,36,100,5,43,2,56]
BLOCKS={
    26:dict(x=22.25,z=16.8125,w=.10,d=2.625),
    22:dict(x=23.88,z=17,w=.24,d=5.8),
}
# Native actor at tick, block, observer X,Z, fixed XZ sight point.
VIEWS={
    'c4-rail':(602,26,18.81,16.74,21.49,16.27),
    'c4-wall':(627,22,18.79,17.32,22.90,15.05),
    'a2-rail':(306,26,17.58,16.78,21.44,16.19),
    'a2-wall':(331,22,20.36,16.48,23.06,15.02)
}

# Only limb phase and amplitude come from the normal client animation.
# The actual recorded feet and heading are never interpolated.
GAIT="""async samples=>{
    const {RivalMotion}=await import('/rival-motion.js'),motion=new RivalMotion();
    return samples.map(({bot,time})=>{
        motion.observe(bot,time);
        const {walkAmount,walkPhase}=motion.sample(time);
        return {walkAmount,walkPhase};
    });
}"""


def source(stage):
    return OUT.parent/'traces'/(stage+'.json.gz')


def observer(tag):
    t,wall,x,z,u,v=VIEWS[tag]
    return player('a1' if tag.startswith('c') else 'c1',(x,3.2,z,atan2(u-x,v-z)),True)


def path_data(path):
    book,meta=read_book(path)
    assert book['intervalsMs']==INTERVALS
    tracks={}
    for seat in sorted({tag[:2] for tag in VIEWS}):
        f=book['traces'][seat]
        assert f['model']=='fitter' and f['activeSlot']==19
        time=0
        for i,p in enumerate(f['frames']):
            assert p['tick']==i and p['dt']==INTERVALS[i%8] and p['ms']==time
            time+=p['dt']
        tracks[seat]=f
    return tracks,meta


def take(url,stage,folder,path):
    tracks,meta=path_data(path)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=640,height=360))
        p.goto(url.rstrip('/')+'/health')
        p.evaluate(OPEN)
        rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
        assert rev==meta['mapRevision']
        for i,b in BLOCKS.items():
            live=p.evaluate('i=>view.layout.blocks[i]',i)
            assert all(live[k]==v for k,v in b.items())
        result=dict(**meta,chrome=browser.version,rows={})
        for seat,trace in tracks.items():
            samples=[]
            for f in trace['frames']:
                bot=player(seat,[f[k] for k in ('x','y','z','yaw')])
                bot.update(team=trace['team'],isMoving=f['isMoving'],wallContactSequence=f['contacts'])
                samples.append(dict(bot=bot,time=4500+f['ms']+f['dt']))
            gait=p.evaluate(GAIT,samples)
            for tag,(t,wall,*_) in VIEWS.items():
                if seat!=tag[:2]:
                    continue
                cam=observer(tag)
                assert p.evaluate(VERIFY,[[cam['x'],cam['y'],cam['z']]])==[True]
                bot={**samples[t]['bot'],**gait[t]}
                assert hypot(cam['x']-bot['x'],cam['z']-bot['z'])>.90
                q=dict(camera=cam,actors=[bot],timeMs=samples[t]['time'],active=False)
                row=result['rows'][tag]={'actor':bot}
                for engine in ENGINES:
                    capture=p.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
                    rec=row[engine]=dict(pixels=capture['count'],strong=capture['strong'],
                                         boundsLTRB=capture['box'],background=capture['background'])
                    save(folder,engine+'-'+tag,capture['pixels'],rec)
                    print(stage,tag,engine,rec['strong'],rec['boundsLTRB'],flush=True)
    (folder/'readings.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


def compare(root):
    stages=('before','after')
    book={}
    result=dict(intervalsMs=INTERVALS,dimensions=[640,360],editions={},rows={})
    for stage in stages:
        tracks,meta=path_data(source(stage))
        doc=json.loads((root/stage/'readings.json').read_bytes())
        rows=doc.pop('rows')
        assert all(doc[k]==v for k,v in meta.items())
        result['editions'][stage]=doc
        book[stage]=(tracks,rows)
    a,b=result['editions'].values()
    assert a['server']!=b['server'] and a['mapRevision']==b['mapRevision'] and a['chrome']==b['chrome']
    for tag,(t,wall,*_) in VIEWS.items():
        seat=tag[:2]
        blocks=BLOCKS[wall]
        data=result['rows'][tag]=dict(seat=seat,tick=t,wall=wall,camera=observer(tag),difference={})
        for stage,(tracks,rows) in book.items():
            frames=tracks[seat]['frames']
            f=frames[t]
            row=rows[tag]
            bot=row['actor']
            assert all(bot[k]==f[k] for k in ('x','y','z','yaw','isMoving'))
            gap=clearance(f,blocks)
            nearest,i=min((clearance(q,blocks),q['tick']) for q in frames)
            touch=f['contacts']>frames[t-1]['contacts']
            assert touch==(stage=='before') and (nearest==0)==touch
            data[stage]=dict(**row,clearanceMm=gap,nearestMm=nearest,nearestTick=i,touch=touch)
            data['dt']=f['dt']
            data['ms']=f['ms']+f['dt']
        for engine in ENGINES:
            pair=[]
            assert data['before'][engine]['background']==data['after'][engine]['background']
            for stage in stages:
                rec=data[stage][engine]
                path=root/stage/f'{engine}-{tag}.webp'
                assert sha(path.read_bytes())==rec['sha256'] and rec['strong']>1000
                x,y,u,v=rec['boundsLTRB']
                assert 0<x<u<640 and 0<y<v<360
                image=Image.open(path).convert('RGB')
                assert image.size==(640,360)
                pair.append(image)
            r,g,b=ImageChops.difference(*pair).split()
            diff=data['difference'][engine]=measure(ImageChops.lighter(r,ImageChops.lighter(g,b)))
            assert diff['strong']>100
        print(tag,data['after']['clearanceMm'],data['after']['nearestMm'])
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['before','after','compare','verify'])
    ap.add_argument('--url')
    ap.add_argument('--trace',type=Path)
    ap.add_argument('--out',type=Path,default=OUT)
    args=ap.parse_args()
    if args.stage in ('compare','verify'):
        payload=(json.dumps(compare(args.out),indent=2)+'\n').encode()
        dest=args.out/'comparison.json'
        if args.stage=='verify':
            assert json.loads(dest.read_bytes())==json.loads(payload)
        else:
            dest.write_bytes(payload)
    else:
        port=5081 if args.stage=='before' else 7240
        take(args.url or f'http://127.0.0.1:{port}',args.stage,args.out/args.stage,
             args.trace or source(args.stage))
