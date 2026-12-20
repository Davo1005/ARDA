"""Verify Twinfoil from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/twinfoil'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY = 'opal-viaduct'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    tour=read('tour/tour')
    assert digest(ROOT/'tour/steps.json.gz')==tour['sha256']
    assert len(tour['photos'])==36
    for name,checksum in tour['photos'].items():
        assert digest(ROOT/'tour'/name)==checksum,name
    assert all(row['visits']==36 and row['maxYawDelta']<1e-10 for row in tour['loops'])
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==48 and row['pictures']==96 and row['samples']==612
    assert viewer['pixelReadback']['samples']==612
    for name,checksum in viewer['files'].items():
        assert digest(ROOT/name)==checksum,name


def verify():
    release, checks, routes = read('release'), read('checks/regression'), read('routes/comparison')
    atlas = read('atlas')['sectors']
    assert len(atlas)==24 and [k for k,v in atlas.items() if v['before']!=v['after']]==[KEY]
    assert release['worlds']=={k:v['after'] for k,v in atlas.items()}
    assert release['changedWorlds']==[KEY] and release['artWorlds']==[KEY]
    geom=checks['geometry']
    assert set(geom['unchanged'])==set(atlas)-{KEY}
    assert [row[:2] for row in geom['changedMesh']]==[['waypost-cues',425],['waypost-cues',429]]
    assert all(geom['before'][k]==geom['after'][k] for k in ['meshes','instances','placements','materials'])
    assert geom['after']['faces']-geom['before']['faces']==4
    story=checks['opal']['explore']
    assert (story['poses'],story['matched'],len(story['changed']))==(64,56,8)
    assert {p[1] for p in story['changed']}=={'pair','gold'}
    assert checks['opal']['arrivals']['samples']==31640
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert not any(v['raw']['pixels'] for v in read('plates')['views'].values())
    changed=['assets/worlds/opal-viaduct/waypost.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('timing')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        assert test['activeFrames']==test['fullFrames']>=200
        assert test['activeCallbacks']==test['activeFrames']
        assert test['deliveryFaces']==299 and test['markedFrames']==0
        assert test['matchFaces']==108*test['activeFrames']
        for part in ('native','paths','masks','bare','intercept'):
            blob=gzip.decompress((ROOT/'routes'/f'{stage}-{part}.json.gz').read_bytes())
            record=json.loads(blob)
            if part=='native':
                assert record['server']==test['server'] and len(record['rows'])==114
                assert record['mapRevision']==test['revision']
                continue
            assert record['revision']==test['revision']
            if part=='paths':
                assert record['samples']==31640 and len(record['crossings'])==128
            elif stage=='before':
                assert len(record['floors'])==(48 if part=='intercept' else 640)
            else:
                baseline=gzip.decompress((ROOT/'routes'/f'before-{part}.json.gz').read_bytes())
                assert sha256(baseline).hexdigest()==record['base']
                restored=dict(json.loads(baseline),revision=test['revision'])
                for mode,rows in record['rows'].items():
                    assert not rows or mode=='smooth'
                    for key,update in rows.items():
                        prior=restored['masks'][mode][key]
                        assert prior['bodyHash']==update['bodyHash']
                        restored['masks'][mode][key]=update
                raw=json.dumps(restored,sort_keys=True,separators=(',',':')).encode()
                assert sha256(raw).hexdigest()==record['full']
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    for key,n in [('hits',416),('blocked',472),('interceptions',24)]:
        assert routes['shots'][key]==sum(r[key] for r in routes['shots']['rows'].values())==n
    groups=[m for k in ('masks','bare','intercept') for m in routes[k]['readings'].values()]
    assert sum(v['total'] for m in groups for v in m.values() if isinstance(v,dict) and 'total' in v)==2656
    gains=[pair for m in groups for pair in m['onePixelGains'].values()]
    assert len(gains)==8 and all(b-a==1 for a,b in gains)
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
    assert salt['mapRevision']==release['worlds']['salt-archive']
    assert salt['server']==checks['assemblies']['before']
    assert salt['focus']['scenarios']['native']['closestStep']==432
    for tag in ('a1First','allyFirst'):
        ctrl,extra=salt[tag]['controls'],salt[tag]['extra']
        assert ctrl['count']==2735 and extra['count']==1505
        assert ctrl['cell']['cleared']==ctrl['cell']['applied']==7
        assert extra['cell']['applied']>extra['cell']['cleared']
    evidence=read('posts/comparison')
    assert digest(ROOT/'posts/frames.json.gz')==evidence['sha256']
    assert len(evidence['recovered'])==4
    shots=[r for m in evidence['turns'].values() for r in m.values()]
    assert [sum(s[k] for s in shots) for k in ['samples','before','after','lost','holeChanges']]==[612,374,462,0,0]
    flight=read('tour/flight')
    assert flight['matchedFiles']==90
    assert all(flight['before'][key]==flight['after'][key] for key in ('frames','stages'))
    for stage,run in evidence['builds'].items():
        assert flight[stage]['revision']==atlas[KEY][stage]==run['revision']
        assert len(run['photos'])==33
        for name,h in run['photos'].items():
            assert digest(ROOT/'posts'/name)==h
    edge=read('edge/comparison')
    assert edge['revision']==atlas[KEY]['after'] and digest(ROOT/'edge/turns.json.gz')==edge['sha256']
    for name,photo in edge['photos'].items():
        assert digest(ROOT/'edge'/name)==photo['sha256']
    for mode,expected in [('narrow',26),('smooth',0)]:
        counts=[n for view in edge['modes'][mode].values() for n in view['onBody']]
        assert len(counts)==136 and min(counts)>0 and counts.count(1)==expected
    coil=read('coil/timing')
    assert coil['revision'] in release['worlds'].values() and coil['publication']==release['serverSha256']
    assert digest(ROOT/'coil/samples.json.gz')==coil['samplesSha256']
    assert (coil['passed'],coil['blocked'],len(coil['orders']))==(13692,24,6)
    check_views()
    print('24 worlds, 144 atlas pictures, 48 comparisons, 2,656 masks and 612 small turns passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and marker art match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
