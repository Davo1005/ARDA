"""Verify Nightpost from a clean checkout with the Python standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/nightpost'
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
    views=read('views/comparison')
    assert len(views['changes'])==160 and sum(bool(v['pixels'])for v in views['changes'].values())==120
    point=read('point/comparison')
    for stage in ('before','after'):
        atlas=read('atlas')['sectors'][KEY]
        data=views[stage]
        assert data['revision']==point['builds'][stage]['revision']==atlas[stage]
        assert len(data['photos'])==160
        for name,checksum in data['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+name+'.webp'))==checksum
        assert point['bothArms'][stage]==316 and point['fixed'][stage]==214
        for photo in point['photos'].values():
            assert digest(ROOT/'point'/photo[stage])==photo[stage+'Sha256']
    assert digest(ROOT/'point/marks.json.gz')==point['sha256']
    assert point['nearby']['before']==88 and point['nearby']['after']==91
    assert not point['nearby']['losses']
    assert point['builds']['after']['shelter']==digest(WEB/'assets/worlds/tokyo/shelter.js')
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==191 and row['pictures']==382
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
    assert geom['totals']==dict(meshes=814,instances=966,faces=662583)
    assert [v[:2]for v in geom['changedMesh']]==[['goldfold-shelter',260],['goldfold-shelter',396]]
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
    diffs=[b-a for row in controls for a,b in row['counts'].values()]
    assert (len(diffs),min(diffs),max(diffs))==(478,-9,13)
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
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
        assert row['grid']['count']==432
        for name,count in [('stress',8),('grid',43)]:
            assert row[name]['soon']['misses']==count
            assert row[name]['along']['active']==row[name]['count']
            assert not any(row[name]['along'][k] for k in ('misses','walls','plans','leaderChanges'))
        assert row['early']['soon']['noBrakeClose']>0
    check_views()
    print('24 worlds, 144 atlas images, 191 paired views, 4,448 actor silhouettes and 86 stops passed.')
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
