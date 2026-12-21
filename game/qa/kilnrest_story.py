"""Verify Glaze Circuit's story, viewport, controls and same-click postcards."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
from shutil import copyfile

from seedrise_story import check_row, collect, digest, MODES, read, record, ROUTE, STAGES, WIDTHS, write
import kilnrest_story_fit as fit
import kilnrest_story_rotate as rotate

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/kilnrest/story'
SCRATCH=Path('.local-check/kilnrest-story')


def compare(a,b):
    for row in (a,b):
        check_row(row,True)
    for name in ('mode','width','height','initial','zoomed','restored','reopened','ordinary'):
        assert a[name]==b[name],name
    fixed=0
    for old,new in zip(a['visits'],b['visits'],strict=True):
        x,y=old['screen'],new['screen']
        assert dict(old,screen=y)==new
        assert dict(x['pose'],yaw=y['pose']['yaw'])==y['pose']
        assert abs(x['pose']['yaw']-y['pose']['yaw'])<1e-10
        assert dict(x,pose=y['pose'],revision=y['revision'],frame=y['frame'],raw=y['raw'],overflow=y['overflow'])==y
        assert not any(y['overflow'])
        if x['overflow'][1]:
            assert y['raw'][0]==x['raw'][0] and y['raw'][1]<x['raw'][1]
            fixed+=1
        else:
            assert y['frame']==x['frame'] and y['raw']==x['raw']
    assert fixed==(16 if b['width']==1120 else 0)
    for old,new in zip(a['paths'],b['paths'],strict=True):
        assert old['probe']==new['probe']
    matched=0
    for old,new in zip(a['cards'],b['cards'],strict=True):
        assert old['file']==new['file']
        changed=b['width']==1120 and new['step']=='repair' and not new['expanded']
        if changed:
            assert old['frame']==[1044,628] and new['frame']==[1044,567]
            assert old['sha256']!=new['sha256']
        else:
            assert old['frame']==new['frame'] and old['sha256']==new['sha256']
            matched+=1
    return dict(width=b['width'],mode=b['mode'],visits=len(ROUTE),returns=3,restored=True,footerFixed=fixed,
                postcards=len(b['cards']),identical=matched,immediate=2,walks=len(b['paths']),photos=10)


def frame_pairs(a,b,vertices):
    assert a.keys()==b.keys()
    changed=fixed=unchanged=off=blocked=0
    profile,rim=[],[]
    for key,after in b.items():
        old=a[key]
        for k in ('stage','journal','expanded','entries','choices'):
            assert old[k]==after[k],(key,k)
        assert dict(old['camera'],yaw=after['camera']['yaw'])==after['camera']
        assert abs(old['camera']['yaw']-after['camera']['yaw'])<1e-10
        assert old['size'][0]==after['size'][0] or key.startswith(('568','400-','420-','470-','699-')),key
        assert not after['overflow'][0] and after['overflow'][1]<=old['overflow'][1],(key,after['overflow'])
        if old['overflow'][1] and not after['overflow'][1]:
            fixed+=1
        if after['overflow'][1]:
            unchanged+=1
        if old['off'] and not after['off']:
            blocked+=1
        if after['off']:
            off+=1
        assert set(after['off'])<=set(old['off']) and not after['clip'],key
        assert not any(after['overflow']) and not after['off']
        assert not after['filter'] or after['filter'][-1],key
        assert not after['hint'] or after['hint'][-1],key
        if 'minTouch' in after:
            assert after['minTouch']>=44 and after['clearance']>=(44 if key.split('-')[1]=='1' else 0),key
        changed+=int(old['size']!=after['size'])
        if after['expanded']:
            assert old['size']==after['size']
        if 'projection' in after:
            for r in (old,after):
                assert r['projection']==fit.project(r,vertices)
            assert after['projection']['profile']>0 and not after['projection']['overlap'],key
            profile.append(after['projection']['profile'])
            rim.append(after['projection']['rim'])
    return dict(views=len(a),fixed=fixed,stillScroll=unchanged,offscreen=off,restored=blocked,
                resized=changed,projected=len(profile),minProfile=min(profile),minRim=min(rim))


def read_layouts(folder):
    builds={}
    for tag in STAGES:
        layouts=[read(folder/tag/f'fit-{mode}-{width}.json')for mode in MODES for width in WIDTHS]
        builds[tag]=dict(layouts=layouts,rotate=read(folder/tag/'rotate.json'))
    return builds


def archive(folder=None):
    path=ROOT/'tour.json'
    records=ROOT/'layouts.json.gz'
    if folder:
        ROOT.mkdir(exist_ok=True,parents=True)
        builds={tag:[read(folder/tag/f'{mode}-{width}.json') for mode in MODES for width in WIDTHS]
                for tag in STAGES}
        tests=read_layouts(folder)
        records.write_bytes(gzip.compress(json.dumps(tests,separators=(',',':')).encode(),mtime=0))
    else:
        builds=read(path)['builds']
        assert read(path)['layouts']==digest(records)
        tests=json.loads(gzip.decompress(records.read_bytes()))
    photos,checks={},[]
    for tag,rows in builds.items():
        assert len(rows)==4 and len({v['revision']for v in rows})==1
        for row in rows+tests[tag]['layouts']+[tests[tag]['rotate']]:
            assert row['revision']==rows[0]['revision'] and not row['errors']
            images={**row['photos'],**{card['file']:card['sha256']for card in row.get('cards',[])}}
            for name,sha in images.items():
                target=ROOT/(tag+'-'+name)
                if folder:
                    copyfile(folder/tag/name,target)
                assert digest(target)==sha
                photos.setdefault(name,{})[tag]=sha
    matches=[compare(a,b)for a,b in zip(builds['before'],builds['after'],strict=True)]
    for a,b in zip(tests['before']['layouts'],tests['after']['layouts'],strict=True):
        assert a['vertices']==b['vertices'] and len(b['vertices'])==112
        stats=frame_pairs(a['rows'],b['rows'],b['vertices'])
        checks.append(dict(mode=b['mode'],touch=b['touch'],**stats))
    turns=frame_pairs(tests['before']['rotate']['rows'],tests['after']['rotate']['rows'],b['vertices'])
    assert sum(c['views']for c in checks)==920 and turns['views']==240
    assert len(photos)==63 and sum(m['identical']for m in matches)==28
    assert all(list(pair)==list(STAGES)for pair in photos.values())
    summary=dict(builds=builds,matches=matches,photos=photos,layouts=digest(records),checks=checks,rotation=turns)
    if folder:
        write(path,summary)
    assert read(path)==summary
    print('108 story views, 32 postcards,',len(photos),'photo pairs')
    print(checks,turns)


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=collect(browser,url.rstrip('/'),touch,'webgl',folder)
    write(folder/'tour.json',row)
    builds=read(ROOT/'tour.json')['builds']
    index=0 if touch else 1
    expected=builds['after'][index]
    assert expected['revision']==row['revision']
    assert [v['sha256']for v in row['cards']]==[v['sha256']for v in expected['cards']]
    return dict(compare(builds['before'][index],row),input='touch' if touch else 'keyboard',
                revision=row['revision'],browserErrors=row['errors'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'seal','verify','live'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--url')
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:7303' if args.action=='after'else 'http://127.0.0.1:5081')
    if args.action in STAGES:
        record(url,args.folder/args.action)
        fit.record(url,args.folder/args.action)
        rotate.record(url,args.folder/args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        archive(args.folder if args.action=='seal'else None)
