"""Windlass. Spindle Quay C5 approach from a stationary A1 player."""
import argparse
import base64
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from playwright.sync_api import sync_playwright

import tiller_views as t
from tiller_views import ENGINES, STAGES, FRAME_SIZE, digest, encode, read, store

OUT=t.ROOT/'windlass/views'
SOURCE=Path('.local-check/windlass-final')
CAMERAS={
    'ramp':(15.24,0,2.97,11.8,3.43),
    'climb':(16.19,0,3.95,13.2,4.96),
    'foot':(18.82,3.2,17.20,22.48,14.8)
}
ANGLES=[('ramp',tick) for tick in (203,204,206,209,211,218)]+[('climb',240),('foot',420)]


@contextmanager
def stations():
    # Share the C5 trace reader, poses, mask probes and validation with Tiller.
    with patch.multiple(t,OUT=OUT,SOURCE=SOURCE,CAMERAS=CAMERAS,ANGLES=ANGLES,
                        STATIONS=STATIONS,LINES=LINES):
        yield


STATIONS={
    'west':(8.9,0.,0.),
    'east':(14.,0.,0.),
    'near':(9.7,0.,2.35),
    'bend':(11.85,0.,3.52),
    'watch':CAMERAS['ramp'][:3],
    'left':(9.,0.,5.14),
    'inside':(13.2,.304,5.14),
    'shelter':(5.85,0.,6.6),
    'right':(9.,0.,6.6),
    'middle':(14.,1.2,8.5),
    'high':(14.,2.4,13.),
    'bridge':t.STATIONS['bridge']
}
LINES=('west east','near bend','bend watch','left inside','shelter right',
       'inside middle','middle high','high bridge','bend inside','near watch')


def sectors():
    return [dict(key=f'{key}/{i}',camera=t.player('c1',(*station,i*math.pi/4)),timeMs=8914,reduced=False)
            for key,station in STATIONS.items() for i in range(8)]


EXAMPLES=('near/2','watch/6','inside/0','bridge/4')


def retain(stage,path,png,mode):
    image=Image.open(BytesIO(base64.b64decode(png))).convert(mode)
    assert image.size==FRAME_SIZE
    if stage=='before':
        path.parent.mkdir(exist_ok=True)
        image.save(path,lossless=True,method=1)
    assert Image.open(path).convert(mode).tobytes()==image.tobytes()
    return sha256(image.tobytes()).hexdigest()


def controls(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    probes=t.targets()
    queries=sectors()
    result=dict(targets=digest(probes),sectors=digest(queries),engines={})
    script=t.SCRIPT.read_text('utf8').replace('records.push(row);',"""
        if(q.saveImage)row.image=canvas.toDataURL().split(',')[1];
        records.push(row);""")
    samples=[dict(q,saveImage=q['key'] in EXAMPLES) for q in queries]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for engine in ENGINES:
            page,revision=t.boot(browser,url)
            if result['engines']:
                assert result['mapRevision']==revision
            result.update(chrome=browser.version,mapRevision=revision)
            t.verify_feet(page,list(STATIONS.values()))
            rows=page.evaluate(script,dict(width=640,height=360,software=engine=='canvas',batch=samples))
            for row in rows:
                if 'image' not in row:
                    continue
                path=OUT/'controls'/f"{engine}-{row['key'].split('/')[0]}.webp"
                pixels=retain(stage,path,row.pop('image'),'RGBA')
                assert pixels==row['wet']
                row['file']=path.relative_to(OUT).as_posix()
            t.setup(page,engine)
            actors=t.distinct(page,probes)
            result['engines'][engine]=dict(weather={r['key']:r for r in rows},actors=actors)
            print(engine,len(rows),'wet',sum(bool(r['rain']['pixels']) for r in rows),
                  len(actors),'masks. Occluded or outside',*[k for k,r in actors.items() if not r['body']],flush=True)
            store(folder/'sectors.json.gz',result)
            page.close()


SIGHT=('left-inside-c1-CC','west-east-c1-SS','west-east-c1-CS','west-east-a1-SC')


def sight(stage,url):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    probes=t.targets()
    result=dict(targets=digest(probes),engines={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=t.boot(browser,url)
        result.update(chrome=browser.version,mapRevision=revision)
        t.verify_feet(page,list(STATIONS.values()))
        for engine in ENGINES:
            rows=result['engines'][engine]={}
            for key in SIGHT:
                frame=page.evaluate(t.DRAW,dict(q=dict(probes[key],active=False),gpu=engine=='webgl'))
                path=OUT/'controls'/f'{engine}-{key}.webp'
                rgb=retain(stage,path,frame.pop('pixels'),'RGB')
                rows[key]=dict(frame,file=path.relative_to(OUT).as_posix(),rgb=rgb)
            print(engine,'foreground',*[r['count'] for r in rows.values()],flush=True)
        store(folder/'sight.json.gz',result)
        page.close()


def approve_controls(before,after):
    assert before==after
    probes=t.targets()
    assert before['targets']==digest(probes) and before['sectors']==digest(sectors())
    hidden={key for key in probes if key.startswith('shelter-right-') or
            (key.startswith('west-east-') and key[-2]=='C')}
    assert len(hidden)==12
    a,b=(read(OUT/stage/'sight.json.gz') for stage in STAGES)
    assert a==b and all(a[k]==before[k] for k in ('targets','mapRevision','chrome'))
    summary={}
    for engine in ENGINES:
        controls=before['engines'][engine]
        actors=controls['actors']
        assert actors.keys()==probes.keys() and len(actors)==80
        assert {key for key,r in actors.items() if not r['body']}==hidden
        assert all(bool(r['body'])==bool(r['onBody']) for r in actors.values())
        if engine=='webgl':
            assert all(r['unobstructed']>0 for r in actors.values())
        examples=a['engines'][engine]
        assert set(examples)==set(SIGHT)
        for key,r in examples.items():
            image=Image.open(OUT/r['file']).convert('RGB')
            assert image.size==FRAME_SIZE and sha256(image.tobytes()).hexdigest()==r['rgb']
            assert bool(r['count'])==bool(actors[key]['body'])
        weather=controls['weather']
        assert set(weather)=={q['key'] for q in sectors()}
        assert len(set(r['wet'] for r in weather.values()))==96
        assert {key for key,r in weather.items() if 'file' in r}==set(EXAMPLES)
        for key in EXAMPLES:
            row=weather[key]
            image=Image.open(OUT/row['file']).convert('RGBA')
            assert image.size==FRAME_SIZE and sha256(image.tobytes()).hexdigest()==row['wet']
        rain=sum(bool(r['rain']['pixels']) for r in weather.values())
        assert rain==91 and all((r['dry']!=r['wet'])==bool(r['rain']['pixels']) for r in weather.values())
        summary[engine]=dict(sectors=len(weather),rain=rain,targets=len(probes),
                             visible=len(probes)-len(hidden),occluded=sorted(hidden),examples=examples)
    return summary


def compare(offline=False):
    tapes={stage:t.tape(stage,offline) for stage in STAGES}
    records={stage:t.frame_data(stage,book) for stage,book in tapes.items()}
    left,right=tapes.values()
    assert left['server']!=right['server']
    for key in ('plan','cells','goal','spawn','team','slot','model','radius','blocks','mapRevision','intervals'):
        assert left[key]==right[key],key
    assert left['frames'][:204]==right['frames'][:204] and left['frames'][204]!=right['frames'][204]
    assert left['ms']==21184 and right['ms']==20839
    controls=[t.read_controls(stage) for stage in STAGES]
    approved=approve_controls(*controls)
    for record in records.values():
        assert record['mapRevision']==controls[0]['mapRevision'] and record['chrome']==controls[0]['chrome']
    frames={engine:[] for engine in ENGINES}
    changes={}
    for n,(angle,tick) in enumerate(ANGLES,1):
        rows={stage:data['rows'][str(n)] for stage,data in records.items()}
        prior,current=rows.values()
        assert prior['ms']==current['ms'] and prior['camera']==current['camera']
        changes[n]={}
        for engine in ENGINES:
            assert prior[engine]['background']==current[engine]['background']
            row=dict(n=n,ms=prior['ms'],tick=tick,angle=angle)
            for stage,record in rows.items():
                f=tapes[stage]['frames'][tick]
                mask=record[engine]['mask']
                row[stage]=dict(path=f'views/{stage}/{engine}-{n}.webp',body=mask['body'],onBody=mask['onBody'],
                                **{k:f[k] for k in ('tick','x','y','z','yaw','speed','cursor')})
            frames[engine].append(row)
            diff=t.differences(*(OUT/stage/f'{engine}-{n}.webp' for stage in STAGES))
            assert bool(diff['pixels'])==(tick>=204),(engine,tick,diff)
            changes[n][engine]=diff
        print(n,tick,prior['ms'],[r['pixels'] for r in changes[n].values()])
    js=b'window.windlassViews='+encode(frames)+b';\n'
    report=dict(mapRevision=left['mapRevision'],chrome=controls[0]['chrome'],size=FRAME_SIZE,
                approvals=dict(controls=approved,equalBackgrounds=16,matchedTimes=8,firstDifference=204),
                editions={k:dict(server=r['server'],trace=r['trace'],ms=tapes[k]['ms']) for k,r in records.items()},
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
    cli.add_argument('--only',choices=['controls','photos','sight'])
    args=cli.parse_args()
    with stations():
        if args.stage in STAGES:
            url=args.url or 'http://127.0.0.1:'+('5081' if args.stage=='before' else '7242')
            if args.only in (None,'photos'):
                t.capture(args.stage,url)
            if args.only in (None,'sight'):
                sight(args.stage,url)
            if args.only in (None,'controls'):
                controls(args.stage,url)
        else:
            compare(offline=args.stage=='verify')


if __name__=='__main__':
    main()
