"""Check Chartfold from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/chartfold'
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
    assets={k:digest(WEB/k) for k in ('yard.css','client.js','exhibit-switch.js')}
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
    assert checks['guidedWalks']==22 and checks['guidedFrames']==9002
    assert checks['directedPaths']==286 and checks['pairedFrames']==196788
    assert checks['wire']['rooms']==48 and checks['wire']['projected']==53260
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    combinations=[(False,False),(True,False),(False,True),(True,True)]
    assert [(r['bed'],r['steps']) for r in checks['breakwater']['entrySound']['after']]==combinations

    pins=read('pin/measurements')
    assert len(pins['viewports'])==14
    assert pins['totals']['before']['pinClipped']==200
    assert pins['totals']['after']['allChecks']==336 and pins['extra']['after']['allChecks']==64
    closed=pins['totals']['closed']
    assert closed['total']==336 and sum(closed.values())==336
    assert len(pins['trips'])==8 and all(t['filterCount']==6 for t in pins['trips'])
    assert {r['revision'] for r in pins['pairs']}==set(release['worlds'].values())
    for r in pins['pairs']:
        assert r['before']['pinEdge']<0 and r['after']['visible']==9
        assert min(r['after'][k] for k in ['pinEdge','pictureEdge','statusEdge'])>=0

    clues=read('clue/report')
    slugs=[m['slug'] for m in read('pin/manifest')]
    assert len(slugs)==len(set(slugs))==24
    for mode in ('webgl','canvas'):
        assert set(clues['stories'][mode])==set(slugs)
        for pair in clues['stories'][mode].values():
            assert not pair['before']['restored']['visible']
            start=pair['after']['original']
            back=pair['after']['restored']
            assert back['visible'] and not back['clipped'] and not back['missed']
            assert all(start[k]==back[k] for k in ['clue','choices','frame','revision','world','buttons'])
            a,b=start['pose'],back['pose']
            assert dict(a,yaw=b['yaw'])==b and abs(a['yaw']-b['yaw'])<1e-10
        cases=checks['atlas'][mode]
        for key in ('open','dismiss','offline','late'):
            assert cases[key]['back']['clue']==cases[key]['start']['clue']
        assert not cases['dismiss']['back']['clue'] and not cases['revised']['back']['clue']
        assert not cases['revised']['back']['pose']['zoom']
        details=clues['details'][mode]['after']
        assert details['garden']['liftedBack']['tray']=='Lower cloth'
        assert 'Bed 9' in details['garden']['liftedBack']['choices']
        assert all(details['platform'][k]['platform']=='Brass key' for k in ['platformBack','reverseBack'])

    viewer=read('viewer')
    pictures={'pin/'+k:h for k,h in pins['photos'].items()}
    for group,folder in [('photos','clue/'),('detailPhotos','clue/detail/')]:
        for key,pair in clues[group].items():
            for side,h in pair.items():
                pictures[folder+side+'-'+key+'.jpg']=h
    assert len(pictures)==122 and len(viewer['files'])==126
    assert all(viewer['files'][k]==v for k,v in pictures.items())
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['pairs']==61 and r['pictures']==122 for r in viewer['results'])
    survey=read('crossing/survey')
    for kind in ('touch','keys'):
        samples=survey[kind]
        assert {r['revision'] for r in samples.values()}==set(release['worlds'].values())
        assert digest(ROOT/'crossing'/(kind+'.jpg'))==samples['Breakwater']['photo']
    installed=read('installed')
    assert set(installed)=={'5080','5081'}
    for row in installed.values():
        assert row['revision']==release['worlds'][WORLD]
        assert row['clue']==checks['atlas']['webgl']['open']['start']['clue']
        assert row['choices']==['Transfer hose','Signal tug'] and row['pose']['zoom']
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['timers']==5 and r['steps']==7
    print('Checked 24 sectors, 144 atlas images, 400 journal views, 48 clue returns, 61 photo pairs and both player replays.')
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
