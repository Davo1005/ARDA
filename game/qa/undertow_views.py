"""Undertow. Replay two private steering experiments on the same Salt Archive."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

import tiller_views as t
from tiller_views import digest, encode, read, store, ENGINES, STAGES, FRAME_SIZE

WORLD='salt-archive'
OUT=t.ROOT/'undertow/views'
SOURCE=Path('.local-check/undertow-final/trial')
STEPS={60:(103,108,114,120),20:(34,36,38,40)}
SHELF=dict(x=22,z=2.25,w=.75,d=4.2,h=1.85)


def eye(x,z,u=21.18,v=4.63):
    return t.player('c1',(x,0,z,math.atan2(u-x,v-z)),True)


CAMERA=eye(20.90,7.96)


def selected(book):
    found={}
    for trace in book['traces']:
        if trace['held'] and trace['rule']=='adjacent' and not trace['expire'] and trace['ms']==1300 and trace['gap']==50:
            assert trace['hz'] not in found
            found[trace['hz']]=trace
    assert found.keys()==STEPS.keys()
    return found


def boot(browser,url):
    page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(t.OPEN)
    revision=page.evaluate(t.LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
    page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
    assert page.evaluate('view.layout.blocks[19]')==SHELF
    return page,revision


def actors(page,trace):
    # Leafpress keeps a continuous return window plus a few isolated earlier events.
    # Start the gait on the continuous window, without bridging omitted frames.
    frames=trace['frames']
    start=max((i for i in range(1,len(frames)) if frames[i]['step']<=min(STEPS[trace['hz']])
               and frames[i]['step']!=frames[i-1]['step']+1),default=0)
    frames=frames[start:]
    assert all(b['step']==a['step']+1 for a,b in zip(frames,frames[1:]) if b['step']<=max(STEPS[trace['hz']]))
    samples=[]
    for f in frames:
        bot=t.player('a1',(f['x'],0,f['z'],f['yaw']))
        moving=any(f[k]!=f['previous'][k] for k in ('x','z'))
        bot.update(isMoving=moving,spawnSequence=1,wallContactSequence=f['wallContactSequence'])
        samples.append(dict(bot=bot,time=4500+1000*f['step']/trace['hz']))
    gait=page.evaluate(t.GAIT,samples)
    return {f['step']:dict(sample['bot'],**limbs) for f,sample,limbs in zip(frames,samples,gait,strict=True)}


def field(trace):
    return {f['step']:f for f in trace['frames']}


def sample(book,hz):
    case=next(c for c in book['cases'] if c['hz']==hz and c['ms']==1300 and c['gap']==50 and c['gaze']=='east')
    return next(r for r in case['runs'] if r['held'] and r['rule']=='adjacent' and not r['expire'])


def source(stage,offline=False):
    scratch=SOURCE/(stage+'.json')
    path=OUT.parent/'routes'/(stage+'.json.gz')
    return read(path) if offline or not scratch.is_file() else json.loads(scratch.read_bytes())


def capture(url):
    OUT.mkdir(exist_ok=True,parents=True)
    books={s:source(s) for s in STAGES}
    records={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=boot(browser,url)
        t.verify_feet(page,[[CAMERA[k] for k in ('x','y','z')]])
        batch={}
        for stage,book in books.items():
            assert revision==book['mapRevision']
            traces=selected(book)
            poses={hz:actors(page,trace) for hz,trace in traces.items()}
            rows=records[stage]={}
            folder=OUT/stage
            folder.mkdir(exist_ok=True)
            for hz,steps in STEPS.items():
                for step in steps:
                    body=poses[hz][step]
                    tag=f'{hz}-{step}'
                    t.verify_feet(page,[[body[k] for k in ('x','y','z')]])
                    query=dict(camera=CAMERA,actors=[body],target='a1',active=False,timeMs=4500+1000*step/hz)
                    batch[stage+'-'+tag]=query
                    row=rows[tag]=dict(hz=hz,step=step,pose=body)
                    for view in ENGINES:
                        shot=page.evaluate(t.DRAW,dict(q=query,gpu=view=='webgl'))
                        photo=row[view]=dict(pixels=shot['count'],strong=shot['strong'],
                                             bounds=shot['box'],background=shot['background'])
                        name=f'{view}-{tag}'
                        t.save(folder,name,shot['pixels'],photo)
                        path=folder/(name+'.webp')
                        if stage=='after' and (OUT/'before'/path.name).read_bytes()==path.read_bytes():
                            path.unlink()
                            path=OUT/'before'/path.name
                        photo['path']=path.relative_to(OUT.parent).as_posix()
        for view in ENGINES:
            t.setup(page,view)
            for key,mask in t.distinct(page,batch).items():
                stage,tag=key.split('-',1)
                records[stage][tag][view]['mask']=mask
                print(view,key,mask['body'],mask['onBody'],flush=True)
        page.close()
        evidence=dict(chrome=browser.version,mapRevision=revision,observer=CAMERA,frames=records,
                      traces={s:digest(selected(book)) for s,book in books.items()})
        store(OUT/'photographs.json.gz',evidence)


def validate(book,baseline,proof,stage):
    runs=selected(book)
    assert proof['mapRevision']==book['mapRevision'] and proof['traces'][stage]==digest(runs)
    if stage=='before':
        assert runs==selected(baseline)
    for hz,steps in STEPS.items():
        route=sample(book,hz)
        assert route['arrived'] and route['forecast']['danger']==(hz==60)
        assert route['hits']==([16] if hz==20 else [47,114] if stage=='before' else [47])
        assert route['ticks']==(141 if hz==20 else 593 if stage=='before' else 572)
        frames=field(runs[hz])
        for step in steps:
            f=frames[step]
            row=proof['frames'][stage][f'{hz}-{step}']
            assert row['hz']==hz and row['step']==step
            actor=row['pose']
            assert actor['id']=='a1' and actor['team']=='amber' and actor['activeSlot']==19
            assert all(actor[k]==f[k] for k in ('x','z','yaw','wallContactSequence'))
            assert actor['isMoving']==any(f[k]!=f['previous'][k] for k in ('x','z'))
            for view in ENGINES:
                rec=row[view]
                path=OUT.parent/rec['path']
                assert sha256(path.read_bytes()).hexdigest()==rec['sha256']
                assert Image.open(path).size==FRAME_SIZE
                x,y,u,v=rec['bounds']
                assert 0<x<u<640 and 0<y<v<360
                assert min(rec['strong'],rec['mask']['body'],rec['mask']['onBody'])>1000
    return runs


def compare(verify):
    proof=read(OUT/'photographs.json.gz')
    assert proof['observer']==CAMERA
    baseline=read(t.ROOT/'leafpress/routes/anchor.json.gz')
    runs={}
    for stage in STAGES:
        book=source(stage,verify)
        runs[stage]=validate(book,baseline,proof,stage)
    assert runs['before'][20]==runs['after'][20]
    photos=[]
    for hz,steps in STEPS.items():
        for step in steps:
            tag=f'{hz}-{step}'
            before,after=(proof['frames'][s][tag] for s in STAGES)
            left,right=(r['pose'] for r in (before,after))
            delta=round(math.hypot(left['x']-right['x'],left['z']-right['z'])*1000,3)
            for view in ENGINES:
                a,b=before[view],after[view]
                assert a['background']==b['background']
                diff=t.differences(OUT.parent/a['path'],OUT.parent/b['path'])
                assert (a['path']==b['path'])==(hz==20)==(diff['pixels']==0)
                if hz==20:
                    assert a==b
                photos.append(dict(hz=hz,step=step,view=view,ms=round(1000*step/hz,3),
                                   before=a['path'],after=b['path'],separationMm=delta,
                                   beforePixels=a['mask']['body'],afterPixels=b['mask']['body'],
                                   changed=diff['pixels'],strong=diff['strong']))
                print(hz,step,view,delta,diff['pixels'])
    script=b'const photographs = '+encode(photos)+b';\n'
    report=dict(renderRevision=proof['mapRevision'],browser=proof['chrome'],camera=CAMERA,
                size=FRAME_SIZE,experimentsOnly=True,shelf19=SHELF,backgroundMatches=len(photos),
                traces=proof['traces'],jsSha256=sha256(script).hexdigest(),photographs=photos)
    if verify:
        assert script==(OUT/'frames.js').read_bytes()
        assert json.loads(encode(report))==json.loads((OUT/'comparison.json').read_bytes())
    else:
        (OUT/'frames.js').write_bytes(script)
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified',len(photos),'pairs')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('capture','compare','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    options=parser.parse_args()
    if options.stage=='capture':
        capture(options.url)
    compare(options.stage=='verify')
