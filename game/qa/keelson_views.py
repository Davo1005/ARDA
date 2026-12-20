"""Keelson. Two C5 approaches to rail 40 in Spindle Quay."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from playwright.sync_api import sync_playwright

import tiller_views as t
import windlass_views as w
from tiller_trace import gap
from tiller_views import FRAME_SIZE, ENGINES, STAGES, read, store, encode, digest

OUT=t.ROOT/'keelson/views'
CLOCKS=(100,99)
CONTACT={100:210,99:215}


def controls(stage,url):
    # The same routes, 12 standing stations and cover examples as Windlass.
    with patch.object(w,'OUT',OUT),w.stations():
        w.sight(stage,url)
        w.controls(stage,url)


def fixed_report():
    with patch.object(w,'OUT',OUT),w.stations():
        before,after=(t.read_controls(s) for s in STAGES)
        return before,w.approve_controls(before,after)


def observer(x,z,u,v):
    return t.player('a1',(x,0,z,math.atan2(u-x,v-z)),True)


CAMERAS={
    'ramp':observer(14.93,3.70,11.60,3.82),
    'market':observer(9.06,1.43,11.53,3.67)
}
ANGLES=((100,'ramp',208),(100,'ramp',209),(100,'ramp',210),(100,'ramp',211),
        (99,'market',214),(99,'market',215),(99,'market',216),(99,'market',217))


def tapes(stage):
    return {key:read(OUT.parent/'traces'/f'{stage}-{key}.json.gz') for key in CLOCKS}


def capture(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    books=tapes(stage)
    result=dict(traces={str(k):digest(v) for k,v in books.items()},rows={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=t.boot(browser,url)
        result.update(chrome=browser.version,mapRevision=revision,server=books[100]['server'])
        assert all(b['server']==result['server'] and b['mapRevision']==revision for b in books.values())
        actors={k:t.poses(page,b) for k,b in books.items()}
        t.verify_feet(page,[[cam[k] for k in ('x','y','z')] for cam in CAMERAS.values()])
        batch={}
        for n,(clock,angle,tick) in enumerate(ANGLES,1):
            f=books[clock]['frames'][tick]
            camera=CAMERAS[angle]
            actor=actors[clock][tick]
            assert math.hypot(actor['x']-camera['x'],actor['z']-camera['z'])>.9
            q=dict(camera=camera,actors=[actor],target='c5',timeMs=4500+f['elapsedMs'],active=False)
            batch[str(n)]=q
            row=result['rows'][str(n)]=dict(clock=clock,camera=camera,tick=tick,ms=f['elapsedMs'],actor=actor)
            for engine in ENGINES:
                shot=page.evaluate(t.DRAW,dict(q=q,gpu=engine=='webgl'))
                record=row[engine]=dict(pixels=shot['count'],strong=shot['strong'],
                                        boundsLTRB=shot['box'],background=shot['background'])
                t.save(folder,f'{engine}-{n}',shot['pixels'],record)
        for engine in ENGINES:
            t.setup(page,engine)
            for n,mask in t.distinct(page,batch).items():
                shot=result['rows'][n][engine]
                shot['mask']=mask
                print(engine,n,mask['body'],mask['onBody'],shot['boundsLTRB'],flush=True)
        store(folder/'photographs.json.gz',result)
        page.close()


def check_frames(clock,stage,book):
    phase,changed,replacement=(0,199,16) if clock==100 else (2,207,70)
    intervals=[3,clock,36,100,5,43,2,56]
    assert (book['phase'],book['changedTick'],book['replacement'])==(phase,changed,replacement)
    assert book['intervals']==intervals and book['radius']==.45
    assert book['model']=='fitter' and book['team']=='cyan' and book['slot']==4
    ms=0
    for i,f in enumerate(book['frames']):
        dt=replacement if i==changed else intervals[(i+phase)%8]
        ms+=dt
        assert f['tick']==i and f['dt']==dt and f['ms']==f['elapsedMs']==ms
        assert f['grounded'] and f['contacts']==int(stage=='before' and i>=CONTACT[clock])
    assert ms==book['ms']
    at=book['frames'][CONTACT[clock]]
    assert (gap(book,at,40)<1e-6)==(stage=='before')


def validate(stage,books):
    record=read(OUT/stage/'photographs.json.gz')
    for clock,book in books.items():
        assert record['server']==book['server'] and record['mapRevision']==book['mapRevision']
        assert record['traces'][str(clock)]==digest(book)
        check_frames(clock,stage,book)
    assert len(record['rows'])==len(ANGLES)==8
    for n,(clock,angle,tick) in enumerate(ANGLES,1):
        f=books[clock]['frames'][tick]
        row=record['rows'][str(n)]
        assert row['camera']==CAMERAS[angle] and row['tick']==tick and row['clock']==clock and row['ms']==f['elapsedMs']
        actor=row['actor']
        assert actor['id']=='c5' and actor['activeSlot']==19 and actor['wallContactSequence']==f['contacts']
        assert all(actor[k]==f[k] for k in ('x','y','z','yaw','isMoving','grounded','model','crouching'))
        for engine in ENGINES:
            shot=row[engine]
            image=OUT/stage/f'{engine}-{n}.webp'
            assert sha256(image.read_bytes()).hexdigest()==shot['sha256'] and Image.open(image).size==FRAME_SIZE
            x,y,u,v=shot['boundsLTRB']
            assert 0<x<u<640 and 0<y<v<360
            mask=shot['mask']
            assert min(shot['strong'],mask['body'],mask['onBody'])>1000
    return record


def compare(offline):
    books={s:tapes(s) for s in STAGES}
    controls,approval=fixed_report()
    records={s:validate(s,books[s]) for s in STAGES}
    for data in records.values():
        assert data['chrome']==controls['chrome'] and data['mapRevision']==controls['mapRevision']
    assert records['before']['server']!=records['after']['server']
    first={}
    for clock in CLOCKS:
        a,b=(books[s][clock] for s in STAGES)
        for key in ('blocks','plan','cells','goal','spawn','radius','intervals'):
            assert a[key]==b[key]
        first[clock]=next(i for i,(p,q) in enumerate(zip(a['frames'],b['frames'])) if p!=q)
        assert first[clock]<=CONTACT[clock]
    frames={engine:[] for engine in ENGINES}
    changes={}
    for n,(clock,angle,tick) in enumerate(ANGLES,1):
        source={s:data['rows'][str(n)] for s,data in records.items()}
        before,after=source.values()
        assert before['camera']==after['camera'] and before['ms']==after['ms']
        changes[n]={}
        for engine in ENGINES:
            assert before[engine]['background']==after[engine]['background']
            row=dict(n=n,clock=clock,tick=tick,angle=angle,ms=before['ms'])
            for stage,record in source.items():
                run=books[stage][clock]
                f=run['frames'][tick]
                mask=record[engine]['mask']
                row[stage]=dict(path=f'views/{stage}/{engine}-{n}.webp',body=mask['body'],onBody=mask['onBody'],
                                gapMm=round(gap(run,f,40),6),contact=f['contacts']>run['frames'][tick-1]['contacts'],
                                **{k:f[k] for k in ('tick','x','y','z','yaw','speed','cursor','contacts')})
            frames[engine].append(row)
            diff=t.differences(*(OUT/stage/f'{engine}-{n}.webp' for stage in STAGES))
            if tick<first[clock]:
                assert diff['pixels']==0
            if tick==CONTACT[clock]:
                assert diff['pixels']>0
            changes[n][engine]=diff
        print(n,clock,tick,row['ms'],[r['pixels'] for r in changes[n].values()],row['after']['gapMm'])
    js=b'window.keelsonViews='+encode(frames)+b';\n'
    report=dict(mapRevision=controls['mapRevision'],chrome=controls['chrome'],size=FRAME_SIZE,cameras=CAMERAS,
                approvals=dict(controls=approval,equalBackgrounds=16,matchedTimes=8,firstDifference=first),
                editions={s:dict(server=d['server'],traces=d['traces']) for s,d in records.items()},
                frames=frames,differences=changes,jsSha256=sha256(js).hexdigest())
    if offline:
        assert json.loads(encode(report))==json.loads((OUT/'comparison.json').read_bytes())
        assert js==(OUT/'frames.js').read_bytes()
    else:
        (OUT/'frames.js').write_bytes(js)
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Approved 192 sector pairs, 160 fixed masks, 16 movement pairs')


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=['before','after','compare','verify'])
    cli.add_argument('--url')
    cli.add_argument('--only',choices=['controls','photos'])
    args=cli.parse_args()
    if args.stage in STAGES:
        url=args.url or 'http://127.0.0.1:'+('5081' if args.stage=='before' else '7244')
        if args.only!='controls':
            capture(args.stage,url)
        if args.only!='photos':
            controls(args.stage,url)
    else:
        compare(args.stage=='verify')


if __name__=='__main__':
    main()
