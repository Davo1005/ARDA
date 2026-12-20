"""Verify Sealwake from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/sealwake'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY = 'tideglass-works'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    tour=read('tour/tour')
    assert digest(ROOT/'tour/steps.json.gz')==tour['sha256']
    assert len(tour['photos'])==40
    for name,checksum in tour['photos'].items():
        assert digest(ROOT/'tour'/name)==checksum,name
    assert all(row['visits']==28 and row['maxYawDelta']<1e-10 for row in tour['loops'])
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==26 and row['pictures']==52 and row['samples']==8040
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
    story=checks['tideglass']['explore']
    assert (story['poses'],story['matched'],story['delivery'])==(60,56,4)
    assert checks['tideglass']['arrivals']['samples']==27054
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert not any(v['raw']['pixels'] for v in read('plates')['views'].values())
    changed=['client.js','assets/worlds/tideglass-works/water-run.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('timing')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        assert test['activeFrames']==test['fullFrames']>=200
        assert test['activeCallbacks']==test['activeFrames']
        assert test['deliveryFaces']==(114 if stage=='after' else 112)
        assert test['matchFaces']==test['markedFrames']==0
        for part in ('native','paths','masks','bare'):
            blob=gzip.decompress((ROOT/'routes'/f'{stage}-{part}.json.gz').read_bytes())
            record=json.loads(blob)
            if part=='native':
                assert record['server']==test['server'] and len(record['rows'])==146
            if part=='paths':
                assert record['samples']==27054 and record['medianGapSeconds']==1.625
            if part in ('masks','bare'):
                assert record['revision']==test['revision']
                if stage=='before':
                    assert len(record['floors'])==840
                else:
                    baseline=gzip.decompress((ROOT/'routes'/f'before-{part}.json.gz').read_bytes())
                    assert sha256(baseline).hexdigest()==record['base'] and not any(record['rows'].values())
                    restored=dict(json.loads(baseline),revision=test['revision'])
                    raw=json.dumps(restored,sort_keys=True,separators=(',',':')).encode()
                    assert sha256(raw).hexdigest()==record['full']
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    assert sum(r['hits'] for r in routes['shots']['rows'].values())==448
    assert sum(r['blocked'] for r in routes['shots']['rows'].values())==720
    groups=[group for k in ('masks','bare') for mode in routes[k]['readings'].values() for group in mode.values() if 'total' in group]
    assert sum(g['total'] for g in groups)==3360
    assert all(g['open']['visible']==172 for k in ('masks','bare') for g in routes[k]['readings'].values())
    assert len(routes['angles'])==40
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
        controls, first, edge = [salt[tag][v] for v in ('control','first','edge')]
        assert [r['visits'] for r in (controls,first,edge)]==[725,1005,1005]
        assert edge['available']['closerNear']==34 and edge['combined']['closer']==0
        assert edge['combined']['earlier']==335 and edge['available']['earlier']==420
    assert salt['mapRevision']==release['worlds']['salt-archive']
    evidence=read('glass/comparison')
    assert len(evidence['before'])==3
    for prior,trial in zip(evidence['before'],evidence['after'],strict=True):
        assert prior['version']==atlas[KEY]['before'] and trial['version']==atlas[KEY]['after']
        assert prior['returned'] and trial['returned']
        for zoom,a,b in zip((2,1),prior['frames'],trial['frames'],strict=True):
            assert a['docked']==b['docked']
            for f in (a,b):
                assert f['zoom']==zoom and f['reduced']==(zoom==1)
                assert digest(ROOT/'glass'/f['file'])==f['sha256']
                assert f['postcard']==f['webgl']['shot']
            for mode in ('webgl','canvas'):
                x,y=a[mode],b[mode]
                assert x['base']==y['base'] and x['trip']==y['trip']
                assert (x['faces'],x['pixels'],y['faces'])==(0,0,2)
                assert y['pixels']>=y['strong']>0 and not any(y[k] for k in ('outside','fringe','drift'))
    check_views()
    print('24 worlds, 144 atlas images, 26 comparisons, 3,360 masks and both Salt Archive planning orders passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and ferry scripts match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
