"""Check Wayfinder from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/wayfinder'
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
    assets={k:digest(WEB/k) for k in ('yard.css','field-journal.js')}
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

    totals=checks['subjects']['totals']['after']
    assert totals['views']==totals['visible']==totals['readableHints']==72
    assert not totals['overflow'] and totals['minimum']>0
    assert checks['crossings']['approaches']==48 and checks['crossings']['traversals']==144
    posts=read('posts/measurements')
    cover=read('cover/report')
    assert len(posts['pairs'])==len(cover['photos'])==24
    assert digest(ROOT/'cover/observations.json.gz')==cover['observations']
    for key,n in [('webgl',1920),('canvas',400),('followups',435)]:
        result=posts['scores'][key]['after']
        assert result['total']==result['pass']==n and result['minimumTarget']>=44
    assert sum(row['total'] for row in posts['edges'])==216
    assert sum(row['statusOverhangs'] for row in posts['edges'])==2
    assert posts['preservedScroll']==[47,47]
    assert sum(r['taps'] for r in posts['actions'])==90 and all(not r['newMisses'] for r in posts['actions'])
    shelter=cover['scores']['after']['shelter']
    assert shelter['count']==shelter['hints']==shelter['centres']==1920
    assert not any(shelter[k] for k in ('overflow','missed','overlaps','small'))
    assert cover['scores']['after']['exports']==196
    for name,h in posts['photos'].items():
        assert digest(ROOT/'posts'/name)==h,name

    viewer=read('viewer')
    spots=read('spots/spots')
    scenes=json.loads((ROOT/'scenes.js').read_text(encoding='utf8').removeprefix('const scenes=').strip()[:-1])
    assert len(scenes)==len(spots)==24
    for (key,sector),row,pair in zip(spots.items(),scenes,posts['pairs'],strict=True):
        assert sector['name']==row['title']==pair['name']==sectors[key]['name']
        assert sector['revision']==pair['revision']==release['worlds'][key]
        assert len(set(row['options']))==3 and 0<=row['answer']<3
        assert len(sector['stops'])==len(row['views'])==3
        assert sector['stops'][0]['sha256']==sectors[key]['poses'][0]['photos']['now']['sha256']
        for kind,v,p in zip(('near','cover','far'),row['views'],sector['stops'],strict=True):
            assert v['name']==p['name'] and viewer['files'][v['photo']]==p['sha256']
            slug=row['slug']
            for side in ('before','after'):
                file=side+'-'+slug+'.jpg'
                h=cover['photos'][slug][side] if kind=='cover' else posts['photos'][kind+'/'+file]
                assert viewer['files'][v[side]]==h
    assert len(viewer['files'])==220
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['pairs']==72 and r['answers']==24 and r['pictures']==216 for r in viewer['results'])
    survey=read('entrance/survey')
    assert set(survey)==set(sectors)
    for key,entry in survey.items():
        assert entry['revision']==release['worlds'][key]
        states=entry['states']
        assert states['arrival']['pose']==states['return']['pose']==states['trial']['pose']
        assert states['arrival']['controls']==states['return']['controls']==states['trial']['controls']
        trial=states['trial']
        assert trial['hint'] and not any(trial['overflow'])
        assert not any(trial[k] for k in ('cut','missed','small','clipped','overlap'))
        for name,h in entry['photos'].items():
            assert digest(ROOT/'entrance'/name)==h
    installed=read('installed')
    assert set(installed)=={'5080','5081'} and {r['renderer'] for r in installed.values()}=={'webgl','canvas'}
    for result in installed.values():
        assert result['exactFrame'] and result['frame']==[303,243] and result['world']==WORLD
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['timers']==5 and r['steps']==7
    print('Checked 24 sectors, 144 atlas images, 72 landmarks, 72 photo pairs and both player replays.')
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
