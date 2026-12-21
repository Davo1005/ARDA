"""Check the Waxmark release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/waxmark'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='tideglass-works'
ART='assets/worlds/tideglass-works/flask.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        if name=='fault':
            assert not delta['pixels']
        elif name=='water' and zoom=='1':
            assert delta['pixels']>0
        elif stance=='s' or name=='water':
            assert delta['strong']>0
    assert sum(bool(change['pixels']) for change in shots['changes'].values())==164
    story=read('story/tour')
    assert len(story['photos'])==32 and len(story['matches'])==2
    for record in story['matches']:
        assert record['visits']==28 and record['wide']==8 and record['restored'] and record['replayed']
        assert record['choices']==16 and record['walks']==5 and record['survey']==16
        assert all(min(row['changed'])>0 and not row['outside'] and row['drops']==3 and row['splice']==6 for row in record['frames'].values())
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['errors'] and len(run['visits'])==28 and len(run['wide'])==8
            assert run['revision']==atlas[KEY][stage]
            assert run['visits'][0]['camera']['zoom'] and run['visits'][0]['step']=='pump'
            samples=[row['samples']for row in run['wide']if 'file'in row.get('samples',{})]
            assert len(samples)==8
            for sample in samples:
                raw=gzip.decompress((ROOT/'story'/sample['file']).read_bytes())
                assert sha256(raw).hexdigest()==sample['sha256']
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==224 and r['pictures']==448 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Water point','Half gate'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/07-crew-now.webp','assets/sector-atlas/07-front-now.webp']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==54 and fit['addedVertices']==216
    assert fit['mesh']=='tideglass-pump'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    assert all(v['triangles']==54 and v['seals']==3 and v['marginMm']==4.5 for v in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663851,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (178,232)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['tideglass']
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==34974 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and not sector['pursuits']['pursuitContacts']
    assert sector['visits']['visits']==80 and not sector['visits']['wallContacts']
    circuit=sector['circuits']
    assert circuit['routes']==88 and circuit['botLegs']==82 and circuit['doorReturns']==96
    assert circuit['shots']==129056 and circuit['damagingShots']==424
    assert circuit['protectedStarts']==256 and sector['explore']['matched']==52
    assert sector['openings']['races']==128 and sector['arrivals']['samples']==27054
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==142
    for place in ('halfGate','waterPoint'):
        for engine in ('WebGL','Canvas'):
            trial=checks['stations'][place][engine]
            assert not trial['changedTarget'] and not trial['outside']
            assert not trial['overlap']
    timing=read('timing')
    assert digest(ROOT/'timing.json.gz')==timing['blocksSha256']
    assert set(timing['modes'])=={'webgl','canvas','narrow'}
    assert all(v['summary']['game']['blocks']==144 for v in timing['modes'].values())
    assert timing['versions']['control']==atlas[KEY]['before']
    for stage in ('before','after'):
        assert timing['versions'][stage]==atlas[KEY][stage]
        sound=checks['audio'][stage]
        assert sound['defaults']==dict(bed=False,steps=False) and sound['persisted'] and not sound['pageErrors']
    assert release['serverSha256']==checks['assemblies']['after']
    assert {v['input'] for v in read('live')}=={'touch','keyboard'}
    assert all(v['visits']==28 and v['choices']==16 and v['wide']==8 and v['sameAsPreview']
               and v['restored'] and not v['browserErrors'] for v in read('live'))
    kiln=read('kiln/comparison')
    assert kiln['server']==checks['assemblies']['before']
    assert digest(ROOT/'kiln/trials.json.gz')==kiln['sha256']
    assert kiln['revisions'][0]==atlas['kiln-arcade']['after']
    assert kiln['lateral']['bothToA6only']==26 and kiln['lateral']['after']['A6only']==49
    assert kiln['sight']['firstMutualSightAndDamage']==[37,65] and kiln['sight']['exactTracks']==32
    assert kiln['deck']['unchangedEntries']==128 and not kiln['changedTrips']
    walk=read('walk/walk')
    assert walk['revision']==atlas['harbor']['after']
    archive=ROOT/'walk/frames.json.gz'
    assert digest(archive)==walk['sha256']
    traces=json.loads(gzip.decompress(archive.read_bytes()))
    assert walk['choices']==272 and walk['poses']==144 and walk['regular']==32
    assert all(r['afterCrouchMm']==950 for r in walk['walks'])
    assert [r['switches']for r in walk['held']]==[2,2,0]
    cards=[]
    for tag in ('old','new'):
        for run in traces['walks'][tag]['runs']:
            assert run['revision']==walk['revision'] and not run['errors']
            cards.extend(run['shots'].values())
        for run in traces['cards'][tag]:
            cards.extend(row['postcard']for row in run['rows'].values()if 'postcard'in row)
    for view in traces['sweep']:
        cards.extend(dict(file=row['photo'],sha256=row['sha256'])for row in view['records']if 'photo'in row)
    assert len(cards)==walk['photos']==46
    for card in cards:
        assert digest(ROOT/'walk'/card['file'])==card['sha256']
    layout=read('layout/report')
    assert len(layout['results'])==5
    assert all(screen['trial']['bottomInset']>=0 for screen in layout['results'])
    for tag,screens in layout['runs'].items():
        for screen in screens:
            assert len(screen['rows'])==7 and not screen['errors']
            if tag=='trial':
                assert screen['stylesheet']==digest(WEB/'yard.css')
            for r in screen['rows']:
                if 'photo' in r:
                    assert digest(ROOT/'layout'/r['photo'])==r['sha256']
    fit=read('fit/verification')
    assert fit['css']==digest(WEB/'yard.css')==read('fit/portable')['changed']['yard.css']
    assert fit['archive']==digest(ROOT/'fit/runs.json.gz')
    assert fit['screens']==[v['size'] for v in layout['results']]
    assert fit['ports']==[5080,5081] and [r['width']for r in fit['story']]==[1120,320]
    for measured,design in zip(layout['runs']['shipped'],layout['runs']['trial'],strict=True):
        assert measured['stylesheet']!=design['stylesheet']
        for row in design['rows']:
            if 'photo'in row:
                assert digest(ROOT/'fit'/row['photo'].replace('trial-','live-'))==row['sha256']
    for record in fit['story']:
        assert record['visits']==28 and record['choices']==record['survey']==16
        assert record['revision']==atlas[KEY]['after'] and len(record['frames'])==8
        assert sum(r['resized']for r in record['frames'].values())==(4 if record['width']==1120 else 0)
    release['changedFiles']['yard.css']=fit['css']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 224 photo pairs, 88 routes and 129,056 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog, Tideglass Works flasks and desktop stylesheet match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
