"""Verify Loomshade from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/loomshade'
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
        assert row['comparisons']==74 and row['pictures']==148 and row['samples']==336
    assert viewer['pixelReadback']['samples']==336
    for name,checksum in viewer['files'].items():
        assert digest(ROOT/name)==checksum,name


def verify():
    release, checks, routes = read('release'), read('checks/regression'), read('routes/comparison')
    atlas = read('atlas')['sectors']
    assert len(atlas)==24 and [k for k,v in atlas.items() if v['before']!=v['after']]==[KEY]
    assert release['worlds']=={k:v['after'] for k,v in atlas.items()}
    assert release['changedWorlds']==[KEY] and release['artWorlds']==[KEY]
    geom=checks['geometry']
    assert set(geom['unchanged'])==set(atlas)
    assert geom['totals']==dict(meshes=814,instances=966,faces=662425)
    story=checks['opal']['explore']
    assert (story['poses'],story['matched'],len(story['changed']))==(64,60,4)
    assert {p[1] for p in story['changed']}=={'safe'}
    assert checks['opal']['arrivals']['samples']==31640
    animation=checks['opal']['flight']
    assert animation['glintFirstTicks']==[9,14,19] and animation['glintsSettledTick']==25
    assert animation['lensSettledTick']==17 and animation['maxAdditionalFaces']==6
    assert animation['activeExclusions']==animation['samples']==484
    for k,v in animation['stages'].items():
        assert v['changed']==(120 if k=='safe' else 0)
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert not any(v['raw']['pixels'] for v in read('plates')['views'].values())
    changed=['assets/worlds/opal-viaduct/kitewire.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('timing')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        assert test['activeFrames']==test['fullFrames']>=200
        assert test['activeCallbacks']==test['activeFrames']
        assert test['deliveryFaces']==(299 if stage=='before' else 305) and test['markedFrames']==0
        assert test['matchFaces']==108*test['activeFrames']
        for part in ('native','edge','lines','paths','masks','bare','intercept','duel','c3','c3bare'):
            blob=gzip.decompress((ROOT/'routes'/f'{stage}-{part}.json.gz').read_bytes())
            record=json.loads(blob)
            if part in ('native','lines','edge'):
                assert record['server']==test['server']
                if part!='lines':
                    assert len(record['rows'])==(114 if part=='native' else 42)
                assert record['mapRevision']==test['revision']
                continue
            assert record['revision']==test['revision']
            if part=='paths':
                assert record['samples']==31640 and len(record['crossings'])==128
            elif stage=='before':
                expected=routes['masks']['edge' if part=='duel' else part]
                assert len(record['floors'])*2==expected['count']
            else:
                baseline=gzip.decompress((ROOT/'routes'/f'before-{part}.json.gz').read_bytes())
                assert sha256(baseline).hexdigest()==record['base']
                restored=dict(json.loads(baseline),revision=test['revision'])
                assert not any(record['rows'].values())
                raw=json.dumps(restored,sort_keys=True,separators=(',',':')).encode()
                assert sha256(raw).hexdigest()==record['full']
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    for key,n in [('hits',416),('blocked',472),('interceptions',24)]:
        assert routes['shots'][key]==sum(r[key] for r in routes['shots']['rows'].values())==n
    assert sum(g['count'] for g in routes['masks'].values())==5344
    crossing=routes['edge']
    assert [crossing[k] for k in ['hits','blocked','interceptions','overlap']]==[24,304,8,96]
    assert [(v['tick'],v['actual']) for v in crossing['trace']['standing'] if v['actual']]==[(105,'c8'),(112,'c3')]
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
    for tag in ('a1First','allyFirst'):
        row=salt[tag]
        assert row['controls']['count']==2735 and row['fine']['count']==1505
        assert row['stress']['summary']['count']==252 and len(row['stress']['remaining'])==6
    flight=read('tour/flight')
    assert flight['matchedFiles']==88 and flight['before']['frames']==flight['after']['frames']
    for mode in ['WebGL','Canvas']:
        a,b=[flight[t]['stages'][mode] for t in ['before','after']]
        assert [k for k in a if a[k]!=b[k]]==['safe']
    signal=read('signal/comparison')
    for k,frames in signal['result'].items():
        assert [r['tick'] for r in frames]==[0,9,14,19,25,44,120]
        assert not frames[0]['pixels'] and all(r['strong']>0 for r in frames[1:])
    for stage,run in signal['builds'].items():
        assert flight[stage]['revision']==atlas[KEY][stage]==run['revision']
        assert len(run['photos'])==56
        for name,h in run['photos'].items():
            assert digest(ROOT/'signal'/name)==h
        for k,h in run['reduced'].items():
            assert run['photos'][stage+'-'+k+'-120.png']==h
    edge=read('edge/comparison')
    raw=ROOT/'edge/records.json.gz'
    assert digest(raw)==edge['sha256']
    data=json.loads(gzip.decompress(raw.read_bytes()))
    assert data['before']['records']==data['after']['records']
    for stage,edition in data.items():
        assert edition['revision']==atlas[KEY]['before' if stage=='before' else 'after']
        for k,row in edition['records'].items():
            assert digest(ROOT/'edge'/row['file'])==row['sha256']
            assert len(row['rows'])==21
            if k.startswith('narrow') and k.endswith('-7'):
                assert row['rows'][10]['series'][0]==[[180,102,1]]
    brake=read('brake/comparison')
    assert brake['server']==salt['server'] and brake['mapRevision']==salt['mapRevision']
    for tag in ('a1First','allyFirst'):
        assert brake[tag]['extended']['count']==84
        for rule in ('ahead','urgent'):
            row=brake[tag]['stress'][rule]
            assert row['applied']==row['cleared']>0
    mural=read('mural/timing')
    assert mural['publication']==release['serverSha256'] and mural['measuredFrames']==6144
    assert digest(ROOT/'mural/samples.json.gz')==mural['samplesSha256']
    wax=read('wax/comparison')
    assert len(wax['files'])==16 and wax['readings']['gate-0']['gold']['pixels']==2
    for name,h in wax['files'].items():
        assert digest(ROOT/'wax'/name)==h
    check_views()
    print('24 worlds, 144 atlas images, 74 comparisons, 5,344 masks and 336 edge comparisons passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and signal script match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
