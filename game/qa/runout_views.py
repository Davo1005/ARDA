"""Runout. Frostwheel final approach and fixed controls on the two market routes."""
import argparse
import base64
import io
import json
import math
from pathlib import Path
from hashlib import sha256

from PIL import Image
from playwright.sync_api import sync_playwright

from spoke_views import WORLD
from tiller_views import (ROOT, FRAME_SIZE, STAGES, ENGINES, GAIT, OPEN, LOAD, DRAW,
                          player, query, save, read, store, encode, digest, setup,
                          verify_feet, distinct, differences)


OUT=ROOT/'runout/views'
SOURCE=Path('.local-check/runout-final')
TICKS=range(278,286)
CLOCK=[3,71,36,94,5,43,2,60]
ROUTE='a2/opposing-spawn'


def observer():
    return player('c1',(-4.45,0,-18.44,math.atan2(-8+4.45,-18.8+18.44)),True)


def tape(stage,offline=False):
    scratch=SOURCE/f'{stage}-94.json'
    path=OUT.parent/'traces'/f'{stage}-94.json.gz'
    return read(path) if offline or not scratch.exists() else json.loads(scratch.read_bytes())


def boot(browser,url,book):
    page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
    assert revision==book['mapRevision']
    page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
    for key,live in (('blocks','blocks'),('surfaces','walkSurfaces')):
        values=page.evaluate('k=>view.layout[k]',live)
        assert len(values)==len(book[key])
        assert all(row.items()<=value.items() for row,value in zip(book[key],values))
    return page


def poses(page,book):
    track=book['traces'][ROUTE]
    assert track['team']=='amber' and track['model']=='fitter' and track['activeSlot']==19
    rows=[]
    for f in track['frames']:
        actor=player('a2',[f[k] for k in ('x','y','z','yaw')])
        actor.update(grounded=f['grounded'],isMoving=f['isMoving'],wallContactSequence=f['contacts'])
        rows.append(dict(bot=actor,time=4500+f['elapsedMs']))
    gait=page.evaluate(GAIT,rows)
    return [dict(**r['bot'],**g) for r,g in zip(rows,gait,strict=True)]


def capture(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    book=tape(stage)
    result=dict(trace=digest(book),mapRevision=book['mapRevision'],server=book['server'],rows={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=boot(browser,url,book)
        result['chrome']=browser.version
        rendered=poses(page,book)
        eye=observer()
        verify_feet(page,[[eye[k] for k in ('x','y','z')]])
        batch={}
        for i,tick in enumerate(TICKS,1):
            f=book['traces'][ROUTE]['frames'][tick]
            actor=rendered[tick]
            assert math.hypot(actor['x']-eye['x'],actor['z']-eye['z'])>.9
            q=dict(camera=eye,actors=[actor],target='a2',timeMs=4500+f['elapsedMs'],active=False)
            batch[str(i)]=q
            row=result['rows'][str(i)]=dict(camera=eye,tick=tick,elapsedMs=f['elapsedMs'],actor=actor)
            for engine in ENGINES:
                shot=page.evaluate(DRAW,dict(q=q,gpu=engine=='webgl'))
                rec=row[engine]=dict(pixels=shot['count'],strong=shot['strong'],
                                     boundsLTRB=shot['box'],background=shot['background'])
                save(folder,f'{engine}-{i}',shot['pixels'],rec)
        for engine in ENGINES:
            setup(page,engine)
            samples=distinct(page,batch)
            for n,mask in samples.items():
                result['rows'][n][engine]['mask']=mask
                print(engine,n,mask['body'],mask['onBody'],result['rows'][n][engine]['boundsLTRB'],flush=True)
        store(folder/'photographs.json.gz',result)
        page.close()


# Distances are metres. Positions include both physical spawns and the route's
# final grid point (at -18.8 rather than the spawn coordinate -19).
PLACES={'amber':(11,17),'yard':(9,14.5),'ramp':(5.2,12.8),'entry':(5.2,8),
        'market':(-2,8),'turn':(-8,8),'ledge':(-7.2,8),'street':(-8,4.1),
        'south':(-8,-3.4),'lane':(-8,-11.8),'run':(-8,-15.2),'goal':(-8,-18.8),
        'cyan':(-8,-19),'watch':(-4.45,-18.44),'inside':(3,3.45)}
LINKS=('amber yard','yard ramp','ramp entry','entry market','market turn','ledge street',
       'turn street','street south','south lane','lane run','run goal','watch goal',
       'watch cyan','inside entry')
EXAMPLES=('ramp-entry-c1-SS','ramp-entry-a1-SS','turn-street-c1-SS',
          'turn-street-a1-SS','watch-goal-c1-CS','watch-goal-a1-SC')


def fixed():
    queries={}
    for path in LINKS:
        left,right=path.split()
        x,z=PLACES[left]
        u,v=PLACES[right]
        yaw=math.atan2(u-x,v-z)
        for reverse in (False,True):
            for stance in ('SS','SC','CS','CC'):
                first=player('c1',(x,0,z,yaw),stance[int(reverse)]=='C')
                last=player('a1',(u,0,v,yaw+math.pi),stance[1-int(reverse)]=='C')
                observer,peer=(last,first) if reverse else (first,last)
                key=f"{left}-{right}-{observer['id']}-{stance}"
                queries[key]=query(observer,peer,0)
    return queries


def sectors():
    return {f'{label}/{i}':dict(camera=player('c1',(x,0,z,i*math.pi/4)),actors=[],timeMs=4500,active=False)
            for label,(x,z) in PLACES.items() for i in range(8)}


def controls(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    book=tape(stage)
    probes,clock=fixed(),sectors()
    record=dict(mapRevision=book['mapRevision'],actors=digest(probes),sectors=digest(clock),engines={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        record['chrome']=browser.version
        for engine in ENGINES:
            page=boot(browser,url,book)
            verify_feet(page,[[x,0,z] for x,z in PLACES.values()])
            info=record['engines'][engine]=dict(views={},examples={})
            for label,pose in clock.items():
                frame=page.evaluate(DRAW,dict(q=pose,gpu=engine=='webgl'))
                assert frame['count']==0
                info['views'][label]=frame['background']
            for label in EXAMPLES:
                frame=page.evaluate(DRAW,dict(q=dict(probes[label],active=False),gpu=engine=='webgl'))
                dst=OUT/'controls'/f'{engine}-{label}.webp'
                image=Image.open(io.BytesIO(base64.b64decode(frame['pixels']))).convert('RGB')
                if stage=='before':
                    dst.parent.mkdir(parents=True,exist_ok=True)
                    image.save(dst,lossless=True,method=1)
                assert image.size==FRAME_SIZE and image.tobytes()==Image.open(dst).convert('RGB').tobytes()
                info['examples'][label]=sha256(image.tobytes()).hexdigest()
            setup(page,engine)
            info['masks']=distinct(page,probes)
            print(engine,len(clock),len(probes),'hidden',[k for k,r in info['masks'].items() if not r['body']],flush=True)
            store(folder/'controls.json.gz',record)
            page.close()


def fixed_report():
    a,b=[read(OUT/s/'controls.json.gz') for s in STAGES]
    assert a==b and a['sectors']==digest(sectors()) and a['actors']==digest(fixed())
    report={}
    for engine in ENGINES:
        controls=a['engines'][engine]
        masks=controls['masks']
        assert controls['views'].keys()==sectors().keys()
        assert len(set(controls['views'].values()))==120
        assert masks.keys()==fixed().keys() and len(masks)==112
        hidden=[k for k,r in masks.items() if not r['body']]
        assert len(hidden)==8 and all(k.startswith('inside-entry-') for k in hidden)
        assert all(bool(row['onBody'])==bool(row['body']) for row in masks.values())
        assert set(controls['examples'])==set(EXAMPLES)
        for k,rgb in controls['examples'].items():
            image=Image.open(OUT/'controls'/f'{engine}-{k}.webp').convert('RGB')
            assert image.size==FRAME_SIZE and sha256(image.tobytes()).hexdigest()==rgb
        report[engine]=dict(standing=120,actorMasks=112,visible=104,hidden=hidden,
            minimum=min((v['body'],k) for k,v in masks.items() if v['body']))
    return a,report


def validate(stage,book):
    data=read(OUT/stage/'photographs.json.gz')
    assert data['server']==book['server'] and data['trace']==digest(book)
    assert data['mapRevision']==book['mapRevision'] and book['radius']==.45
    track=book['traces'][ROUTE]
    assert track['team']=='amber' and track['model']=='fitter' and track['activeSlot']==19
    frames=track['frames']
    elapsed=0
    for i,f in enumerate(frames):
        assert f['tick']==i and f['ms']==elapsed and f['dt']==CLOCK[i%8]
        elapsed+=f['dt']
        assert f['elapsedMs']==elapsed and f['grounded'] and not f['contacts']
    arrival=next(f for f in frames if f['cursor']==137 and f['target'] is None)
    for i,tick in enumerate(TICKS,1):
        f=frames[tick]
        row=data['rows'][str(i)]
        actor=row['actor']
        assert row['camera']==observer() and row['tick']==tick and row['elapsedMs']==f['elapsedMs']
        assert actor['id']=='a2' and actor['activeSlot']==19 and actor['model']==track['model']
        assert all(actor[k]==f[k] for k in ('x','y','z','yaw','isMoving','grounded'))
        for engine in ENGINES:
            r=row[engine]
            image=OUT/stage/f'{engine}-{i}.webp'
            assert sha256(image.read_bytes()).hexdigest()==r['sha256']
            assert Image.open(image).size==FRAME_SIZE
            x,y,u,v=r['boundsLTRB']
            assert 0<x<u<640 and 0<y<v<360
            assert r['strong']>1000 and r['mask']['body']>1000 and r['mask']['onBody']>1000
    return data,dict(tick=arrival['tick'],ms=arrival['elapsedMs'])


def compare(offline):
    books={s:tape(s,offline) for s in STAGES}
    assert books['before']==read(OUT.parent.parent/'tiller/return/tiller.json.gz')
    assert books['before']['server']!=books['after']['server']
    assert books['before']['traces'][ROUTE]['plans']==books['after']['traces'][ROUTE]['plans']
    controls,approval=fixed_report()
    evidence={s:validate(s,books[s]) for s in STAGES}
    for data,_ in evidence.values():
        assert data['chrome']==controls['chrome'] and data['mapRevision']==controls['mapRevision']
    runs={s:books[s]['traces'][ROUTE]['frames'] for s in STAGES}
    assert evidence['before'][1]==dict(tick=286,ms=11244)
    assert evidence['after'][1]==dict(tick=280,ms=10993)
    assert runs['before'][:278]==runs['after'][:278]
    assert runs['after'][281]['isMoving'] and runs['after'][281]['speed']==0
    assert all(not f['isMoving'] and f['speed']==0 for f in runs['after'][282:])
    photos={engine:[] for engine in ENGINES}
    changes={}
    for i,tick in enumerate(TICKS,1):
        changes[i]={}
        for engine in ENGINES:
            row=dict(n=i,tick=tick,ms=runs['before'][tick]['elapsedMs'],angle='finish')
            for stage in STAGES:
                frame=runs[stage][tick]
                data,arrival=evidence[stage]
                rec=data['rows'][str(i)][engine]
                assert frame['elapsedMs']==row['ms']
                assert evidence['before'][0]['rows'][str(i)][engine]['background']==rec['background']
                row[stage]=dict(path=f'views/{stage}/{engine}-{i}.webp',body=rec['mask']['body'],
                                onBody=rec['mask']['onBody'],arrival=tick==arrival['tick'],arrived=tick>=arrival['tick'],
                                coasting=tick>arrival['tick'] and frame['isMoving'],
                                idle=tick>arrival['tick'] and not frame['isMoving'],
                                **{k:frame[k] for k in ('tick','x','y','z','yaw','speed','cursor')})
            photos[engine].append(row)
            changes[i][engine]=differences(*(OUT/s/f'{engine}-{i}.webp' for s in STAGES))
        print(i,tick,row['ms'],[r['strong'] for r in changes[i].values()])
    js=b'window.runoutViews='+encode(photos)+b';\n'
    report=dict(mapRevision=controls['mapRevision'],chrome=controls['chrome'],camera=observer(),
                size=FRAME_SIZE,approvals=dict(controls=approval,equalBackgrounds=16,matchedTimes=8),
                editions={s:dict(server=d['server'],trace=d['trace'],arrival=end) for s,(d,end) in evidence.items()},
                frames=photos,differences=changes,jsSha256=sha256(js).hexdigest())
    if offline:
        assert json.loads(encode(report))==json.loads((OUT/'comparison.json').read_bytes())
        assert (OUT/'frames.js').read_bytes()==js
    else:
        (OUT/'frames.js').write_bytes(js)
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Approved 240 fixed views, 224 actor masks, 16 motion pairs')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=['before','after','compare','verify'])
    cli.add_argument('--url')
    cli.add_argument('--only',choices=['controls','photos'])
    args=cli.parse_args()
    if args.stage in STAGES:
        url=args.url or 'http://127.0.0.1:'+('5081' if args.stage=='before' else '7240')
        if args.only!='controls':
            capture(args.stage,url)
        if args.only!='photos':
            controls(args.stage,url)
    else:
        compare(args.stage=='verify')
