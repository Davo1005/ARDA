"""Check Foldsignal from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/foldsignal'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify():
    release=read('release')
    atlas=read('atlas')
    sectors=atlas['sectors']
    assert len(sectors)==24
    assert release['worlds']=={k:v['after'] for k,v in sectors.items()}
    assert {k for k,v in sectors.items() if v['before']!=v['after']}==set(release['changedWorlds'])=={'tokyo'}
    assets={k:digest(WEB/k) for k in ('client.js','assets/lobby-look/world-stage.js',
                                      'assets/worlds/tokyo/postmark.js','assets/worlds/tokyo/foldsignal.js')}
    assert set(release['serverFiles'])=={'GameRoom.cs','GameRoom.Bots.cs','BotRoute.cs','BotNavigationMesh.cs','ArenaVersion.cs'}
    assert read('portable')['serverFiles']==release['serverFiles']
    assert read('portable')['changed']==release['changedFiles']==assets
    for path,h in release['serverFiles'].items():
        assert digest(WEB.parent/path)==h
    images=[i for s in sectors.values() for p in s['poses'] for i in p['photos'].values()]
    assert len(images)==144
    for image in images:
        assert digest(WEB/'assets/sector-atlas'/image['file'])==image['sha256']
    checks=read('checks/regression')
    assert checks['assemblies']['after']==release['serverSha256']
    assert checks['worlds']==24 and checks['geometry']['totals']['faces']==664807
    assert checks['starts']==384 and checks['cover']==150 and checks['motion']['wallContacts']==0
    assert all(checks['served']['after'][p]==h for p,h in assets.items())
    assert checks['guidedWalks']==22 and checks['guidedFrames']==9002
    assert checks['directedPaths']==286 and checks['pairedFrames']==196788
    assert checks['wire']['rooms']==48 and checks['wire']['projected']==53260
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    combinations=[(False,False),(True,False),(False,True),(True,True)]
    assert [(r['bed'],r['steps']) for r in checks['breakwater']['entrySound']['after']]==combinations

    assert checks['crossings']['approaches']==48 and checks['crossings']['traversals']==144

    market=read('market/frames')
    for mode in ('webgl','canvas'):
        assert set(market[mode])==set(sectors)
        for world,views in market[mode].items():
            if world!='tokyo':
                sky=views['sky']
                assert sky['pixels']==0 and sky['raw'][0]==sky['raw'][1]
                continue
            assert len(views)==10
            for name,view in views.items():
                assert view['pixels']>0 and view['raw'][0]!=view['raw'][1]
                if name in ('district','return'):
                    assert view['unchanged']==dict(address=True,windows=True)
                for shot in view['photos'].values():
                    assert digest(ROOT/'market'/shot['file'])==shot['sha256']

    guide=read('guide')
    for path,h in guide['files'].items():
        assert digest(ROOT/path)==h,path
    assert [r['width'] for r in guide['results']]==[1280,900,760,390,320]
    assert all(r['photos']==14 and len(set(r['locations']))==7 for r in guide['results'])
    panels=read('render/views')['views']
    assert len(panels)==13
    assert all(r['before']['pixels']==r['after']['pixels'] for r in panels.values())

    story=read('story/report')
    paths=read('story/paths')
    assert len(paths)==60 and sum(p['kind']=='expiry' for p in paths)==39
    for field,file in [('observations','observations.json.gz'),('paths','paths.json')]:
        assert digest(ROOT/'story'/file)==story[field],file
    for name,row in story['photos'].items():
        assert digest(ROOT/'story'/(name+'.jpg'))==row['sha256']
    scores=story['scores']['after']
    assert scores['perRenderer']==dict(presses=684,markedChoices=328,logs=308,landings=4)
    for width,screen in scores['screens'].items():
        assert screen['count']==screen['centres']==99
        assert not any(screen[x] for x in ('missed','overlaps','overflow'))
        if width in ('559','560'):
            assert not screen['small']
    installed=read('installed')
    assert set(installed)=={'5081','5080'}
    assert {r['mode'] for r in installed.values()}=={'canvas','webgl'}
    for r in installed.values():
        assert r['revision']==release['worlds']['tokyo']
        assert len(r['card'])==2 and all(n>0 for n in r['card'].values())
    print('Verified 24 maps, 144 plates, the two gate faces, 13 previews and 60 story paths.')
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
