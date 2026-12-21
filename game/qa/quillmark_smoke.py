"""Check the Quillmark release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/quillmark'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='gyumri'
ART='assets/worlds/gyumri/rekindle.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==224
    for key,delta in shots['changes'].items():
        if key.split('-')[1] in ('power','bank'):
            assert not delta['pixels']
    assert sum(bool(r['pixels'])for r in shots['changes'].values())==180
    story=read('story/tour')
    assert len(story['photos'])==40 and len(story['matches'])==2
    for result in story['matches']:
        assert result['visits']==70 and result['walks']==2 and result['survey']==12 and result['edges']==32
        assert result['sameRoutes'] and result['cards']==2 and result['restored']
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
        for build in story['builds'][stage]:
            assert len(build['cards'])==2
            for card in build['cards']:
                assert card['exactFrame'] and digest(ROOT/'story'/(stage+'-'+card['file']))==card['sha256']
    phone=next(d for d in story['builds']['after'] if d['width']==320)
    for label in ('lit','choose','whole'):
        for control in ('scenic','frontline'):
            w,h,overflow=phone['photos'][label]['buttons'][control]
            assert w>=44 and h>=44 and overflow==0
    skiff=read('skiff/report')
    assert digest(ROOT/'skiff/samples.json.gz')==skiff['samples']
    assert len(skiff['photos'])==26
    assert skiff['counts']['after']==skiff['counts']['before']==dict(visits=24,views=360,picks=168,outside=72)
    assert [r['height'] for r in skiff['stress']['after']]==[316,320,321,340,341]
    assert all(row['middle']>=44 and row['result']==['loaded',1] for row in skiff['stress']['after'])
    for name in ('yard.css','client.js','frontline-tour.js'):
        assert digest(WEB/name)==skiff['files']['after'][name]
    for name,value in skiff['photos'].items():
        assert digest(ROOT/'skiff'/name)==value
    colour=read('colour/report')
    assert digest(ROOT/'colour/runs.json.gz')==colour['archive']
    assert colour['maskPairs']==3264 and colour['hashes']==2176 and colour['captures']==20
    assert all(r['repeatsExact'] and r['changedMasks']==0 for r in colour['results'].values())
    assert digest(ROOT/'colour/low-front.rgba.gz')==read('colour/low-front')['archive']
    routes=read('lift/route')
    assert [r['width'] for r in routes]==[320,1120]
    for route in routes:
        assert route['restored'] and route['fullVisits']==27
        assert route['revision']==atlas['lisbon']['after']
        for sample in route['samples']:
            if 'file' in sample:
                assert digest(ROOT/'lift'/sample['file'])==sample['sha256']
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==276 and r['pictures']==552 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Evacuation van','Mended jar'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/15-crew-now.webp','yard.css','assets/sector-atlas/15-front-now.webp']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664237,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[['frontline-salvage',n]for n in (1232,1232)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['coalclay']
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART) and fit['faces']==1232 and fit['vertices']==3098
    assert len(fit['sides'])==2 and all(min(row['current'].values())>=12 for row in fit['sides'])
    assert sector['stamp']['moved']==fit['movedFaces']==30 and sector['stamp']['verticesMoved']==fit['movedVertices']==164
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==4012 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and not sector['pursuits']['pursuitContacts']
    assert sector['shots']['acceptedShots']==669696 and sector['shots']['damagingShots']==0
    assert sector['arrivals']['allIndependentXyzSamples']==25213 and sector['openings']['races']==128
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==142
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    stations=checks['stations']
    assert stations['preview']['checkedFiles']==85
    occupied=[r for r in stations.values()if isinstance(r,dict) and isinstance(r.get('WebGL'),dict)]
    assert len(occupied)==28
    for row in occupied:
        assert not any(row[engine]['changedTarget'] for engine in ('WebGL','Canvas'))
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    assert digest(ROOT/'timing.json.gz')==read('timing')['blocksSha256']
    for name in ('live','skiff/live'):
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        for r in rows:
            if name=='skiff/live':
                assert r['revision']==atlas['saffron-tideworks']['after'] and min(r['middle'])>=44
                assert r['taps']==['loaded','answer','home'] and r['restored']=='kiln-arcade'
            else:
                assert r['revision']==atlas[KEY]['after'] and r['restored'] and not r['browserErrors']
                assert r['visits']==70 and r['walks']==2 and r['survey']==12 and r['edges']==32
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 276 photo pairs, 8 postcards and 669,696 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Coalclay match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
