"""Check Moorleaf from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/moorleaf'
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
    assets={k:digest(WEB/k) for k in ('yard.css','rival-motion.js','pinned-postcards.js','postcard-marks.js','field-journal.js')}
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
    assert all(checks['served']['after'][p]==h for p,h in assets.items())
    wire=checks['wire']
    assert wire['rooms']==48 and wire['projected']==53260 and wire['frames']==13315
    assert len(wire['priorFields'])==36 and wire['marked']==454 and wire['instant']==932
    assert all(s['walkYaw']==227 and s['snapYaw']==466 for s in wire['breakwater'])
    assert wire['unchangedFields']==37 and checks['server']['bodies']==3994
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    for renderer in ('webgl','canvas'):
        pin=checks['mobile']['pins']['after'][renderer]['geometry']
        assert pin['centre'] and pin['corners'] and pin['scrollAfter']==0
    pins=read('pin/measurements')
    assert pins['counts']['after']==dict(sources=114,pins=114,exports=186,direct=48,fullyVisible=48)
    expected={'pin/'+name:h for name,h in pins['photos'].items()}
    assert len(pins['pairs'])==24
    scenes=json.loads((ROOT/'scenes.js').read_text(encoding='utf8').strip().removeprefix('const scenes = ').removesuffix(';'))
    assert list(map(len,scenes))==[24,5,8]
    cards=read('collection/album')
    assert len({r['motif'] for r in cards})==24
    for index,(key,row,card,stamp) in enumerate(zip(sectors,pins['pairs'],cards,scenes[0],strict=True)):
        assert row['name']==sectors[key]['name']==card['name']==stamp['title']
        assert row['revision']==release['worlds'][key] and row['newScroll']==0
        assert row['art']==card['paths']==stamp['paths'] and row['motif']==stamp['motif']==card['motif']
        assert len(row['zooms'])==2 and all(x['newEdge']>=0 and x['recentEdge']>=0 for x in row['zooms'])
        assert card['number']==index+1 and card['reopenedAt']==24-index
        png=card['card']
        assert png['world']==key and png['file']==stamp['png'] and png['exactFrame']
        expected['collection/'+png['file']]=png['sha256']
    storage=read('storage')
    assert len(storage)==4
    for test in storage.values():
        assert test['error']=='QuotaExceededError' and test['remaining']==test['restored'][0]
    arrivals=read('arrivals')
    assert len(arrivals)==24 and {r['sector'] for r in arrivals}==set(sectors)
    departure=read('departure/departure')
    for side,h in departure['records'].items():
        assert digest(ROOT/f'departure/{side}-departure.json.gz')==h
        for name,photos in departure['photos'].items():
            expected[f'departure/{side}-{name}']=photos[side]
    assert digest(ROOT/'departure/offsets.json.gz')==departure['offsetsHash']
    assert len(departure['offsets'])==8 and not any(r['after']['unresolved'] for r in departure['offsets'])
    for hz in (30,60,120):
        for kind in ('regular','late','burst'):
            r=departure['clocks'][f'{kind}-{hz}']
            assert r['lock']==50 and r['pulses']==65 and r['spawn']==11
            assert r['peakBefore']>r['peakAfter']==2400/hz

    viewer=read('viewer')
    assert {str(Path(row['file']).with_name(side+'-'+Path(row['file']).name).as_posix())
            for group in scenes for row in group for side in ('before','after')}<=set(expected)
    for name,h in expected.items():
        assert digest(ROOT/name)==h,name
    assert len(viewer['files'])==102
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['pairs']==37 and r['pictures']==98 for r in viewer['results'])
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['timers']==5 and r['steps']==7
    print('Checked server sources, 24 worlds, 144 atlas files, 37 photo pairs, 24 postcards and both player replays.')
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
