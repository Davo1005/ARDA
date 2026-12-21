"""Check Gatefold from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/gatefold'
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
    assets={k:digest(WEB/k) for k in ('yard.css','assets/lobby-look/landmark-poses.js')}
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

    assert checks['crossings']['approaches']==48 and checks['crossings']['traversals']==144
    touch=read('touch/measurements')
    story=read('story/report')
    assert len(touch['pairs'])==len(story['photos'])==24
    assert digest(ROOT/'story/observations.json.gz')==story['observations']
    for mode,n in [('webgl',528),('canvas',110),('safe',288)]:
        result=touch[mode]['entry']['after']
        assert result['total']==result['pass']==n and result['minimumTarget']>=44
    summary=touch['postcards']['summary']['after']
    assert summary['pass']==summary['total']==130 and summary['minimumTextEdge']>=1
    assert len(touch['expanded'])==14 and all(min(r['button'])>=44 for r in touch['expanded'])
    for name,h in touch['photos'].items():
        assert digest(ROOT/'touch'/name)==h,name
    for key in ('desktop','touch','fallback'):
        result=story['scores']['after'][key+'-entry']
        assert result['hints']==result['signs']==result['count']==24
        assert not any(result[k] for k in ('overflow','missed','overlaps','targetCuts'))
        returns=story['scores']['after'][key+'-returns']
        assert returns['count']==83 and not returns['missed']
    assert story['scores']['after']['safe']['count']==112

    viewer=read('viewer')
    paths=read('paths/routes')
    scenes=json.loads((ROOT/'scenes.js').read_text(encoding='utf8').removeprefix('const scenes=').strip()[:-1])
    assert len(scenes)==len(paths)==24 and len({tuple(s['paths']) for s in scenes})==24
    moved=set()
    frames=0
    for (key,sector),row,pair in zip(paths.items(),scenes,touch['pairs'],strict=True):
        assert sector['name']==row['name']==pair['name']==sectors[key]['name']
        assert sector['revision']==pair['revision']==release['worlds'][key]
        assert row['paths']==pair['art'] and row['obstacles']==sector['obstacles']
        start=sector['start']
        assert start==row['start']=={k:pair['after'][k] for k in ('x','z','yaw')}
        if pair['after']!=pair['before']:
            moved.add(row['name'])
        slug=row['slug']
        for side in ('before','after'):
            name=side+'-'+slug+'.jpg'
            assert viewer['files']['story/'+name]==story['photos'][slug][side]
            assert viewer['files']['touch/'+name]==touch['photos'][name]
        assert len(sector['routes'])==len(row['routes'])==3
        for r,display in zip(sector['routes'],row['routes'],strict=True):
            assert display['photo'] in viewer['files']
            assert all(r[k]==display[k] for k in ('name','points','metres'))
            assert len(r['points'])>=2 and r['metres']>0 and r['pad']>.45
            assert [s['pace'] for s in r['runs']]==['walk','run','crouch']*2
            assert all(s['length']==r['metres'] for s in r['runs'])
            frames+=sum(s['frames'] for s in r['runs'])
    assert frames==112957 and moved=={'Frostwheel','Rime Ferry'}
    assert len(viewer['files'])==172
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['pairs']==48 and r['routes']==72 and r['pictures']==168 for r in viewer['results'])
    entrance=checks['entrances']['totals']['after']
    assert not entrance['blocked'] and not entrance['overlaps'] and entrance['minClearanceMm']>0
    assert all(m['overflow']==m['missed']==0 and m['hints']==24 for m in entrance['modes'].values())
    trial=read('opal/opal')
    assert len(trial['photos'])==6
    for name,h in trial['photos'].items():
        assert digest(ROOT/'opal'/name)==h
    for branch in ('story','thread','hall'):
        for step in ('first','next'):
            row=trial['rows'][branch+'-'+step+'-trial']
            assert row['hint'] and row['readable'] and not row['missed'] and not any(row['overflow'])
    installed=read('installed')
    assert set(installed)=={'5080','5081'}
    assert {r['layout'] for r in installed.values()}=={'desktop','touch'}
    assert all(r['revision']==release['worlds']['opal-viaduct'] and r['returns']==5 for r in installed.values())
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['timers']==5 and r['steps']==7
    print('Checked 24 sectors, 144 atlas images, 72 walking paths, 48 photo pairs and both player replays.')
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
