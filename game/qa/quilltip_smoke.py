"""Verify Quilltip from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/quilltip'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY = 'tokyo'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    tour=read('story/tour')
    assert len(tour['photos'])==52 and len(tour['loops'])==2
    for row in tour['loops']:
        assert len(row['visits'])==43 and not row['errors']
        assert len({v['step']for v in row['visits']})==13
    for k,v in tour['photos'].items():
        assert digest(ROOT/'story'/k)==v
    cut,views=read('cut/comparison'),read('views/comparison')
    assert digest(ROOT/'cut/tiles.json.gz')==cut['sha256']
    assert len(cut['rig'])==214 and len(views['changes'])==96
    assert sum(bool(v['pixels'])for v in views['changes'].values())==59
    for stage in ('before','after'):
        for key,shots,n in [('cut',cut,214),('views',views,96)]:
            info=shots[stage]
            assert info['revision']==read('atlas')['sectors'][KEY][stage] and len(info['photos'])==n
            for name,checksum in info['photos'].items():
                assert digest(ROOT/key/(stage+'-'+name+'.webp'))==checksum
    assert all(v['strong']['v']for k,v in cut['before']['tests'].items()if k.startswith('gate-'))
    tests=cut['after']['tests']
    assert tests.keys()==cut['rig'].keys()
    assert all(all(v['strong']['arms'])for v in tests.values())
    assert {k for k,v in cut['before']['tests'].items() if not v['strong']['v']}=={
        'walk-1-475','back-0-83','back-1-83'}
    assert all(v['strong']['v'] for v in tests.values())
    tip=read('tip/comparison')
    assert digest(ROOT/'tip/offsets.json.gz')==tip['sha256']
    for trial,n in (('before',79),('after',88)):
        assert sum(v['v'] for v in tip[trial].values())==n
        assert sum(v['arms'] for v in tip[trial].values())==102
    assert not tip['before']['475/1']['centre']['v'] and tip['after']['475/1']['centre']['v']
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==336 and row['pictures']==672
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
    assert [v[:2]for v in geom['changedMesh']]==[['goldfold-shelter',260]]*2
    rooms=read('checks/rooms')
    assert rooms['reference']==digest(ROOT/'checks/regression.json')
    assert rooms['server']==checks['assemblies']
    assert len(rooms['schedules'])==47 and rooms['windows']==188
    assert {(r['server'],r['web'])for r in rooms['crosses']}=={
        (a,b)for a in ('before','after')for b in ('before','after')}
    assert len({r['replaySha256']for r in rooms['crosses']})==1
    assert {k[4] for k in rooms['schedules']}=={2,3}
    coil=checks['coil']
    assert coil['circuits']['positions']==23746 and coil['circuits']['doorReturns']==416
    assert coil['movingSight']['samples']==92160 and coil['movingSight']['unchangedVisible']==40476
    assert coil['pursuits']['arrived']==16 and not coil['pursuits']['pursuitContacts']
    assert coil['visits']['visits']==160 and not coil['visits']['wallContacts']
    assert sum(v['renderFrames'] for v in coil['lockers'].values())==1152
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert not any(v['raw']['pixels'] for v in read('plates')['views'].values())
    changed=['assets/worlds/tokyo/shelter.js']
    assert rooms['sign']['after']==digest(WEB/changed[0])
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p) for p in changed}
    for path,checksum in release['serverFiles'].items():
        assert digest(WEB.parent/path)==checksum
    for stage in ('before','after'):
        test=routes['builds'][stage]
        assert read('timing')['versions'][stage]==atlas[KEY][stage]==test['revision']
        assert checks['assemblies'][stage]==test['server']
        assert test['revision']==rooms['revisions'][stage]
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    assert routes['shots']==dict(accepted=232,targets=200,blocked=32)
    for name,checksum in routes['sha256'].items():
        assert digest(ROOT/'routes'/name)==checksum
    controls=[c for group in routes['masks'].values()for c in group['controls'].values()]
    assert len(controls)==8 and all(c['clear']['visible']==200 and c['fixed']['visible']==72 for c in controls)
    assert sum(c[k]['samples']for c in controls for k in ('clear','blocked','fixed','forward','reverse'))==4448
    deltas=[abs(a-b) for c in controls for a,b in c['counts'].values()]
    assert len(deltas)==22 and all(d==1 for d in deltas)
    assert all(not c['counts'] for m in routes['masks'].values()
               for name,c in m['controls'].items() if name!='smooth')
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert {v['port'] for v in read('live')}=={5080,5081}
    assert all(v['visits']==43 and v['sameAsPreview']for v in read('live'))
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
        assert row['pairs']['count']==360 and row['single']['count']==336
        assert row['edge']['count']==1505 and row['all']['count']==2735
        assert row['early']['count']==1005 and row['stress']['count']==222
        assert read('salt/start')[tag]['stress']['misses']==8
    check_views()
    print('24 worlds, 144 atlas images, 336 paired views, 4,448 actor silhouettes and 86 stops passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and shelter script match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
