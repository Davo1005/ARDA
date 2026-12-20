"""Fallboard. Frostwheel A2 at the ledge, turn and opposing spawn."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from playwright.sync_api import sync_playwright

import runout_views as r
from runout_views import FRAME_SIZE, ENGINES, STAGES, ROUTE, digest, encode, read, store


OUT=r.ROOT/'fallboard/views'
SOURCE=Path('.local-check/fallboard-final')
CLOCK=[43,2,63,3,71,36,100,5]


def tape(stage,offline=False):
    scratch=SOURCE/f'{stage}-100.json'
    archived=OUT.parent/'traces'/f'{stage}-100.json.gz'
    return read(archived) if offline or not scratch.exists() else json.loads(scratch.read_bytes())


def controls(stage,url):
    with patch.multiple(r,OUT=OUT,tape=tape):
        r.controls(stage,url)


def fixed_report():
    with patch.object(r,'OUT',OUT):
        return r.fixed_report()


def eye(x,z,aim_x,aim_z):
    return r.player('c1',(x,0,z,math.atan2(aim_x-x,aim_z-z)),True)


CAMERAS={
    'ledge':eye(4.67,11.22,5.1,7.84),
    'turn':eye(-4.60,7.79,-8,7.78),
    'finish':r.observer()
}
ANGLES=(('ledge',93),('turn',153),('turn',155),
        ('turn',157),('turn',158),('finish',269),('finish',270),('finish',271))


def capture(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    book=tape(stage)
    result=dict(trace=digest(book),mapRevision=book['mapRevision'],server=book['server'],rows={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=r.boot(browser,url,book)
        result['chrome']=browser.version
        actors=r.poses(page,book)
        r.verify_feet(page,[[camera[k] for k in ('x','y','z')] for camera in CAMERAS.values()])
        batch={}
        for n,(angle,tick) in enumerate(ANGLES,1):
            f=book['traces'][ROUTE]['frames'][tick]
            camera=CAMERAS[angle]
            actor=actors[tick]
            assert math.hypot(actor['x']-camera['x'],actor['z']-camera['z'])>.9
            q=dict(camera=camera,actors=[actor],target='a2',timeMs=4500+f['elapsedMs'],active=False)
            batch[str(n)]=q
            row=result['rows'][str(n)]=dict(camera=camera,tick=tick,elapsedMs=f['elapsedMs'],actor=actor)
            for engine in ENGINES:
                shot=page.evaluate(r.DRAW,dict(q=q,gpu=engine=='webgl'))
                record=row[engine]=dict(pixels=shot['count'],strong=shot['strong'],
                                        boundsLTRB=shot['box'],background=shot['background'])
                r.save(folder,f'{engine}-{n}',shot['pixels'],record)
        for engine in ENGINES:
            r.setup(page,engine)
            for n,mask in r.distinct(page,batch).items():
                shot=result['rows'][n][engine]
                shot['mask']=mask
                print(engine,n,mask['body'],mask['onBody'],shot['boundsLTRB'],flush=True)
        store(folder/'photographs.json.gz',result)
        page.close()


def validate(stage,book):
    record=read(OUT/stage/'photographs.json.gz')
    assert record['server']==book['server'] and record['trace']==digest(book)
    assert record['mapRevision']==book['mapRevision'] and book['radius']==.45
    track=book['traces'][ROUTE]
    assert track['team']=='amber' and track['slot']==1 and track['model']=='fitter' and track['activeSlot']==19
    frames=track['frames']
    elapsed=0
    for i,f in enumerate(frames):
        assert f['tick']==i and f['ms']==elapsed and f['dt']==CLOCK[i%8]
        elapsed+=f['dt']
        assert f['elapsedMs']==elapsed and f['grounded'] and not f['contacts']
    arrival=next(f for f in frames if f['cursor']==137 and f['target'] is None)
    assert all(f['cursor']==137 and f['target'] is None for f in frames[arrival['tick']:])
    assert len(record['rows'])==len(ANGLES)==8
    for n,(angle,tick) in enumerate(ANGLES,1):
        f=frames[tick]
        row=record['rows'][str(n)]
        actor=row['actor']
        assert row['camera']==CAMERAS[angle] and row['tick']==tick and row['elapsedMs']==f['elapsedMs']
        assert actor['id']=='a2' and actor['activeSlot']==track['activeSlot'] and actor['model']==track['model']
        assert all(actor[k]==f[k] for k in ('x','y','z','yaw','isMoving','grounded'))
        for engine in ENGINES:
            shot=row[engine]
            image=OUT/stage/f'{engine}-{n}.webp'
            assert sha256(image.read_bytes()).hexdigest()==shot['sha256']
            assert Image.open(image).size==FRAME_SIZE
            x,y,u,v=shot['boundsLTRB']
            assert 0<x<u<640 and 0<y<v<360
            mask=shot['mask']
            assert shot['strong']>1000 and mask['body']>1000 and mask['onBody']>1000
            if engine=='webgl':
                assert mask['unobstructed']==mask['body']
    return record,dict(tick=arrival['tick'],ms=arrival['elapsedMs'])


def movement(n,tick,frame,shot,arrival,stage,engine):
    return dict(path=f'views/{stage}/{engine}-{n}.webp',body=shot['mask']['body'],onBody=shot['mask']['onBody'],
                arrival=tick==arrival['tick'],arrived=tick>=arrival['tick'],
                coasting=tick>arrival['tick'] and frame['isMoving'],idle=tick>arrival['tick'] and not frame['isMoving'],
                **{k:frame[k] for k in ('tick','x','y','z','yaw','speed','cursor')})


def compare(offline=False):
    books={s:tape(s,offline) for s in STAGES}
    assert books['before']['server']!=books['after']['server']
    for key in ('blocks','surfaces','radius','mapRevision'):
        assert books['before'][key]==books['after'][key]
    tracks={stage:book['traces'][ROUTE] for stage,book in books.items()}
    for key in ('plans','start','goal'):
        assert tracks['before'][key]==tracks['after'][key]
    controls,approval=fixed_report()
    evidence={s:validate(s,books[s]) for s in STAGES}
    for record,_ in evidence.values():
        assert record['chrome']==controls['chrome'] and record['mapRevision']==controls['mapRevision']
    assert evidence['before'][1]==dict(tick=271,ms=10982)
    assert evidence['after'][1]==dict(tick=269,ms=10877)
    a,b=(track['frames'] for track in tracks.values())
    first=next(i for i,(old,new) in enumerate(zip(a,b)) if old!=new)
    assert first==147 and a[153]['cursor']==69 and b[153]['cursor']==136
    assert b[269]['speed']==0 and b[269]['isMoving']
    assert all(f['speed']==0 and not f['isMoving'] for f in b[270:])
    photos={engine:[] for engine in ENGINES}
    changes={}
    for n,(angle,tick) in enumerate(ANGLES,1):
        changes[n]={}
        for engine in ENGINES:
            row=dict(n=n,tick=tick,ms=a[tick]['elapsedMs'],angle=angle)
            before=evidence['before'][0]['rows'][str(n)][engine]
            for stage in STAGES:
                frame=tracks[stage]['frames'][tick]
                record,arrival=evidence[stage]
                shot=record['rows'][str(n)][engine]
                assert frame['elapsedMs']==row['ms'] and shot['background']==before['background']
                row[stage]=movement(n,tick,frame,shot,arrival,stage,engine)
            photos[engine].append(row)
            diff=r.differences(*(OUT/s/f'{engine}-{n}.webp' for s in STAGES))
            assert bool(diff['pixels'])==(tick>=first),(tick,engine,diff)
            changes[n][engine]=diff
        print(n,tick,row['ms'],[r['pixels'] for r in changes[n].values()])
    js=b'window.fallboardViews='+encode(photos)+b';\n'
    report=dict(mapRevision=controls['mapRevision'],chrome=controls['chrome'],cameras=CAMERAS,
                size=FRAME_SIZE,approvals=dict(controls=approval,equalBackgrounds=16,matchedTimes=8,
                                              firstDifference=first),
                editions={s:dict(server=d['server'],trace=d['trace'],arrival=end) for s,(d,end) in evidence.items()},
                frames=photos,differences=changes,jsSha256=sha256(js).hexdigest())
    if offline:
        assert json.loads(encode(report))==json.loads((OUT/'comparison.json').read_bytes())
        assert (OUT/'frames.js').read_bytes()==js
    else:
        (OUT/'frames.js').write_bytes(js)
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Approved 240 fixed views, 224 actor masks, 16 motion pairs')


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=['before','after','compare','verify'])
    cli.add_argument('--url')
    cli.add_argument('--only',choices=['controls','photos'])
    args=cli.parse_args()
    if args.stage in STAGES:
        url=args.url or 'http://127.0.0.1:'+('5081' if args.stage=='before' else '7243')
        if args.only!='controls':
            capture(args.stage,url)
        if args.only!='photos':
            controls(args.stage,url)
    else:
        compare(args.stage=='verify')


if __name__=='__main__':
    main()
