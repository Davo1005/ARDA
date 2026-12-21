"""Check Echofoil from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/echofoil'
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
    assert {k for k,v in sectors.items() if v['before']!=v['after']}==set(release['changedWorlds'])==set(sectors)
    assets={k:digest(WEB/k) for k in ('yard.css','client.js','crew-log.js','assets/frontline-art.js',
                                      'assets/survey-craft.js','assets/lobby-look/world-stage.js')}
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

    sky=read('sky/sightings')
    assert set(sky['webgl'])==set(sky['canvas'])==set(sectors)
    assert len({r['craft'] for r in sky['webgl'].values()})==24
    for key,item in sky['webgl'].items():
        other=sky['canvas'][key]
        assert item['pose']==other['pose'] and item['route']==other['route']
        assert 1<=len(item['route'])<=3
        for sighting in (item,other):
            assert sighting['bounds'][3]<=185 and sighting['pixels']>60
        for photo in item['photos'].values():
            assert digest(ROOT/'sky'/photo['file'])==photo['sha256']
    for item in read('render/lobby').values():
        assert item['cancelled'] and not item['checks']['resizedOpen']['history']
    rose=read('render/rosevault')
    for side in ('before','after'):
        row=rose[side]
        assert row['revision']==sectors['yerevan'][side]
        assert len(row['public']['residency']['tiles'])==8
        # 'changed' measures the controlled texture transition within a build.
        # The paired comparison is between renderers at the same load state.
        assert all(not s['pairedDifferences'] for trial in row['trials'] for s in trial)
        assert [sum(f['draws'][i] for f in row['frames']) for i in (0,1)]==[641,657]
    assert rose['before']['frames']==rose['after']['frames']
    assert rose['before']['public']['cameras']==rose['after']['public']['cameras']

    story=read('story/report')
    for field,file in [('observations','observations.json.gz'),('manifest','manifest.json'),
                       ('repeats','repeats.json'),('outcomes','outcomes.json')]:
        assert digest(ROOT/'story'/file)==story[field],file
    assert set(story['boundary'])=={'480','559','560','568'}
    for stats in story['boundary'].values():
        assert stats['count']==stats['centres']==231
        assert not any(stats[k] for k in ('small','missed','overlaps','overflow'))
    wrapped=[r for r in story['clearance'] if r['width']==480]
    assert len(wrapped)==9 and all(r['centred']<2 and r['r3']>=4 for r in wrapped)
    scores=story['scores']['after']
    assert scores['outcomes']==dict(new=286,first=22,second=55,third=137,repeat=28)
    assert scores['returns']==scores['numberedLogs']==1056
    assert scores['markedPanels']==231 and scores['marks']==251
    for key,screen in scores['screens'].items():
        assert screen['count']==screen['hints']==screen['centres']==528
        assert not any(screen[x] for x in ('missed','overlaps','overflow'))
        if key.startswith('webgl'):
            assert not screen['small']

    viewer=read('viewer')
    assert len(viewer['files'])==106
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['visited']==528 and r['pictures']==126 for r in viewer['results'])
    gallery=json.loads((ROOT/'book.js').read_text(encoding='utf8').removeprefix('const book=').strip()[:-1])
    assert len(gallery)==len({r['picture'] for r in gallery})==24
    outcomes=read('story/outcomes')
    assert len(outcomes)==len({r['id'] for r in outcomes})==528
    assert sum(len(r['choices']) for r in outcomes)==1168
    assert sum(len(r['choices']) for r in outcomes if r['outcome']=='new')==598
    examples=read('story/manifest')+read('story/repeats')
    assert len(examples)==27
    fields=('id','world','launch','answers','clue','choices','outcome','ending')
    for place in gallery:
        key=place['cases'][0]['world']
        assert place['name']==sectors[key]['name'] and place['flight']==sky['webgl'][key]
        rows=[{k:s[k] for k in fields} for s in outcomes if s['world']==key]
        assert rows==place['cases']
        assert place['examples']==[s for s in examples if s['world']==key]
        assert place['example']==place['examples'][0]['id']
        for shot in place['examples']:
            assert shot in outcomes
            for tag in ('before','after'):
                file=shot[tag]
                assert viewer['files']['story/'+file]==story['photos'][file[len(tag)+1:-4]][tag]
    installed=read('installed')
    assert set(installed)=={'5081','5080'}
    assert {r['mode'] for r in installed.values()}=={'canvas','webgl'}
    for r in installed.values():
        assert r['revision']==release['worlds']['cloudbell-conservatory']
        assert set(r['card'])=={'pump','fresh','bleed','lock'}
        assert r['card']['lock']['marks'] and r['card']['bleed']['marks']
        assert not r['card']['pump']['marks']
    print('Checked 24 skies, 144 atlas images, 528 story decisions and both installed replays.')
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
