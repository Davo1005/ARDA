"""Verify Tuglight from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/tuglight'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY = 'harbor'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    tour=read('tour/tour')
    assert digest(ROOT/'tour/steps.json.gz')==tour['sha256']
    assert len(tour['photos'])==28
    for name,checksum in tour['photos'].items():
        assert digest(ROOT/'tour'/name)==checksum,name
    assert all(row['visits']==19 and row['maxYawDelta']<1e-10 for row in tour['loops'])
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==18 and row['pictures']==36 and row['samples']==510
    for name,checksum in viewer['files'].items():
        assert digest(ROOT/name)==checksum,name


def verify():
    release, checks, routes = read('release'), read('checks/regression'), read('routes/comparison')
    atlas = read('atlas')['sectors']
    assert len(atlas)==24 and [k for k,v in atlas.items() if v['before']!=v['after']]==[KEY]
    assert release['worlds']=={k:v['after'] for k,v in atlas.items()}
    assert release['changedWorlds']==[KEY] and release['artWorlds']==[KEY]
    assert set(checks['geometry']['unchanged'])==set(atlas)
    assert checks['geometry']['totals']==dict(meshes=814,faces=662421,instances=966)
    story=checks['breakwater']['explore']
    assert (story['poses'],story['matched'],story['delivery'])==(60,56,4)
    assert checks['breakwater']['circuits']['damagingShots']==2040
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert not any(v['raw']['pixels'] for v in read('plates')['views'].values())
    changed=['client.js','assets/worlds/harbor/scene.js','assets/worlds/harbor/sounding.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('timing')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        assert test['activeFrames']==test['fullFrames']>=200
        assert test['activeCallbacks']==(test['activeFrames'] if stage=='after' else 0)
        assert test['deliveryFaces']==(20 if stage=='after' else 0)
        assert test['matchFaces']==test['markedFrames']==0
        for part in ('native','paths','masks','bare','edge'):
            blob=gzip.decompress((ROOT/'routes'/f'{stage}-{part}.json.gz').read_bytes())
            record=json.loads(blob)
            if part=='native':
                assert record['server']==test['server'] and len(record['rays'])==440
            if part=='paths':
                assert record['positions']==13140 and record['shots']==7808
            if part in ('masks','bare'):
                assert record['revision']==test['revision']
                if stage=='before':
                    assert len(record['floors'])==1064
                else:
                    baseline=gzip.decompress((ROOT/'routes'/f'before-{part}.json.gz').read_bytes())
                    assert sha256(baseline).hexdigest()==record['base'] and not any(record['rows'].values())
                    restored=dict(json.loads(baseline),revision=test['revision'])
                    raw=json.dumps(restored,sort_keys=True,separators=(',',':')).encode()
                    assert sha256(raw).hexdigest()==record['full']
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    assert sum(r['hits'] for r in routes['shots']['cover'].values())==192
    assert sum(r['blocked'] for r in routes['shots']['cover'].values())==200
    assert routes['shots']['hose']==dict(clear=48,interceptions=8)
    groups=[group for k in ('masks','bare') for mode in routes[k]['readings'].values() for group in mode.values()]
    assert sum(g['total'] for g in groups)==3192
    assert len(routes['angles'])==32
    assert all(count==0 for k,count in routes['angles'].items() if k.endswith('/active') or '/rear/' in k)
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
        edge=salt[tag]['edge']
        assert edge['visits']==1005 and edge['veto']['closerWhenNear']==34
        assert edge['extended']['closerWhenNear']==(100 if tag=='a1First' else 134)
    for key,rows in read('water/air')['modes'].items():
        assert len(rows)==8 and all(r['weather']=='rain' and not r['sheltered'] for r in rows)
        assert all(r['pixels'] and not (r['drift'] or r['outside']) for r in rows)
        assert len({r['clean'] for r in rows})==(8 if key.endswith('-1') else 1)
    for width,trip in read('ferry/comparison').items():
        assert trip['differences']['arrived-safe']['pixels']==0
        for shot in trip['frames'].values():
            assert digest(ROOT/'ferry'/shot['file'])==shot['sha256']
        seal=read('seal/study')[width]
        assert digest(ROOT/'seal'/(width+'.png'))==seal['frames']['safe']['sha256']
        assert seal['delta']['strong']>0
    water=read('water/comparison')
    assert len(water['runs'])==3
    for run in water['runs']:
        assert run['revision']==release['worlds'][KEY] and run['sources']==release['changedFiles']
        assert run['reset'] and len(run['frames'])==6
        for frame in run['frames']:
            if frame.get('file'):
                assert digest(ROOT/'water'/frame['file'])==frame['sha256']
            if frame['stage']=='water':
                for key in ('webgl','canvas'):
                    test=frame[key]
                    assert test['changes']>0 and not test['outside'] and not test['drift']
                assert frame['postcard']==frame['screen']['rgba']
    check_views()
    print('24 worlds, 144 atlas images, 18 comparisons, 3,192 masks and both Salt Archive planning orders passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and tug scripts match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
