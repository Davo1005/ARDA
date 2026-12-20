"""Verify Foilmark from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/foilmark'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY = 'salt-archive'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    views = read('views/capture')
    assert len(views['views'])==21 and len(views['files'])==63
    for name,checksum in views['files'].items():
        assert digest(ROOT/'views'/name)==checksum,name
    for mode in ('webgl','canvas','narrow'):
        for direction in ('west','east','left','right'):
            assert views['views'][f'{mode}-{direction}']['tabs']['strong']>500
        for direction in ('south','front'):
            assert not views['views'][f'{mode}-{direction}']['tabs']['pixels']
    assert views['models']['after']==dict(faces=728,removed=3,added=55)
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==42 and row['pictures']==63 and row['samples']==2010
    for name,checksum in viewer['files'].items():
        assert digest(ROOT/name)==checksum,name


def verify():
    release, checks, routes = read('release'), read('checks/regression'), read('routes/comparison')
    atlas = read('atlas')['sectors']
    assert len(atlas)==24 and all(v['before']!=v['after'] for v in atlas.values())
    assert release['worlds']=={k:v['after'] for k,v in atlas.items()}
    assert set(release['changedWorlds'])==set(atlas) and release['artWorlds']==[KEY]
    assert set(checks['geometry']['unchanged'])==set(atlas)-{KEY}
    assert [r[:2] for r in checks['geometry']['changedMesh']]==[
        ['frontline-screen-5',676],['frontline-screen-5',728]]
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert {k for k,s in read('plates')['views'].items() if s['raw']['pixels']}=={'Missing record'}
    changed=['assets/sector-atlas/06-machine-now.webp','assets/frontline-art.js',
             'assets/worlds/salt-archive/brinefold.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('views/capture')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        for part in ('native','bare','masks'):
            payload=(ROOT/'routes'/f'{stage}-{part}.json.gz').read_bytes()
            assert sha256(gzip.decompress(payload)).hexdigest()==test[part]
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    assert sum(r['hits'] for r in routes['shots'].values())==144
    assert sum(r['blocked'] for r in routes['shots'].values())==152
    groups=[group for k in ('masks','bare') for mode in routes[k].values() for group in mode.values()]
    assert sum(g['samples'] for g in groups)==2352 and routes['floorSamples']==784
    assert all(not (g['changedMasks'] or g['changedColourCounts']) for g in groups)
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    assert {row['input'] for row in read('live') if row['replayed'] and not row['browserErrors']}=={'keyboard','touch'}
    timing=read('timing')
    assert digest(ROOT/'timing.json.gz')==timing['blocksSha256']
    assert set(timing['modes'])=={'webgl','canvas','narrow'}
    for mode in timing['modes'].values():
        assert mode['summary']['game']['blocks']==144
    salt=read('salt/comparison')
    assert len(json.loads(gzip.decompress((ROOT/'salt/plot.json.gz').read_bytes())))==2010
    for tag in ('a1First','allyFirst'):
        controls=salt[tag]['control']['counts']
        counts=salt[tag]['fine']['counts']
        assert controls['visits']==725 and controls['longerBeforeGate']==7 and not controls['longer']
        assert counts['visits']==1005 and counts['lowerMinimumWhileNear']==166 and not counts['longer']
    emitter=read('emitter/summary')
    assert emitter['revision']==atlas[KEY]['after'] and emitter['server']==checks['assemblies']['after']
    assert sum(r['between'] for r in emitter['rooms'])==emitter['buildMs']['total']['n']==8
    baseline,trial=read('parallax/photos'),read('mirror/trial')
    assert baseline['assembly']==checks['assemblies']['after'] and trial['rack']['trailMarkers']==7
    assert len(baseline['runs'])==len(trial['runs'])==2
    for original,study in zip(baseline['runs'],trial['runs']):
        assert original['revision']==study['revision']==atlas['observatory']['after']
        assert original['returned'] and study['returned']
        assert len(original['frames'])==len(study['frames'])==4
        for a,b in zip(original['frames'],study['frames']):
            assert all(a[k]==b[k] for k in ('file','frame','step','camera','clue'))
            assert digest(ROOT/'parallax'/a['file'])==a['sha256']
            assert digest(ROOT/'mirror'/b['file'])==b['sha256']
    check_views()
    print('24 worlds, 144 atlas images, 42 comparisons, 2,352 masks and both Salt Archive planning orders passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog, archive cabinet and atlas match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
