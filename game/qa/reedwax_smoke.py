"""Verify Reedwax from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/reedwax'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY = 'gyumri'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    tour=read('story/tour')
    assert len(tour['before'])==len(tour['after'])==6
    for a,b in zip(tour['before'],tour['after'],strict=True):
        assert a['visits']==b['visits'] and len(a['visits'])==30
        assert not a['errors'] and not b['errors'] and a['visits'][-1]['tag']=='restored'
        assert a['cards']==b['cards']
        for k in tour:
            for card in a['cards']:
                assert card['exactFrame'] and digest(ROOT/'story'/(k+'-'+card['file']))==card['sha256']
    assert sum(len(a['cards'])for a in tour['before'])==3
    detail=read('detail/detail')
    walk=read('views/visibility')
    assert len(walk['changes'])==len(walk['views'])==48
    assert len(detail['before']['shots'])==len(detail['after']['shots'])==32
    for key,b in detail['after']['shots'].items():
        a=detail['before']['shots'][key]
        assert b['arrow']['strong']>a['arrow']['strong']>0
        assert b['seam']['strong']>a['seam']['strong'] and b['eye']['strong']>0
        assert a['eye']['changed']==0
    assert walk['editions']['before']['first']==walk['editions']['after']['first']
    for key in walk['views']:
        a,b=[walk['editions'][k]['shots'][key] for k in ('before','after')]
        assert all(a[m]==b[m] for m in ('tick','x','y','z','yaw','zoom','crouch','key','copper','bowl'))
    for stage,s in detail.items():
        r=walk['editions'][stage]
        assert s['revision']==r['mapRevision']==read('atlas')['sectors'][KEY][stage]
        for path,shots,keys in [('detail',s['shots'],s['shots']),('views',r['shots'],walk['views'])]:
            for key in keys:
                assert digest(ROOT/path/stage/(key+'.webp'))==shots[key]['sha256']
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==80 and row['pictures']==160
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
    assert geom['totals']==dict(meshes=814,instances=966,faces=662447)
    assert [(a[:2],b[:2]) for a,b in geom['changedMeshes']]==[
        ([k,20],[k,31])for k in ('thread-yard','thread-ramp')]
    rooms=read('checks/rooms')
    assert rooms['reference']==digest(ROOT/'checks/regression.json')
    assert rooms['server']==checks['assemblies']
    assert len(rooms['schedules'])==46 and rooms['windows']==184
    assert {(r['server'],r['web'])for r in rooms['crosses']}=={
        (a,b)for a in ('before','after')for b in ('before','after')}
    assert len({r['replaySha256']for r in rooms['crosses']})==1
    impacts={tuple(k[0]):k[2:4]for k in rooms['schedules']}
    assert impacts[38,]==[16,1] and impacts[38,39]==[3,8]
    clay=checks['coalclay']
    assert clay['arrivals']['allIndependentXyzSamples']==25213
    assert clay['movingSight']['samples']==92160 and clay['movingSight']['unchangedVisible']==4012
    assert clay['pursuits']['arrived']==16 and not clay['pursuits']['pursuitContacts']
    assert clay['visits']['visits']==80 and clay['openings']['races']==128
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert not any(v['raw']['pixels'] for v in read('plates')['views'].values())
    changed=['assets/worlds/gyumri/thread-sign.js']
    assert rooms['sign']['after']==digest(WEB/changed[0])
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('timing')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        assert test['triangles']==(71450 if stage=='before' else 71518)
        gate=read('gate/'+stage+'/report')
        assert digest(ROOT/'gate'/stage/'blocks.json.gz')==gate['sha256']
        assert gate['frames']==2400 and gate['revision']==test['revision']
        assert gate['removed']['both']==(114 if stage=='before' else 182)
        for k,camera in gate['comparisons'].items():
            assert camera['yard']['pixelsChanged']==(k!='retrace')
            assert camera['ramp']['pixelsChanged']==(k=='retrace')
            assert camera['both']['pixelsChanged'] and not camera['sham']['pixelsChanged']
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    geom=routes['geometry']
    assert geom['gateLines']==936 and sum(t['segments']for t in geom['fan'].values())==21600
    assert sum(geom[g]['shots'] for g in ('sunplume','additional'))==220
    assert all(not geom[g]['missingIndices'] for g in ('sunplume','additional'))
    assert routes['movement']['ticks']==13232 and sum(t['pairs']for t in routes['masks'].values())==2944
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    assert {row['input'] for row in read('live') if row['restored'] and not row['browserErrors']}=={'keyboard','touch'}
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
        assert row['counts']['count']==360 and sum(row['repeated'].values())==4576
        assert row['counts']['ahead']['near']==144 and row['alternate']['counts']['ahead']['near']==72
    check_views()
    print('24 worlds, 144 atlas images, 80 paired views, 2,944 silhouettes and 180 stops passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and gate script match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
