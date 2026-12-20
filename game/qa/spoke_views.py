"""Spoke. Native Frostwheel camera pairs along the reverse route."""
import argparse
import json
from math import atan2, hypot
from pathlib import Path
import shutil

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from keelturn_views import (ROOT, VERIFY, player, OPEN, LOAD, DRAW, save, sha,
                            measure, read_book, ENGINES)
from breakwater_views import GAIT
from freewheel_views import segment

INTERVALS = [3,71,36,99,5,43,2,54]
OUT = ROOT/'spoke/views'
WORLD = 'montreal'
WORK = Path('.local-check/spoke-views')
TURNS = {'entry':('a2',5.2,8.,36),'exit':('a2',-8.,8.,69),
         'finish':('a2',-8.,-18.8,136),'control':('c2',-7.2,8.,69)}
# Tick None selects the first update aimed beyond the named waypoint.
# Fixed cameras use observer X/Z and look-at X/Z on each publication.
VIEWS = {
    'entry':('entry',95,8.39,9.02,5.19,8.03),
    'start':('entry',96,8.39,9.02,5.19,8.03),
    'push':('entry',97,5.44,11.36,5.2,7.94),
    'ledge':('entry',99,5.44,11.36,5.1,7.84),
    'approach':('exit',155,-8.6,4.3,-7.7,7.9),
    'cross':('exit',159,-8.6,4.3,-8.,7.9),
    'change':('exit',160,-8.6,4.3,-8.,7.9),
    'coast':('exit',161,-8.6,4.3,-8.,7.9),
    'recover':('exit',162,-8.6,4.3,-8.,7.9),
    'pivot':('exit',164,-10.94,8.39,-8.,7.8),
    'turn':('exit',165,-10.94,8.39,-8.,7.8),
    'exit':('exit',169,-10.94,8.39,-8.,7.8),
    'leave':('exit',171,-10.94,8.39,-8.,7.54),
    'away':('exit',175,-10.94,8.39,-8.,6.6),
    'aligned':('exit',None,-8.6,4.3,-8.,7.9),
    'lane':('finish',275,-4.45,-17.05,-8.,-16.6),
    'last':('finish',279,-4.45,-17.05,-8.,-17.6),
    'together':('finish',284,-4.45,-18.44,-8.,-18.8),
    'finish':('finish',None,-4.45,-18.44,-8.,-18.8),
    'control':('control',153,-9.22,5.13,-7.1,8.05),
    'control-exit':('control',154,-9.22,5.13,-7.1,8.05),
}


def source(stage):
    return OUT.parent/'traces'/(stage+'-99.json.gz')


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
    return fixed if fixed is not None else crossing(tracks,route)['exit']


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
           arrivals={seat:path['frames'][-1]['elapsedMs'] for seat,path in tracks.items()},
           turns={route:crossing(tracks,route) for route in TURNS})
        for tag,(route,fixed,*_) in VIEWS.items():
            t=when(tracks,tag)
            seat,x,z,cursor=TURNS[route]
            f=tracks[seat]['frames'][t]
            row=existing['rows'][tag][stage] if verify else logs[stage][tag]
            bot=row['actor']
            assert all(bot[k]==f[k] for k in ('x','y','z','yaw','isMoving'))
            assert row['tick']==t and bot['id']==seat
            data=result['rows'].setdefault(tag,dict(seat=seat,route=route,pairedBy='elapsed' if fixed else 'corner',camera=observer(tag)))
            data[stage]=dict(actor=bot,tick=t,elapsedMs=f['elapsedMs'],cursor=f['cursor'],speed=f['speed'],
                             distancesMm=segment(f,x,z))
            for engine in ENGINES:
                rec=row[engine]
                label=engine+'-'+tag+'.webp'
                name=unique.setdefault(rec['sha256'],stage+'/'+label)
                file=root/name
                if not verify and name.startswith(stage+'/'):
                    file.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(WORK/stage/label,file)
                assert sha(file.read_bytes())==rec['sha256'] and rec['strong']>850, (tag, rec)
                x,y,u,v=rec['boundsLTRB']
                assert 0<x<u<640 and 0<y<v<360,(stage,tag,engine,rec)
                data[stage][engine]=dict(**{k:v for k,v in rec.items() if k!='file'},file=name)
    a,b=result['editions'].values()
    assert a['server']!=b['server'] and a['mapRevision']==b['mapRevision'] and a['chrome']==b['chrome']
    assert [a['turns'][route]['exit'] for route in TURNS]==[96,170,288,154]
    assert a['arrivals']['a2']==11271 and b['arrivals']['a2']<11271
    assert b['turns']['finish']['exit']==VIEWS['together'][1]
    assert a['arrivals']['c2']==b['arrivals']['c2']==13673
    for tag,data in result['rows'].items():
        before,after=data['before'],data['after']
        data['difference']={}
        for engine in ENGINES:
            if data['pairedBy']=='elapsed':
                assert before['elapsedMs']==after['elapsedMs']
                assert before[engine]['background']==after[engine]['background']
            one,two=(Image.open(root/x[engine]['file']).convert('RGB') for x in (before,after))
            assert one.size==two.size==(640,360)
            red,green,blue=ImageChops.difference(one,two).split()
            data['difference'][engine]=measure(ImageChops.lighter(red,ImageChops.lighter(green,blue)))
        print(tag,before['tick'],after['tick'],[d['strong'] for d in data['difference'].values()])
    for tag in ['entry','start','push','ledge','approach','cross','control','control-exit']:
        assert not any(v['pixels'] for v in result['rows'][tag]['difference'].values()),tag
    assert all(a['turns'][k]==b['turns'][k] for k in ('entry','control'))
    assert b['turns']['exit']['exit']==164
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
