"""Check Kilnrest from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/kilnrest'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='seoul'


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
    assets={k:digest(WEB/k) for k in ('client.js','yard.css')}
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
    assert checks['entry']['beforeDialog']=={'before':0,'after':24}
    assert all(checks['served']['after'][p]==h for p,h in assets.items())
    layouts=checks['entry']['layouts']
    assert all(not item['trayOverflow'] and item['hint'] for item in layouts['after'].values())
    audio=read('audio')
    for stage in ('before','after'):
        assert len(audio[stage])==8
        for row in audio[stage]:
            activated=stage=='before' or row['bed'] or row['steps']
            assert row['context']==activated and row['playing']==row['bed']
            assert row['indexes']==(2 if activated else 0)
    for name in ('timing','timing-concurrent'):
        r=read(name)
        assert len(r['summary'])==8
        for mode,count in (('canvas',12),('webgl',8)):
            pairs=r['groups'][mode]['rows']
            assert len(pairs)==count+4
            for pair in pairs:
                for stage,both in pair['pair'].items():
                    assert len(both)==2
                    for visit in both:
                        assert visit['info']['revision']==release['worlds'][WORLD]
                        t=visit['t']
                        assert t['requests']==1 and (stage=='after')==(t['request']<t['dialog'])
                        assert t['received']<=t['prepare']+.2 and t['prepare']<=t['ready']<=t['render']<=t['drawn']<=t['end']
    trays=read('trays')
    assert trays['geometry']['revision']==release['worlds'][WORLD]
    assert len(trays['geometry']['photos'])==152 and trays['software']['expiredReferencesPerVisit']==[75,75]
    assert trays['webgl']['oldHandlesInvalid'] and trays['canvas']['recovery']
    story=read('story/tour')
    assert len(story['photos'])==63 and sum(r['visits'] for r in story['matches'])==108
    assert sum(r['identical'] for r in story['matches'])==28
    assert digest(ROOT/'story/layouts.json.gz')==story['layouts']
    views=story['checks']+[story['rotation']]
    assert sum(r['views'] for r in views)==1160 and sum(r['fixed'] for r in views)==716
    assert all(r['minRim']>0 and not r['stillScroll'] and not r['offscreen'] for r in views)
    panels=read('panels/panels')
    assert len(panels['rows'])==50 and len(panels['photos'])==10
    album=read('viewer')
    expected={'panels/'+k:v for k,v in panels['photos'].items()}
    for side,rows in layouts.items():
        for v in rows.values():
            if 'photo' in v:
                expected['checks/'+v['photo']]=v['sha256']
        for k,v in story['photos'].items():
            expected[f'story/{side}-{k}']=v[side]
    assert len(expected)==140 and expected.items()<=album['files'].items()
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value,name
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==70 and r['pictures']==140 for r in album['results'])
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==27 and r['postcards']==8
    print('Checked server sources, 24 worlds, 144 atlas files, 70 photo pairs and both player replays.')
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
        for k in ('client.js','yard.css','world-renderer.js','arena.js'):
            assert sha256(fetch(k)).hexdigest()==digest(WEB/k),k
        print('Health, map revisions and client samples match at',args.url)
        print('The server executable is not identified by these HTTP checks.')
