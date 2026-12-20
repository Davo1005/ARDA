"""Freewheel · real Frostwheel runner positions at two skipped turns and the return."""
import argparse
import json
from math import atan2, hypot
from pathlib import Path
import shutil

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from keelturn_views import (ROOT, VERIFY, player, OPEN, LOAD, DRAW, save, sha,
                            measure, read_book, ENGINES)
from breakwater_views import GAIT, INTERVALS


OUT=ROOT/'freewheel/views'
WORLD='montreal'
WORK=Path('.local-check/freewheel-views')
# Seat, original waypoint X/Z, cursor and timing phase of each encounter.
TURNS={'ledge':('c2',-7.2,8.,69),'south':('c2',5.2,8.,100),'north':('c2',5.2,13.2,113),'return':('a2',5.2,8.,36)}
# Encounter, fixed tick (None = first crossing plus a step), eye X/Z and aim X/Z.
VIEWS={
    'ledge':('ledge',151,-9.22,5.13,-7.1,8.05),
    'ledge-turn':('ledge',152,-9.22,5.13,-7.1,8.05),
    'ledge-exit':('ledge',153,-4.63,5.66,-7.1,8.12),
    'approach':('south',214,8.39,9.02,5.19,8.03),
    'south':('south',215,8.39,9.02,5.19,8.03),
    'face':('south',217,4.95,11.48,5.35,8.12),
    'south-exit':('south',219,8.39,9.02,5.22,8.3),
    'align-south':('south',None,5.36,11.65,5.31,8.1),
    'entry':('north',246,5.02,9.28,5.45,13.35),
    'north':('north',247,5.02,9.28,5.45,13.35),
    'north-exit':('north',249,9.02,13.74,5.25,13.49),
    'align':('north',None,6.02,16.65,5.2,13.2),
    'return':('return',95,8.39,9.02,5.19,8.03),
    'return-turn':('return',96,8.39,9.02,5.19,8.03),
    'return-exit':('return',97,5.44,11.36,5.2,7.94),
}


def source(stage):
    return OUT.parent/'traces'/(stage+'-burst.json.gz')


def observer(tag):
    route,_,x,z,u,v=VIEWS[tag]
    return player('a1' if TURNS[route][0]=='c2' else 'c1',(x,0,z,atan2(u-x,v-z)),True)


def path_data(path):
    doc,meta=read_book(path)
    assert doc['radius']==.45
    tracks={k.split('/')[0]:v for k,v in doc['traces'].items() if k.endswith('/opposing-spawn')}
    assert tracks.keys()=={'c2','a2'}
    for seat,trace in tracks.items():
        assert trace['model']=='fitter' and trace['activeSlot']==19
        assert trace['team']==('cyan' if seat[0]=='c' else 'amber')
        elapsed=0
        for i,p in enumerate(trace['frames']):
            assert p['tick']==i and p['ms']==elapsed and p['dt']==INTERVALS[i%8]
            elapsed+=p['dt']
            assert elapsed==p['elapsedMs'] and p['grounded'] and p['contacts']==0
    return tracks,meta


def segment(f,x,z):
    # Distance to the actual horizontal segment, not an interpolated actor.
    d=f['detail']
    ax,az=d['x']-x,d['z']-z
    bx,bz=f['x']-x,f['z']-z
    dx,dz=bx-ax,bz-az
    u=max(0,min(1,-(dx*ax+dz*az)/(dx*dx+dz*dz))) if dx or dz else 0
    return [round(r*1000,6) for r in (hypot(ax,az),hypot(ax+u*dx,az+u*dz),hypot(bx,bz))]


def crossing(tracks,route):
    seat,x,z,cursor=TURNS[route]
    frames=tracks[seat]['frames']
    for f in frames:
        if f['cursor']==cursor and segment(f,x,z)[1]<75:
            assert abs(f['target']['x']-x)<1e-6 and abs(f['target']['z']-z)<1e-6
            step=f['tick']
            turn=next(p for p in frames[step+1:] if p['cursor']>cursor)
            distance=segment(f,x,z)
            return dict(tick=step,time=f['elapsedMs'],distancesMm=distance,
                        spans=min(distance[0],distance[2])>=75,
                        exit=turn['tick'],turnMs=turn['ms'])
    raise AssertionError(route)


def when(tracks,tag):
    route,fixed,*_=VIEWS[tag]
    return fixed if fixed is not None else crossing(tracks,route)['tick']+1


def take(url,stage,folder,path):
    tracks,meta=path_data(path)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=640,height=360))
        p.goto(url.rstrip('/')+'/health')
        p.evaluate(OPEN)
        rev=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
        assert rev==meta['mapRevision']
        for i in (5,6):
            live=p.evaluate('i=>view.layout.walkSurfaces[i]',i)
            assert all(live[k]==v for k,v in read_book(path)[0]['surfaces'][i].items())
        result=dict(**meta,chrome=browser.version,rows={})
        poses={}
        for seat,trace in tracks.items():
            samples=[]
            for f in trace['frames']:
                bot=player(seat,[f[k] for k in ('x','y','z','yaw')])
                bot.update(team=trace['team'],isMoving=f['isMoving'],wallContactSequence=f['contacts'])
                samples.append(dict(bot=bot,time=4500+f['elapsedMs']))
            poses[seat]=[dict(**s['bot'],**g) for s,g in zip(samples,p.evaluate(GAIT,samples),strict=True)]
        for tag,(route,*_) in VIEWS.items():
            seat=TURNS[route][0]
            t=when(tracks,tag)
            cam=observer(tag)
            assert p.evaluate(VERIFY,[[cam['x'],cam['y'],cam['z']]])==[True],cam
            bot=poses[seat][t]
            assert hypot(cam['x']-bot['x'],cam['z']-bot['z'])>.90
            q=dict(camera=cam,actors=[bot],timeMs=4500+tracks[seat]['frames'][t]['elapsedMs'],active=False)
            row=result['rows'][tag]={'actor':bot,'tick':t}
            for engine in ENGINES:
                capture=p.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
                rec=row[engine]=dict(pixels=capture['count'],strong=capture['strong'],
                                     boundsLTRB=capture['box'],background=capture['background'])
                save(folder,engine+'-'+tag,capture['pixels'],rec)
                print(stage,tag,engine,rec['strong'],rec['boundsLTRB'],flush=True)
    (folder/'readings.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


def ledge(tracks,surface):
    # The first painted rail post from the staircase authoring rule in
    # assets/worlds/montreal/scene.js. It is decorative, not a wall.
    x=surface['x']-surface['width']/2
    z=surface['z']-surface['depth']/2+.08
    assert abs(x+7)<1e-9 and abs(z-8.28)<1e-9
    frames=tracks['c2']['frames']
    dist,t=min((segment(p,x,z)[2],p['tick']) for p in frames)
    closest,at=min((segment(p,x,z)[1],p['tick']) for p in frames)
    return dict(postXZ=[round(x,2),round(z,2)],tick=t,centreMm=dist,
                segmentAt=at,segmentMm=closest)


def compare(root,verify):
    result=dict(intervalsMs=INTERVALS,dimensions=[640,360],radiusMm=75,editions={},rows={})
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
        result['editions'][stage]=dict(**meta,chrome=doc['chrome'],
           ledge=ledge(tracks,read_book(source(stage))[0]['surfaces'][5]),
           arrivals={seat:path['frames'][-1]['elapsedMs'] for seat,path in tracks.items()},
           turns={route:crossing(tracks,route) for route in TURNS})
        for tag,(route,fixed,*_) in VIEWS.items():
            t=when(tracks,tag)
            seat,x,z,cursor=TURNS[route]
            f=tracks[seat]['frames'][t]
            row=existing['rows'][tag][stage] if verify else logs[stage][tag]
            bot=row['actor']
            assert all(bot[k]==f[k] for k in ('x','y','z','yaw','isMoving'))
            assert row['tick']==t
            data=result['rows'].setdefault(tag,dict(seat=seat,route=route,pairedBy='elapsed' if fixed else 'corner',camera=observer(tag)))
            data[stage]=dict(actor=bot,tick=t,elapsedMs=f['elapsedMs'],cursor=f['cursor'],
                             distancesMm=segment(f,x,z))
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
    for route,t in zip(TURNS,(151,215,247,95)):
        assert a['turns'][route]['tick']==t and a['turns'][route]['spans']
    for tag,data in result['rows'].items():
        before,after=data['before'],data['after']
        data['difference']={}
        for engine in ENGINES:
            if data['pairedBy']=='elapsed':
                assert before['elapsedMs']==after['elapsedMs']
                assert before[engine]['background']==after[engine]['background']
            one,two=(Image.open(root/x[engine]['file']).convert('RGB') for x in (before,after))
            assert one.size==two.size==(640,360)
            r,g,b=ImageChops.difference(one,two).split()
            data['difference'][engine]=measure(ImageChops.lighter(r,ImageChops.lighter(g,b)))
        print(tag,before['tick'],after['tick'],[d['strong'] for d in data['difference'].values()])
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
