"""Check Wakebend from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/wakebend'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='harbor'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify():
    release=read('release')
    atlas=read('atlas')
    sectors=atlas['sectors']
    assert len(sectors)==24 and atlas['source']==release['previousCommit']
    assert release['worlds']=={k:v['after'] for k,v in sectors.items()}
    assert {k for k,v in sectors.items() if v['before']!=v['after']}==set(release['changedWorlds'])==set()
    assets={}
    assert set(release['serverFiles'])=={'GameRoom.cs','GameRoom.Bots.cs','BotRoute.cs','BotNavigationMesh.cs'}
    assert read('portable')['serverFiles']==release['serverFiles']
    assert read('portable')['changed']==release['changedFiles']==assets
    for path,h in release['serverFiles'].items():
        assert digest(WEB.parent/path)==h
    images=[i for s in sectors.values() for p in s['poses'] for i in p['photos'].values()]
    assert len(images)==144
    for image in images:
        assert digest(WEB/'assets/sector-atlas'/image['file'])==image['sha256']
    views=read('plates')['views']
    assert len(views)==3 and all(v['raw']['pixels']==0 for v in views.values())
    checks=read('checks/regression')
    assert checks['assemblies']['after']==release['serverSha256']
    assert checks['worlds']==24 and checks['geometry']['totals']['faces']==664546
    assert checks['starts']==384 and checks['cover']==150 and checks['motion']['wallContacts']==0
    clocks=checks['breakwater']['clocks']
    assert set(clocks)=={'gun-game','classic'}
    for clock in clocks.values():
        a,b=(clock['publicPlayers'][edition] for edition in ('before','after'))
        assert b['maxWalkingStepDegrees']<=19.8<a['maxWalkingStepDegrees']
        assert b['changed']>0 and a['changed']==0
        for key in ('humans','aiming','acquired','stale','firstAfterSpawn','steps'):
            assert a[key]==b[key]>0
    turns=read('turns/turns')
    assert turns['assemblies']==checks['assemblies']
    assert len(turns['tracks'])==32 and digest(ROOT/'turns/records.json.gz')==turns['sha256']
    start,finish=turns['tracks']['a6a']['leg']
    assert start['over45']==5 and finish['over45']==0 and finish['peak']<=6
    control=read('control/release')
    builds=[checks['assemblies'][k] for k in ('before','after')]
    assert control['serverHashes']==builds
    shots=control['damage']
    assert shots['exactComparisons']==499840 and shots['exactRecipientChanges']==0
    assert shots['shotsPerReplay']==249920 and not shots['transfers']
    assert all(not r['changes'] and r['before']==r['after'] for r in shots['timed'].values())
    assert sum(read('control/trial')['damage']['transfers'].values())==2305
    cover=read('cover/cover')
    assert [p['serverSha256'] for p in cover['editions']]==builds
    assert digest(ROOT/'cover/records.json.gz')==cover['records']
    assert digest(ROOT/'cover/angles.json')==cover['angles']
    assert sum(r['samples'] for r in cover['matches'])==636 and len(cover['photos'])==52
    assert all(v['before']==v['after'] for v in cover['photos'].values())
    story=read('story/tour')
    assert len(story['photos'])==28 and len(story['loops'])==2
    assert all(row['visits']==19 and row['maxYawDelta']==0 for row in story['loops'])
    assert digest(ROOT/'story/steps.json.gz')==story['sha256']
    album=read('viewer')
    expected={'story/'+k:v for k,v in story['photos'].items()}
    for side,views in turns['views'].items():
        for k,v in views.items():
            expected[f'turns/{side}-{k}.webp']=v['sha256']
        for k,v in cover['photos'].items():
            expected[f'cover/{side}-{k}']=v[side]
    assert len(expected)==168 and expected.items()<=album['files'].items()
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value,name
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==84 and r['pictures']==168 for r in album['results'])
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['replayed'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['steps']==7 and r['maxYawDelta']==0
    print('Checked server sources, 24 worlds, 144 atlas files, 84 photo pairs and both player replays.')
    return release


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Assertions must be enabled')
    release=verify()
    if args.url:
        def fetch(path):
            return urlopen(args.url.rstrip('/')+'/'+path,timeout=12).read()
        assert json.loads(fetch('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
        for k in ('client.js','world-renderer.js','arena.js'):
            assert sha256(fetch(k)).hexdigest()==digest(WEB/k),k
        print('Health, map revisions and client samples match at',args.url)
        print('The server executable is not identified by these HTTP checks.')
