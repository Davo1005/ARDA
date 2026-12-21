"""Check Bridgeview from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/bridgeview'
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
    assets={'yard.css':digest(WEB/'yard.css')}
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

    crossings=checks['crossings']
    assert crossings['approaches']==48 and crossings['traversals']==144
    assert sum(r['steps'] for r in crossings['speeds'].values())==20530
    assert set(crossings['survey'])==set(sectors)
    for sector in crossings['survey'].values():
        assert len(sector['after'])==len(sector['before'])==4
        assert all(b[1]>a[1] for a,b in zip(sector['before'],sector['after']))
    touch=read('touch/measurements')
    keys=read('keys/report')
    assert digest(ROOT/'keys/observations.json.gz')==keys['observations']
    assert len(touch['pairs'])==len(keys['photos'])==24
    for renderer,n in [('webgl',768),('canvas',160)]:
        result=touch['scores'][renderer]['after']
        assert result['total']==result['pass']==n and result['minimumTarget']>=44
    assert sum(row['total'] for row in touch['edges'])==240
    assert all(r['pass']==r['total'] for r in touch['edges'])
    assert len(touch['actions'])==6 and all(not r['newMisses'] for r in touch['actions'])
    assert keys['scores']['before']['crossing']['hint']==0
    for key,count in [('crossing',1152),('returned',96),('adjacent',432),('platformReturn',40)]:
        result=keys['scores']['after'][key]
        assert result['hint']==result['observations']==count
        assert result['missed']==result['scroll']==0
    for filename,h in touch['photos'].items():
        assert digest(ROOT/'touch'/filename)==h

    viewer=read('viewer')
    walk=read('walk/walk')
    scenes=json.loads((ROOT/'scenes.js').read_text(encoding='utf8').removeprefix('const scenes=').strip()[:-1])
    assert len(scenes)==len(walk)==24
    images=set()
    for (ident,data),row,comparison in zip(walk.items(),scenes,touch['pairs'],strict=True):
        assert data['name']==row['title']==comparison['name']==sectors[ident]['name']
        assert data['revision']==comparison['revision']==release['worlds'][ident]
        assert row['changes'][0]==[comparison[side+'Frame'][1] for side in ('before','after')]
        assert row['changes'][0][1]>row['changes'][0][0]
        slug=row['slug']
        reverse=keys['reverse'][slug]
        assert row['changes'][1]==[reverse[s]['overflow'][1] for s in ('before','after')]
        assert row['changes'][1][0]>0 and row['changes'][1][1]==0
        for side in ('before','after'):
            file=side+'-'+slug+'.jpg'
            assert viewer['files']['touch/'+file]==touch['photos'][file]
            assert viewer['files']['keys/'+file]==keys['photos'][slug][side]
        assert len(data['crossings'])==len(row['route'])==len(row['surface'])==2
        for run,imageset,profile in zip(data['crossings'],row['route'],row['surface'],strict=True):
            frames=run['frames']
            assert len(frames)==len(imageset)==7 and frames[0]['tick']==0
            assert frames[0]['y']==frames[-1]['y']==0
            assert abs(frames[3]['y']-row['height'])<1e-6
            assert all(a['tick']<b['tick'] for a,b in zip(frames,frames[1:]))
            for f,pic in zip(frames,imageset,strict=True):
                assert pic['file']==f['file'] and viewer['files']['walk/'+pic['file']]==f['sha256']
                assert abs(pic['distance']-f['distance'])<.001
                offset=pic['distance']
                level=next(y+(end-y)*(offset-x)/(bound-x) for (x,y),(bound,end) in zip(profile,profile[1:])
                           if x<=offset<=bound and x!=bound)
                assert abs(level-f['y'])<.001 and abs(level-pic['y'])<.001
                images.add(f['sha256'])
    assert len(images)==336 and len(viewer['files'])==436
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['pairs']==48 and r['steps']==336 and r['pictures']==432 for r in viewer['results'])
    current=read('neighbours/survey')
    trial=read('neighbours/trial/survey')
    assert set(current)==set(trial)=={s['name'] for s in sectors.values()}
    for prefix,run in [('neighbours',current),('neighbours/trial',trial)]:
        for name in run:
            for stop,orientations in run[name].items():
                portrait,landscape=orientations
                assert portrait['frame']==current[name][stop][0]['frame']
                if stop=='crossing' or run is trial:
                    assert landscape['hint'] and not any(landscape['overflow']) and not landscape['missed']
                if name=='Breakwater' and stop!='crossing':
                    for width,row in zip((320,568),orientations):
                        assert digest(ROOT/prefix/f'{stop}-{width}.jpg')==row['photo']
    installed=read('installed')
    assert set(installed)=={'5080','5081'}
    for result in installed.values():
        assert result['hint']==result['observations']==24 and not result['scroll']
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['timers']==5 and r['steps']==7
    print('Checked 24 sectors, 144 atlas images, 336 crossing pictures, 48 photo pairs and both player replays.')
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
