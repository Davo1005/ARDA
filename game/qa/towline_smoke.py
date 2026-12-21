"""Check Towline from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/towline'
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
    assets={k:digest(WEB/k) for k in ('client.js','yard.css','rival-motion.js')}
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
    for side,rows in checks['mobile']['views'].items():
        assert len(rows)==4
        for row in rows.values():
            assert row['entry']==[288,196] and row['tug']==[288,69 if side=='before' else 173]
            if 'photo' in row:
                assert digest(ROOT/'checks'/row['photo'])==row['sha256']

    touch=read('touch/measurements')
    evidence=touch['counts']
    assert evidence['before']['screens']==evidence['after']['screens']==502
    for key in ('overflow','missedHint'):
        assert evidence['before'][key]==16 and evidence['after'][key]==0
    assert evidence['after']['postcards']==50
    assert len(touch['pairs'])==24 and len(touch['photos'])==64
    expected={'touch/'+name:h for name,h in touch['photos'].items()}
    scenes=json.loads((ROOT/'scenes.js').read_text(encoding='utf8').strip().removeprefix('const scenes = ').removesuffix(';'))
    assert list(map(len,scenes))==[24,8,8]
    widths=read('widths')
    for row,story,test,sector in zip(touch['pairs'],scenes[0],widths,sectors.values(),strict=True):
        assert row['name']==sector['name']==story['title']==test['sector']
        assert row['revision']==sector['after'] and row['zoom']==story['zoom']
        assert story['size']==[row['beforeFrame'][1],row['afterFrame'][1]]
        assert row['metres']>0
        for i,(a,b) in enumerate(zip(test['before'],test['after'],strict=True)):
            assert b['hint'] and not b['problems'] and b['overflow']==[0,0]
            if i==3:
                assert a==b
            else:
                assert b['frame'][1]>a['frame'][1]
        assert len(test['after'])==5 and test['after'][-1]['frame']==row['afterFrame']

    burst=read('burst/burst')
    for side,h in burst['records'].items():
        assert digest(ROOT/f'burst/{side}-burst.json.gz')==h
        for name,photos in burst['photos'].items():
            expected[f'burst/{side}-{name}']=photos[side]
    rooms=burst['rooms']
    assert rooms['lock']==50 and rooms['pulses']==65 and rooms['spawn']==11
    assert len(rooms['runs'])==9 and not any(run['otherChanges'] for run in rooms['runs'].values())
    for hz in (30,60,120):
        for kind in ('regular','late'):
            assert burst['approaches'][f'{kind}-{hz}']['all']['changed']==0
        replay=burst['approaches'][f'burst-{hz}']['all']
        assert replay['after']['peak']<replay['before']['peak']
        assert replay['after']['peak']==burst['sweeps']['after'][str(hz)]['peakDegrees']==1080/hz
    assert {str(Path(row['file']).with_name(side+'-'+Path(row['file']).name).as_posix())
            for group in scenes for row in group for side in ('before','after')}==set(expected)
    album=read('viewer')
    assert len(expected)==80 and expected.items()<=album['files'].items()
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value,name
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==40 and r['pictures']==80 for r in album['results'])
    keyboard=read('keyboard')
    assert keyboard['waypane']==keyboard['towline']
    assert len(keyboard['towline']['flag']['visits'])==19
    assert all(r['waypane']==r['towline'] for r in keyboard['earlierHeight'])
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['timers']==5 and r['steps']==7
    print('Checked server sources, 24 worlds, 144 atlas files, 40 photo pairs and both player replays.')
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
