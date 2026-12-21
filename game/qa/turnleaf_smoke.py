"""Check Turnleaf from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/turnleaf'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='harbor'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify():
    release=read('release')
    atlas=read('../storyglass/atlas')
    sectors=atlas['sectors']
    assert len(sectors)==24
    assert release['worlds']=={k:v['after'] for k,v in sectors.items()}
    assert {k for k,v in sectors.items() if v['before']!=v['after']}==set(release['changedWorlds'])==set()
    assets={k:digest(WEB/k) for k in ('yard.css','client.js','crew-log.js')}
    assert set(release['serverFiles'])=={'GameRoom.cs','GameRoom.Bots.cs','BotRoute.cs','BotNavigationMesh.cs'}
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
    touch=read('touch/measurements')
    assert sum(r['screens'] for r in touch['cases'])==124 and touch['reviewed']==248
    for name,n in [('journal',2480),('closed',124),('openEdges',496),('closedEdges',496)]:
        result=touch['scores'][name]['after']
        assert result['pass']==result['total']==n and result['minimumTarget']>=44
    again=touch['r3']
    assert sum(r['pass'] for r in again['edges'])==992
    assert sum(r['pass'] for r in again['saffron'])==64
    assert again['stress']['pass'] and not again['stress']['overlap']
    for photo,h in touch['photos'].items():
        assert digest(ROOT/'touch'/photo)==h,photo

    story=read('story/report')
    for field,file in [('observations','observations.json.gz'),('recent','recent.json'),('outcomes','outcomes.json')]:
        assert digest(ROOT/'story'/file)==story[field]
    scores=story['scores']['after']
    assert scores['fourth']['count']==512 and scores['continuations']==112
    assert scores['exports']==60 and story['skiffTaps']==36
    assert scores['outcomes']==dict(new=155,first=21,second=71,repeat=9)
    assert all(not scores['fourth'][k] for k in ('missed','overflow','small','overlaps'))
    for n in ('480','500','511','512'):
        sample=scores['narrow'][n]
        assert sample['count']==24 and not any(sample[k] for k in ('missed','overflow','cuts','clipped'))
    for name in ('harbor','saffron-tideworks'):
        root=ROOT/'dock'/name
        docks=read('dock/'+name+'/dock')
        for mode in ('webgl','canvas'):
            rows=docks[mode]['after']
            assert [r['size'] for r in rows]==[[w,320] for w in range(511,561)]
            assert [r['size'][0] for r in docks[mode]['before'] if r['cut']]==list(range(512,535))
            for old,new in zip(docks[mode]['before'],rows,strict=True):
                assert not new['cut'] and not any(new['overflow'])
                assert all(old[k]==new[k] for k in ('view','frame','pose','clue'))
        for side,h in docks['photos'].items():
            assert digest(root/(side+'.jpg'))==h

    viewer=read('viewer')
    assert len(viewer['files'])==124
    for name,h in viewer['files'].items():
        assert digest(ROOT/name)==h,name
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['visited']==256 and r['pictures']==144 for r in viewer['results'])
    gallery=json.loads((ROOT/'book.js').read_text(encoding='utf8').removeprefix('const book=').strip()[:-1])
    assert len(gallery)==len({r['picture'] for r in gallery})==24
    outcomes=read('story/outcomes')
    assert len(outcomes)==len({r['id'] for r in outcomes})==256
    assert sum(len(r['choices']) for r in outcomes)==528
    records=read('log/entries')
    assert records.keys()==sectors.keys() and sum(map(len,records.values()))==35
    for place in gallery:
        sample=place['cases'][0]
        key=sample['world']
        assert place['name']==sectors[key]['name']
        assert place['cases']==[s for s in outcomes if s['world']==key]
        log=records[key][0]
        assert place['example']==log['id'] and log['file']==place['slug']+'.jpg'
        assert digest(ROOT/'log'/log['file'])==log['photo']
        for branch in records[key]:
            job=next(r for r in place['cases'] if r['id']==branch['id'])
            assert branch['visible'] and not branch['overflow']
            assert [r['choice'] for r in branch['steps']]==[job['launch'],*job['answers']]
            assert [r['n'] for r in branch['steps']]==[1,2,3,4]
        for side in ('before','after'):
            filename=side+'-'+place['slug']+'.jpg'
            assert viewer['files']['story/'+filename]==story['photos'][place['slug']][side]
            assert viewer['files']['touch/'+filename]==touch['photos'][filename]
    installed=read('installed')
    assert set(installed)=={'5081','5080'}
    assert {r['mode'] for r in installed.values()}=={'canvas','webgl'}
    for r in installed.values():
        assert r['revision']==release['worlds']['saffron-tideworks']
        assert r['card']['caption']=='Home port' and r['card']['exactFrame']
        assert digest(ROOT/'installed'/r['card']['file'])==r['card']['sha256']
    keyboard=read('installed/escape')
    assert keyboard['client']==assets['client.js'] and len(keyboard['rows'])==8
    assert all(len(r['choices'])==6 and not r['cancelable'] for r in keyboard['rows'])
    assert digest(ROOT/'installed/escape.jpg')==keyboard['photo']
    print('Checked 24 sectors, 144 atlas images, 35 story logs, 256 fourth choices and both installed replays.')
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
