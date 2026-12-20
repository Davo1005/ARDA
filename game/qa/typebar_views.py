"""Typebar · rephotograph native 60 Hz poses along the street press and deck."""
import argparse
from math import atan2, hypot
import json
from pathlib import Path
import shutil

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from keelturn_views import (ROOT, VERIFY, GAIT, player, OPEN, LOAD, DRAW, save, sha,
                            measure, read_book, ENGINES, clearance)

OUT=ROOT/'typebar/views'
WORLD='melbourne'
WORK=Path('.local-check/typebar-views')
PRESS=dict(x=4,z=15,w=3.1,d=1.2,h=1.3)
VIEWS={
    # Runner, paired step, crouched spectator X Y Z and fixed sight point X Z.
    'corner':('a5',65,7.10,0,12.78,5.68,16),
    'back':('a5',65,3.28,0,18.69,5.70,15.87),
    'along':('a5',76,6.94,0,18.27,5.80,14.90),
    'turn':('a5',112,4.54,0,10.03,5.45,13.25),
    'west':('a3',117,1.63,0,10.53,2.36,14.10),
    'deck':('c5',380,3.65,1.25,2.91,4.35,-.55),
}


def source(stage):
    return OUT.parent/'traces'/(stage+'.json.gz')


def observer(tag):
    seat,_,x,y,z,u,v=VIEWS[tag]
    return player('a1' if seat.startswith('c') else 'c1',(x,y,z,atan2(u-x,v-z)),True)


def path_data(path):
    doc,meta=read_book(path)
    assert doc['radius']==.45 and len(doc['traces'])==16
    approach,deck=doc['surfaces'][5:7]
    assert [(s['x'],s['z'],s['width'],s['depth'],s['axis'],s['startY'],s['endY'])
            for s in (approach,deck)]==[(4,-1.625,2.75,2.75,'z',0,1.25),(4,2,2.75,4.5,'z',1.25,1.25)]
    assert all(doc['blocks'][51][k]==v for k,v in PRESS.items())
    tracks={k.split('/')[0]:v for k,v in doc['traces'].items() if k.endswith('/frontline-deck')}
    assert len(tracks)==16
    for seat,trace in tracks.items():
        assert trace['model']=='fitter' and trace['activeSlot']==19
        assert trace['team']==('cyan' if seat[0]=='c' else 'amber')
        for i,p in enumerate(trace['frames']):
            assert p['tick']==i and abs(p['elapsedMs']-(i+1)*1000/60)<.001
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
        live=p.evaluate('()=>view.layout.blocks[51]')
        assert all(live[k]==v for k,v in PRESS.items())
        result=dict(**meta,chrome=browser.version,rows={})
        for tag,(seat,t,*_) in VIEWS.items():
            trace=tracks[seat]
            samples=[]
            for f in trace['frames'][:t+1]:
                bot=player(seat,[f[k] for k in ('x','y','z','yaw')])
                bot.update(team=trace['team'],isMoving=f['isMoving'],wallContactSequence=f['contacts'])
                samples.append(dict(actor=bot,tick=f['tick']))
            gait=p.evaluate(GAIT,samples)
            cam=observer(tag)
            assert p.evaluate(VERIFY,[[cam['x'],cam['y'],cam['z']]])==[True],cam
            bot={**samples[t]['actor'],**{k:gait[t][k] for k in ('walkAmount','walkPhase')}}
            assert hypot(cam['x']-bot['x'],cam['z']-bot['z'])>.90
            q=dict(camera=cam,actors=[bot],timeMs=4500+trace['frames'][t]['elapsedMs'],active=False)
            row=result['rows'][tag]={'actor':bot}
            for engine in ENGINES:
                capture=p.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
                rec=row[engine]=dict(pixels=capture['count'],strong=capture['strong'],
                                     boundsLTRB=capture['box'],background=capture['background'])
                save(folder,engine+'-'+tag,capture['pixels'],rec)
                print(stage,tag,engine,rec['strong'],rec['boundsLTRB'],flush=True)
    (folder/'readings.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())



def summary(tracks):
    return {seat:dict(last=v['frames'][-1]['tick'],contacts=v['frames'][-1]['contacts'],
                      minGapMm=min(clearance(f,PRESS) for f in v['frames']))
            for seat,v in tracks.items()}


def compare(root,verify):
    result=dict(hz=60,dimensions=[640,360],block=PRESS,editions={},rows={})
    logs={}
    manifest=root/'comparison.json'
    existing=json.loads(manifest.read_bytes()) if verify else None
    unique={}
    for stage in ('before','after'):
        tracks,meta=path_data(source(stage))
        if verify:
            doc=existing['editions'][stage]
        else:
            doc=json.loads((WORK/stage/'readings.json').read_bytes())
            logs[stage]=doc.pop('rows')
        assert all(doc[k]==v for k,v in meta.items())
        result['editions'][stage]=dict(**meta,chrome=doc['chrome'],summary=summary(tracks))
        for tag,(seat,t,*_) in VIEWS.items():
            f=tracks[seat]['frames'][t]
            row=existing['rows'][tag][stage] if verify else logs[stage][tag]
            bot=row['actor']
            assert all(bot[k]==f[k] for k in ('x','y','z','yaw','isMoving'))
            gap=clearance(f,PRESS)
            touch=f['contacts']>tracks[seat]['frames'][t-1]['contacts']
            data=result['rows'].setdefault(tag,dict(seat=seat,tick=t,camera=observer(tag)))
            data[stage]=dict(actor=bot,gapMm=gap,touch=touch)
            for engine in ENGINES:
                rec=row[engine]
                label=engine+'-'+tag+'.webp'
                name=unique.setdefault(rec['sha256'],stage+'/'+label)
                file=root/name
                if not verify and name.startswith(stage+'/'):
                    file.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(WORK/stage/label,file)
                assert sha(file.read_bytes())==rec['sha256'] and rec['strong']>1000
                x,y,u,v=rec['boundsLTRB']
                assert 0<x<u<640 and 0<y<v<360
                data[stage][engine]=dict(**{k:v for k,v in rec.items() if k!='file'},file=name)
    a,b=result['editions'].values()
    assert a['server']!=b['server'] and a['mapRevision']==b['mapRevision'] and a['chrome']==b['chrome']
    assert sum(m['contacts'] for m in a['summary'].values())==1
    assert result['rows']['corner']['before']['touch']
    assert a['summary']['a5']['minGapMm']==0
    assert min(m['minGapMm'] for m in b['summary'].values())>0
    assert sum(m['contacts'] for m in b['summary'].values())==0
    for tag,data in result['rows'].items():
        before,after=data['before'],data['after']
        data['difference']={}
        for engine in ENGINES:
            assert before[engine]['background']==after[engine]['background']
            one,two=(Image.open(root/x[engine]['file']).convert('RGB') for x in (before,after))
            assert one.size==two.size==(640,360)
            r,g,b=ImageChops.difference(one,two).split()
            data['difference'][engine]=measure(ImageChops.lighter(r,ImageChops.lighter(g,b)))
        print(tag,before['gapMm'],after['gapMm'],[d['strong'] for d in data['difference'].values()])
    assert set(unique.values())=={p.relative_to(root).as_posix() for p in root.glob('*/*.webp')}
    payload=json.dumps(result,indent=2)+'\n'
    if verify:
        assert json.loads(payload)==existing
    else:
        manifest.write_bytes(payload.encode())


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['before','after','compare','verify'])
    ap.add_argument('--url')
    ap.add_argument('--trace',type=Path)
    args=ap.parse_args()
    if args.stage in ('compare','verify'):
        compare(OUT,args.stage=='verify')
    else:
        port=5081 if args.stage=='before' else 7240
        take(args.url or f'http://127.0.0.1:{port}',args.stage,WORK/args.stage,
             args.trace or source(args.stage))
