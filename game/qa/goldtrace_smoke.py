"""Verify Goldtrace from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/goldtrace'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY = 'observatory'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    views = read('views/capture')
    assert len(views['views'])==54 and len(views['files'])==108
    for name,checksum in views['files'].items():
        assert digest(ROOT/'views'/name)==checksum,name
    for key,record in views['views'].items():
        visible=sum(v>0 for v in record['markers'])
        assert visible==(1 if key.endswith('wax2') else 3),key
    geo=views['geometry']
    assert geo['retained']==598 and geo['added']==42 and geo['removed']==4 and geo['snow']==7
    tour=read('tour/tour')
    assert digest(ROOT/'tour/steps.json.gz')==tour['sha256']
    assert len(tour['photos'])==16
    for name,checksum in tour['photos'].items():
        assert digest(ROOT/'tour'/name)==checksum,name
    assert all(row['visits']==56 and row['maxYawDelta']<1e-10 for row in tour['loops'])
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==62 and row['pictures']==124
    for name,checksum in viewer['files'].items():
        assert digest(ROOT/name)==checksum,name


def verify():
    release, checks, routes = read('release'), read('checks/regression'), read('routes/comparison')
    atlas = read('atlas')['sectors']
    assert len(atlas)==24 and [k for k,v in atlas.items() if v['before']!=v['after']]==[KEY]
    assert release['worlds']=={k:v['after'] for k,v in atlas.items()}
    assert release['changedWorlds']==[KEY] and release['artWorlds']==[KEY]
    assert set(checks['geometry']['unchanged'])==set(atlas)-{KEY}
    assert [r[:2] for r in checks['geometry']['changedMesh']]==[
        ['frontline-screen-2',602],['frontline-screen-2',640]]
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert {k for k,s in read('plates')['views'].items() if s['raw']['pixels']}=={'Survey array','Blind interval'}
    changed=['assets/sector-atlas/02-front-now.webp','assets/sector-atlas/02-machine-now.webp',
             'assets/worlds/observatory/sunletter.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('views/capture')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        for part in ('native','bare','masks'):
            payload=(ROOT/'routes'/f'{stage}-{part}.json.gz').read_bytes()
            payload=gzip.decompress(payload)
            if stage=='after' and part!='native':
                delta=json.loads(payload)
                previous=gzip.decompress((ROOT/'routes'/f'before-{part}.json.gz').read_bytes())
                assert sha256(previous).hexdigest()==delta['base'] and delta['full']==test[part]
                source=json.loads(previous)
                source['revision']=delta['revision']
                for mode,rows in delta['rows'].items():
                    source['masks'][mode].update(rows)
                payload=json.dumps(source,sort_keys=True,separators=(',',':')).encode()
            assert sha256(payload).hexdigest()==test[part]
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    assert sum(r['hits'] for r in routes['shots'].values())==192
    assert sum(r['blocked'] for r in routes['shots'].values())==200
    groups=[group for k in ('masks','bare') for mode in routes[k].values() for group in mode.values() if 'samples' in group]
    assert sum(g['samples'] for g in groups)==3696 and routes['floorSamples']==1232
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
        controls, fine = salt[tag]['control'], salt[tag]['fine']
        assert controls['visits']==725 and controls['extended']['closerWhenNear']==2
        assert controls['veto']['closerWhenNear']==0 and controls['extended']['longer']==0
        assert fine['visits']==1005 and not fine['extended']['applied'] and not fine['veto']['applied']
    movement=routes['movement']
    assert movement['positions']==21687 and movement['openings']==128
    assert movement['firstSight']==dict(A=592,B=594,parked=597)
    witness=read('tug/photos')
    assert witness['assembly']==release['serverSha256']
    for run in witness['runs']:
        assert run['revision']==release['worlds'][witness['world']] and run['returned']
        assert all(pair['sameFrame'] and pair['samePane'] for pair in run['comparison'])
        for frame in run['frames']:
            assert digest(ROOT/'tug'/frame['file'])==frame['sha256']
    sweep=read('views/sweep')
    assert sweep['revision']==atlas[KEY]['after'] and len(sweep['modes'])==6
    for name,rows in sweep['modes'].items():
        assert len(rows)==61 and all(sum(r[:3])>0 for r in rows)
        assert rows[0][4] and rows[-1][4] and any(not r[4] for r in rows)
        assert sum(min(r[:3])>0 for r in rows)==(61 if name.endswith('-1') else 54)
    water=read('water/comparison')
    assert digest(GAME/'qa/goldtrace_water.js')==water['paintSha256']
    assert len(water['runs'])==3
    for run in water['runs']:
        assert run['revision']==release['worlds'][witness['world']]
        for frame in run['frames']:
            if frame.get('file'):
                assert digest(ROOT/'water'/frame['file'])==frame['sha256']
            if frame['stage']=='water':
                for key in ('webgl','canvas'):
                    test=frame[key]
                    assert test['changes']>0 and not test['outside'] and not test['drift']
                assert frame['postcard']==frame['screen']['rgba']
    check_views()
    print('24 worlds, 144 atlas images, 62 comparisons, 3,696 masks and both Salt Archive planning orders passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog, mirror rack and atlas match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
