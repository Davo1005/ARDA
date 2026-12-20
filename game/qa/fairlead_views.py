"""Cyan 5 in Spindle Quay. Test both edges of the rail contact interval."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from playwright.sync_api import sync_playwright

import tiller_views as t
import undertow_loft as loft
from keelson_views import CAMERAS
from tiller_trace import gap
from tiller_views import FRAME_SIZE, ENGINES, STAGES, read, store, encode, digest

OUT=t.ROOT/'fairlead/views'
WORK=loft.WORK.parent/'fairlead-views'
SPECS=[[97,2,0,198,dt] for dt in (37,38,63,64)]
STEPS=(208,209,210,212,215,217)
PRIMARY=loft.CAMERA
REVERSE=CAMERAS['market']


def movement(stage,pub):
    with patch.multiple(loft,OUT=OUT,WORK=WORK,SPECS=SPECS):
        return loft.movement(stage,pub)


def save_frame(stage,key,png,record):
    name=f'{key}.webp'
    baseline=OUT/'before'/name
    if stage=='after' and baseline.is_file():
        with Image.open(BytesIO(base64.b64decode(png))) as raw, Image.open(baseline) as ref:
            if raw.size==ref.size and raw.convert('RGB').tobytes()==ref.convert('RGB').tobytes():
                record.update(path=f'views/before/{name}',sha256=sha256(baseline.read_bytes()).hexdigest())
                return
    t.save(OUT/stage,key,png,record)
    record['path']=f'views/{stage}/{name}'


def capture(stage,url,pub):
    folder=OUT/stage
    folder.mkdir(parents=True,exist_ok=True)
    book=movement(stage,pub)
    result=dict(trace=digest(book),server=book['server'],rows={},camera=PRIMARY,reverse=REVERSE)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=t.boot(browser,url)
        result.update(chrome=browser.version,mapRevision=revision)
        assert book['mapRevision']==revision
        t.verify_feet(page,[[c[k] for k in ('x','y','z')] for c in (PRIMARY,REVERSE)])
        batch={}
        for tape in book['traces']:
            actors=t.poses(page,tape)
            dt=tape['spec'][-1]
            for tick in STEPS:
                key=f'{dt}-{tick}'
                f=tape['frames'][tick]
                actor=actors[tick]
                for cam in (PRIMARY,REVERSE):
                    assert math.hypot(actor['x']-cam['x'],actor['z']-cam['z'])>2*book['radius']
                q=dict(camera=PRIMARY,actors=[actor],target='c5',timeMs=4500+f['elapsedMs'],active=False)
                batch[key]=q
                batch['reverse-'+key]=dict(q,camera=REVERSE)
                row=result['rows'][key]=dict(tick=tick,ms=f['elapsedMs'],actor=actor,railMm=gap(book,f,40))
                for engine in ENGINES:
                    shot=page.evaluate(t.DRAW,dict(q=q,gpu=engine=='webgl'))
                    record=row[engine]=dict(pixels=shot['count'],strong=shot['strong'],
                                            boundsLTRB=shot['box'],background=shot['background'])
                    save_frame(stage,f'{engine}-{key}',shot['pixels'],record)
        for engine in ENGINES:
            t.setup(page,engine)
            masks=t.distinct(page,batch)
            for key,row in result['rows'].items():
                row[engine].update(mask=masks[key],reverse=masks['reverse-'+key])
            print(stage,engine,'minimum visible pixels by side',
                  [min(r[engine][side]['body'] for r in result['rows'].values()) for side in ('mask','reverse')],
                  flush=True)
        store(folder/'photographs.json.gz',result)
        page.close()


def validate(stage):
    proof=read(OUT/stage/'photographs.json.gz')
    book=read(OUT/(stage+'.json.gz'))
    assert digest(book)==proof['trace'] and book['server']==proof['server']
    assert book['mapRevision']==proof['mapRevision']
    assert [x['spec'] for x in book['traces']]==SPECS
    assert proof['camera']==PRIMARY and proof['reverse']==REVERSE
    assert len(proof['rows'])==len(SPECS)*len(STEPS)
    for tape in book['traces']:
        clock,phase,fixed,ref,replacement=tape['spec']
        elapsed=0
        collision=stage=='before' and replacement in (38,63)
        for tick,f in enumerate(tape['frames']):
            dt=replacement if tick==ref-phase else [3,clock,36,100,5,43,2,56][(tick+phase)%8]
            elapsed+=dt
            assert f['tick']==tick and f['dt']==dt and f['grounded']
            assert f['contacts']==int(collision and tick>=209)
            if collision and tick==209:
                assert gap(book,f,40)<1e-8
            else:
                assert gap(book,f,40)>0
            assert f['ms']==f['elapsedMs']==elapsed
            if tick not in STEPS:
                continue
            key=f'{replacement}-{tick}'
            row=proof['rows'][key]
            assert row['tick']==tick and row['ms']==elapsed
            assert row['railMm']==gap(book,f,40)
            assert row['actor']['wallContactSequence']==f['contacts']
            assert row['actor']['team']==tape['team']=='cyan'
            assert all(row['actor'][k]==f[k] for k in ('x','y','z','yaw','grounded','crouching','isMoving'))
            for view in ENGINES:
                record=row[view]
                for mask in (record['mask'],record['reverse']):
                    assert mask['onBody']==mask['body']>0
                assert record['path'] in {f'views/{s}/{view}-{key}.webp' for s in ('before',stage)}
                path=OUT.parent/record['path']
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
    rail=dict(primary=PRIMARY,reverse=REVERSE,block40=left['blocks'][40],playerRadius=left['radius'],visits=[])
    photos=[]
    visits=[]
    for a,b in zip(left['traces'],right['traces'],strict=True):
        clock,_,_,reference,replacement=a['spec']
        assert all(a[k]==b[k] for k in ('spec','goal','spawn','plan','team','model','slot'))
        assert a['ms']==b['ms']
        if replacement in (37,64):
            assert a==b
        else:
            assert a['frames'][:209]==b['frames'][:209]
        case=dict(clock=clock,reference=reference,replacement=replacement)
        visits.append(dict(**case,beforeMs=a['ms'],afterMs=b['ms'],savedMs=a['ms']-b['ms']))
        marks=dict(**case)
        for stage,proof,book,run in zip(STAGES,(before,after),(left,right),(a,b)):
            groups=[proof['rows'][f'{replacement}-{tick}'] for tick in STEPS]
            closest=min(run['frames'],key=lambda f:gap(book,f,40))
            masks={engine:{side:min(row[engine][side]['body'] for row in groups)
                           for side in ('mask','reverse')} for engine in ENGINES}
            marks[stage]=dict(contacts=run['frames'][-1]['contacts'],minMaskPixels=masks,
                              closestTick=closest['tick'],closestMm=gap(book,closest,40),
                              step209Mm=gap(book,run['frames'][209],40))
        rail['visits'].append(marks)
        for step in STEPS:
            key=f'{replacement}-{step}'
            old,new=(proof['rows'][key] for proof in (before,after))
            assert old['ms']==new['ms']
            delta=round(math.hypot(*(old['actor'][k]-new['actor'][k] for k in ('x','z')))*1000,3)
            for view in ENGINES:
                p,q=old[view],new[view]
                assert p['background']==q['background']
                if step==208 or replacement in (37,64):
                    assert p==q
                first,last=p['path'],q['path']
                diff=t.differences(OUT.parent/first,OUT.parent/last)
                assert (diff['pixels']==0)==(first==last)
                photos.append(dict(**case,step=step,view=view,ms=old['ms'],before=first,after=last,
                                   beforeRailMm=round(old['railMm'],3),afterRailMm=round(new['railMm'],3),
                                   beforeContacts=old['actor']['wallContactSequence'],
                                   afterContacts=new['actor']['wallContactSequence'],
                                   separationMm=delta,beforePixels=p['mask']['body'],afterPixels=q['mask']['body'],
                                   changed=diff['pixels'],strong=diff['strong']))
    script=b'const loftPhotographs = '+encode(photos)+b';\n'
    report=dict(renderRevision=before['mapRevision'],browser=before['chrome'],camera=PRIMARY,
                size=FRAME_SIZE,backgroundMatches=len(photos),visits=visits,
                traces={s:dict(sha256=p['trace'],server=p['server']) for s,p in zip(STAGES,(before,after))},
                jsSha256=sha256(script).hexdigest(),photographs=photos)
    if verify:
        assert rail==json.loads((OUT/'readability.json').read_bytes())
        assert script==(OUT/'frames.js').read_bytes()
        assert json.loads(encode(report))==json.loads((OUT/'comparison.json').read_bytes())
    else:
        (OUT/'readability.json').write_bytes((json.dumps(rail,indent=2)+'\n').encode())
        (OUT/'frames.js').write_bytes(script)
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified',len(photos),'photo pairs. Saved ms:',[x['savedMs'] for x in visits])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    args=parser.parse_args()
    if args.action in STAGES:
        pub,port=('undertow-live',5081) if args.action=='before' else ('fairlead-live',7247)
        capture(args.action,args.url or f'http://127.0.0.1:{port}',args.publication or WORK.parent/pub)
    else:
        compare(args.action=='verify')
