"""Check Waypane from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/waypane'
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
    assets={k:digest(WEB/k) for k in ('client.js','yard.css','sector-brief.js','rival-motion.js','index.html')}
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
    assert checks['entry']['beforeDialog']=={'before':24,'after':24}
    assert all(checks['served']['after'][p]==h for p,h in assets.items())
    assert all(not v['entryOverflow'] and v['entryHint'] for v in checks['entry']['layouts']['after'].values())
    wire=checks['wire']
    assert wire['rooms']==48 and wire['projected']==53260 and wire['marked']==932
    assert len(wire['priorFields'])==35 and sum(r['aiming'] for r in wire['breakwater'])==wire['marked']
    panels=read('panels/measurements')
    assert len(panels['pairs'])==72 and sum(r['examples'] for r in panels['pairs'])==1248
    assert sum(r['clipped'][0] for r in panels['pairs'])==686
    assert not any(r['clipped'][1] for r in panels['pairs'])
    assert len(panels['boundary'])==120 and all(
        r['hit'] and r['hint'] is (None if r['view']=='expanded' else True) for r in panels['boundary']
    )
    assert len(panels['postcards'])==24 and len(panels['photos'])==48
    expected={'panels/'+k:h for k,h in panels['photos'].items()}
    cards=read('cards/cards')
    manifest=read('panels/manifest')
    assert len(cards)==len(manifest)==24
    assert len({s['paths'][0] for s in panels['signs'].values()})==24
    for (k,sector),row,pair in zip(sectors.items(),manifest,cards,strict=True):
        sign=panels['signs'][row['slug']]
        badge=pair['after']['badge']
        assert badge['title']==sign['title']==row['name']==sector['name']
        assert badge['paths']==sign['paths'] and badge['line']==sign['text']
        assert pair['before']['pose']==pair['after']['pose']
        for side,state in pair.items():
            assert state['revision']==sector[side] and len(state['cards'])==2
            if row['slug'] in ('switchyard','breakwater','glaze-circuit','rosevault'):
                for card in state['cards']:
                    expected['cards/'+side+'-'+card['file']]=card['sha256']
    delivery=read('delivery/delivery')
    for side,value in delivery['records'].items():
        assert digest(ROOT/f'delivery/{side}-delivery.json.gz')==value
        for name,v in delivery['photos'].items():
            expected[f'delivery/{side}-{name}']=v[side]
    for schedule in ('regular','late','burst'):
        data=delivery['after'][schedule]
        assert data['acquired']['samples']==50 and not data['painted']['delayed']
        for phase in ('tracking','acquired','pulse','spawn'):
            assert data[phase]['maxDegrees']==0
    assert delivery['after']['pier']==delivery['before']['pier']
    assert delivery['sweep']['renderedPairs']==84
    album=read('viewer')
    assert len(expected)==84 and expected.items()<=album['files'].items()
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value,name
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==42 and r['pictures']==84 for r in album['results'])
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==27 and r['postcards']==8
    print('Checked server sources, 24 worlds, 144 atlas files, 42 photo pairs and both player replays.')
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
        for k in release['changedFiles']:
            assert sha256(fetch(k)).hexdigest()==digest(WEB/k),k
        print('Health, map revisions and client samples match at',args.url)
        print('The server executable is not identified by these HTTP checks.')
