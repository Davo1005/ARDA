"""Ink Junction public Hand press. Pair the six runs of imprint_tour and verify offline."""
import argparse
import shutil
from pathlib import Path

from presswell_jar import BUILDS, read, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/presswell/story'
CASES=((320,'webgl',False),(1120,'webgl',True),(320,'canvas',False),
       (1120,'canvas',False),(1120,'webgl',False),(320,'webgl',True))


def case(r):
    return r['width'],r['mode'],r['motion']


def compare(a,b):
    assert case(a)==case(b) and a['walk']==b['walk']
    assert a['walk']['clearance']>.45 and a['walk']['metres']>.25
    for r in (a,b):
        assert not r['errors'] and len(r['visits'])==(24 if r['motion'] else 22)
        steps=[s['stage'] for s in r['visits']]
        assert {'choose','ready','proof','red','mint','tower'}<=set(steps)
        assert steps.count('restored')==2 and steps[-1]=='restored'
        assert steps.count('print')==(4 if r['motion'] else 0)
        assert len(r['cards'])==int(r['motion'] or case(r)==CASES[0])
        for card in r['cards']:
            assert card['exactFrame'] and card['world']=='melbourne' and card['caption']=='Sunbird print'
    for old,new in zip(a['cards'],b['cards'],strict=True):
        assert old['pose']==new['pose']
        if a['width']==320:
            assert old['frame']==[288,197] and new['frame']==[334,205]
        else:
            assert old['frame']==new['frame']
    count=0
    for old,new in zip(a['visits'],b['visits'],strict=True):
        assert old['camera']==new['camera'] and old['stage']==new['stage']
        if 'frame' in old and a['width']==320:
            assert old['frame']['width']==290 and old['frame']['height']==198.71875
            assert new['frame']==dict(x=-8,y=267.640625,width=336,height=207)
            count+=1
        else:
            assert old==new
    return dict(width=b['width'],mode=b['mode'],motion=b['motion'],visits=len(b['visits']),
                reframed=count,sameRouteAsPreview=True,restored=True,postcards=len(b['cards']))


def gallery(row):
    prefix='motion' if row['motion'] else 'still'
    w=row['width']
    engine=row['mode']
    stages=['choose','wrong','handle','proof']
    if row['motion']:
        stages.append('stroke')
    assert set(row['photos'])=={f'{engine}-{w}-{prefix}-{s}.jpg' for s in stages}
    for stage in stages:
        if row['motion'] and stage!='stroke':
            continue
        label='canvas'+stage.title() if engine=='canvas' else stage
        yield f'{label}-{w}.jpg',f'{engine}-{w}-{prefix}-{stage}.jpg'


def build(source=None):
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        data=dict(builds={k:read(source/k/'tour.json') for k in BUILDS})
    else:
        data=read(ROOT/'tour.json')
    before,after=(data['builds'][k] for k in BUILDS)
    matches=[compare(a,b) for a,b in zip(before,after,strict=True)]
    photos={}
    for k,rows in data['builds'].items():
        assert tuple(case(r) for r in rows)==CASES and len({r['revision'] for r in rows})==1
        for row in rows:
            if source:
                for name,sha in row['photos'].items():
                    assert digest(source/k/name)==sha
            for alias,name in gallery(row):
                target=ROOT/f'{k}-{alias}'
                if source:
                    shutil.copyfile(source/k/name,target)
                assert digest(target)==row['photos'][name]
                photos.setdefault(alias,{})[k]=digest(target)
            for card in row['cards']:
                target=ROOT/(k+'-'+card['file'])
                if source:
                    shutil.copyfile(source/k/card['file'],target)
                assert digest(target)==card['sha256']
    assert len(photos)==18 and all(set(v)==set(BUILDS) for v in photos.values())
    if source:
        write(ROOT/'tour.json',dict(data,matches=matches,photos=photos))
    else:
        assert data['matches']==matches and data['photos']==photos
    print('Hand press, 136 paired visits,',sum(m['reframed'] for m in matches),
          'changed frames, six postcards and 18 photograph pairs')


def verify():
    build()


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    from imprint_tour import run
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=run(browser,url.rstrip('/'),folder,320 if touch else 1120,False,True)
    write(folder/'tour.json',row)
    index=CASES.index(case(row))
    builds=read(ROOT/'tour.json')['builds']
    match=compare(builds['before'][index],row)
    expected=builds['after'][index]
    assert row['visits']==expected['visits'] and row['revision']==expected['revision']
    return dict(match,input='touch' if touch else 'keyboard',photos=len(row['photos']),
                browserErrors=row['errors'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['verify','seal'])
    parser.add_argument('folder',nargs='?',type=Path)
    args=parser.parse_args()
    if args.action=='seal' and not args.folder:
        parser.error('seal requires a folder containing the two imprint_tour runs')
    if args.action=='seal':
        build(args.folder)
    else:
        verify()
