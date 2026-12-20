"""Spindle Quay. Compare authenticated Cyan 5 movements at the eastern rail."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from playwright.sync_api import sync_playwright

import undertow_quay as nav
import tiller_views as t
from tiller_views import FRAME_SIZE, ENGINES, STAGES, read, store, encode, digest

OUT=t.ROOT/'undertow/loft'
WORK=nav.WORK.parent/'undertow-loft'
SPECS=[[clock,0,0,k,v] for clock in (99,100) for k,v in ((199,33),(201,70))]
STEPS=(215,216,217,220)
CAMERA=t.player('a1',(15.24,0,2.97,math.atan2(11.96-15.24,3.78-2.97)),True)


def movement(stage,pub):
    pub=pub.resolve()
    with patch.object(nav,'WORK',WORK),patch.object(nav,'clocks',lambda:SPECS):
        nav.capture(stage,pub)
    data=json.loads((WORK/(stage+'.json')).read_bytes())
    assert data['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    assert [x['spec'] for x in data['traces']]==SPECS
    store(OUT/(stage+'.json.gz'),data)
    return data


def capture(stage,url,pub):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    book=movement(stage,pub)
    result=dict(trace=digest(book),server=book['server'],rows={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=t.boot(browser,url)
        result.update(chrome=browser.version,mapRevision=revision)
        assert book['mapRevision']==revision
        t.verify_feet(page,[[CAMERA[k] for k in ('x','y','z')]])
        batch={}
        for tape in book['traces']:
            actors=t.poses(page,tape)
            clock,_,_,reference,replacement=tape['spec']
            for tick in STEPS:
                key=f'{clock}-{reference}-{tick}'
                f=tape['frames'][tick]
                actor=actors[tick]
                assert math.hypot(actor['x']-CAMERA['x'],actor['z']-CAMERA['z'])>.9
                q=dict(camera=CAMERA,actors=[actor],target='c5',timeMs=4500+f['elapsedMs'],active=False)
                batch[key]=q
                row=result['rows'][key]=dict(camera=CAMERA,tick=tick,ms=f['elapsedMs'],actor=actor)
                for engine in ENGINES:
                    shot=page.evaluate(t.DRAW,dict(q=q,gpu=engine=='webgl'))
                    record=row[engine]=dict(pixels=shot['count'],strong=shot['strong'],
                                            boundsLTRB=shot['box'],background=shot['background'])
                    t.save(folder,f'{engine}-{key}',shot['pixels'],record)
        for engine in ENGINES:
            t.setup(page,engine)
            for key,mask in t.distinct(page,batch).items():
                shot=result['rows'][key][engine]
                shot['mask']=mask
                print(engine,key,mask['body'],mask['onBody'],shot['boundsLTRB'],flush=True)
        store(folder/'photographs.json.gz',result)
        page.close()


def validate(stage):
    proof=read(OUT/stage/'photographs.json.gz')
    book=read(OUT/(stage+'.json.gz'))
    assert digest(book)==proof['trace'] and book['server']==proof['server']
    assert book['mapRevision']==proof['mapRevision']
    assert [x['spec'] for x in book['traces']]==SPECS
    assert len(proof['rows'])==len(SPECS)*len(STEPS)
    for tape in book['traces']:
        clock,phase,fixed,ref,replacement=tape['spec']
        elapsed=0
        for tick,f in enumerate(tape['frames']):
            dt=replacement if tick==ref else [3,clock,36,100,5,43,2,56][tick%8]
            elapsed+=dt
            assert f['tick']==tick and f['dt']==dt and not f['contacts']
            assert f['ms']==f['elapsedMs']==elapsed
            if tick not in STEPS:
                continue
            key=f'{clock}-{ref}-{tick}'
            row=proof['rows'][key]
            assert row['camera']==CAMERA and row['tick']==tick and row['ms']==elapsed
            assert row['actor']['team']==tape['team']=='cyan'
            assert all(row['actor'][k]==f[k] for k in ('x','y','z','yaw','grounded','crouching','isMoving'))
            for view in ENGINES:
                record=row[view]
                mask=record['mask']
                assert mask['onBody']==mask['body']>0
                path=OUT/stage/f'{view}-{key}.webp'
                assert sha256(path.read_bytes()).hexdigest()==record['sha256']
                with Image.open(path) as img:
                    assert img.size==FRAME_SIZE
                x,y,u,v=record['boundsLTRB']
                assert 0<x<u<FRAME_SIZE[0] and 0<y<v<FRAME_SIZE[1]
        assert elapsed==tape['ms']
    return proof,book


def compare(verify):
    (before,left),(after,right)=map(validate,STAGES)
    assert before['chrome']==after['chrome'] and before['mapRevision']==after['mapRevision']
    assert left['blocks']==right['blocks'] and left['radius']==right['radius']
    photos=[]
    visits=[]
    for a,b in zip(left['traces'],right['traces'],strict=True):
        clock,_,_,reference,replacement=a['spec']
        assert all(a[k]==b[k] for k in ('spec','goal','spawn','plan','team','model','slot'))
        case=dict(clock=clock,reference=reference,replacement=replacement)
        visits.append(dict(**case,beforeMs=a['ms'],afterMs=b['ms'],savedMs=a['ms']-b['ms']))
        for step in STEPS:
            key=f'{clock}-{reference}-{step}'
            old,new=(proof['rows'][key] for proof in (before,after))
            assert old['ms']==new['ms']
            delta=round(math.hypot(*(old['actor'][k]-new['actor'][k] for k in ('x','z')))*1000,3)
            for view in ENGINES:
                p,q=old[view],new[view]
                assert p['background']==q['background']
                first,last=(f'loft/{s}/{view}-{key}.webp' for s in STAGES)
                diff=t.differences(OUT.parent/first,OUT.parent/last)
                photos.append(dict(**case,step=step,view=view,ms=old['ms'],before=first,after=last,
                                   separationMm=delta,beforePixels=p['mask']['body'],afterPixels=q['mask']['body'],
                                   changed=diff['pixels'],strong=diff['strong']))
    script=b'const loftPhotographs = '+encode(photos)+b';\n'
    report=dict(renderRevision=before['mapRevision'],browser=before['chrome'],camera=CAMERA,
                size=FRAME_SIZE,backgroundMatches=len(photos),visits=visits,
                traces={s:dict(sha256=p['trace'],server=p['server']) for s,p in zip(STAGES,(before,after))},
                jsSha256=sha256(script).hexdigest(),photographs=photos)
    if verify:
        assert script==(OUT/'frames.js').read_bytes()
        assert json.loads(encode(report))==json.loads((OUT/'comparison.json').read_bytes())
    else:
        (OUT/'frames.js').write_bytes(script)
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified',len(photos),'photo pairs. Saved ms:',[x['savedMs'] for x in visits])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','compare','verify'))
    parser.add_argument('--before',type=Path,default=WORK.parent/'glasswing-live')
    parser.add_argument('--after',type=Path,default=WORK.parent/'undertow-live')
    parser.add_argument('--before-url',default='http://127.0.0.1:5081')
    parser.add_argument('--after-url',default='http://127.0.0.1:7246')
    args=parser.parse_args()
    if args.action=='capture':
        for stage in STAGES:
            capture(stage,getattr(args,stage+'_url'),getattr(args,stage))
    else:
        compare(args.action=='verify')
