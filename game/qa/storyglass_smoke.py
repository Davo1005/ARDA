"""Check Storyglass from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/storyglass'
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
    assets={k:digest(WEB/k) for k in ('yard.css','client.js','assets/lobby-look/landmark-poses.js')}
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
    routes=read('routes')
    assert digest(ROOT.parent/'gatefold/paths/routes.json')==routes['source']
    assert routes['paths']==72 and routes['steps']==112957
    doors=read('doors/doors')
    assert set(routes['headings'])=={'salt-archive','reedline-conservatory'}
    for side in ('before','after'):
        entry=checks['entrances']['totals'][side]
        assert entry['runs']==288 and entry['blocked']==entry['overlaps']==0
        for key,views in routes['headings'].items():
            measures=checks['entrances']['worlds'][key][side]
            pose=measures['footing']['pose']
            assert all(abs(pose[axis]-value)<1e-12 for axis,value in views[side].items())
            assert views[side]['x']==0 and views[side]['z']==-5
            for mode in ('webgl','canvas'):
                assert len(measures[mode])==3
                for sample in measures[mode]:
                    door=sample['door']
                    assert (door['pixels']>0)==(side=='after')
                    if side=='after':
                        assert door['onAxis'] and not door['obstacles']
                        assert [r['pace'] for r in door['paths']]==['walk','run','crouch']
                        assert all(r['crossed'] for r in door['paths'])
    touch=read('touch/measurements')
    story=read('story/report')
    assert digest(ROOT/'story/observations.json.gz')==story['observations']
    assert story['releaseChecks']==42 and story['scores']['after']['digitKeys']==12
    for k,n in [('starts',70),('journal',1400)]:
        result=touch[k]['after']
        assert result['total']==result['pass']==n and result['minimumTarget']>=44
    summary=touch['postcards']['summary']['after']
    assert summary['pass']==summary['total']==36 and summary['minimumTextEdge']>=1
    assert summary['minimumPinEdge']>0 and len(touch['postcards']['visits'])==12
    assert len(touch['photos'])==62
    for name,h in touch['photos'].items():
        assert digest(ROOT/'touch'/name)==h,name
    for key in ('desktop','touch','fallback'):
        for kind,n in [('one',70),('two',70),('alternate',31),('home',66)]:
            result=story['scores']['after'][key][kind]
            assert result['hints']==result['centres']==result['count']==n
            assert not any(result[k] for k in ('overflow','missed','overlaps'))
            assert key=='desktop' or not result['small']

    viewer=read('viewer')
    scenes=json.loads((ROOT/'scenes.js').read_text(encoding='utf8').removeprefix('const scenes=').strip()[:-1])
    assert len(scenes)==len(sectors)==24 and len({tuple(s['paths']) for s in scenes})==24
    assert {s['name'] for s in scenes}=={s['name'] for s in sectors.values()}
    records=read('story/manifest')+read('story/alternates')
    panels={p['after']:p for p in records}
    assert len(story['photos'])==len(panels)==len(records)==101
    assert sum(len(s['stories']) for s in scenes)==35
    visited=set()
    for row in scenes:
        slug=row['slug']
        for side,pic in row['journal'].items():
            assert pic=='touch/'+side+'-'+slug+'.jpg'
            assert viewer['files'][pic]==touch['photos'][Path(pic).name]
        for branch in row['stories']:
            assert branch['slug']==slug and branch['hy']
            for frame in [branch['start'],*branch['options']]:
                record=panels.pop(Path(frame['after']).name)
                assert record['name']==row['name'] and record['branch']==branch['branch']
                assert record['label']==branch['label'] and frame['body']
                assert sectors[record['world']]['name']==row['name']
                for side in ('before','after'):
                    assert frame[side]=='story/'+record[side]
                    stem=Path(record[side]).stem.removeprefix(side+'-')
                    assert viewer['files'][frame[side]]==story['photos'][stem][side]
        if 'doors' in row:
            visited.add(slug)
            sequence=[]
            for side in ('before','after'):
                view=doors[side][slug]
                assert view['revision']==release['worlds'][slug]
                for shot in view['frames']:
                    sequence.append('doors/'+shot['file'])
                    assert viewer['files'][sequence[-1]]==shot['sha256']
            assert len(sequence)==5 and row['doors']==sequence
    assert not panels and visited==set(routes['headings'])
    assert len(viewer['files'])==264
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['pairs']==125 and r['branches']==35 and r['outcomes']==66
               and r['pictures']==260 for r in viewer['results'])
    installed=read('installed')
    assert set(installed)=={'5080','5081'}
    assert {r['layout'] for r in installed.values()}=={'desktop','touch'}
    assert all(r['revision']==release['worlds']['opal-viaduct'] and r['choices']==len(r['frames'])==6
               for r in installed.values())
    escape={side:read('checks/escape/'+side) for side in ('before','after')}
    assert escape['after']['client']==assets['client.js']!=escape['before']['client']
    for side,record in escape.items():
        assert digest(ROOT/'checks/escape'/(side+'.jpg'))==record['photo']
        assert len({(r['world'],r['mode']) for r in record['rows']})==8
    for a,b in zip(escape['before']['rows'],escape['after']['rows'],strict=True):
        assert (a['world'],a['mode'])==(b['world'],b['mode'])
        assert a['revision']==b['revision']==release['worlds'][b['world']]
        assert a['cancelable']==[True,True,False] and not b['cancelable']
        assert len(b['choices'])==6 and b['choices'][:2]==a['choices']
        assert b['choices'][:3]==b['choices'][3:]

    depth=read('checks/depth')
    assert depth['size']==[568,320] and len(depth['rows'])==124
    assert {row['world'] for row in depth['rows']}==set(sectors)
    assert sum(len(row['branches']) for row in depth['rows'])==256
    for row in depth['rows']:
        assert not any(row['overflow']) and row['hint'] and row['centre']
        assert not any(row[k] for k in ('small','overlap','clipped','cut','missed'))
    for mode in ('webgl','canvas'):
        payload=(json.dumps(depth['rows'],indent=2)+'\n').encode()
        assert sha256(payload).hexdigest()==depth['hashes'][mode]

    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==19 and r['timers']==5 and r['steps']==7
    print('Checked 24 sectors, 144 atlas images, 72 walking paths, 35 stories, 66 choices, 125 photo pairs and both player replays.')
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
