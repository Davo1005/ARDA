"""Check Quaymark from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/quaymark'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='stockholm'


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
    assert {k for k,v in sectors.items() if v['before']!=v['after']}==set(release['changedWorlds'])==set(sectors)
    assets={k:digest(WEB/k) for k in ('client.js','depot-renderer.js','arena.js','frontline-tour.js','assets/worlds/seoul/seed-trays.js',
                                    'assets/worlds/stockholm/catkin.js','assets/worlds/stockholm/nursery-load.js')}
    assert read('portable')['changed']==release['changedFiles']==assets
    for path,h in release['serverFiles'].items():
        assert digest(WEB.parent/path)==h
    images=[i for s in sectors.values() for p in s['poses'] for i in p['photos'].values()]
    assert len(images)==144
    for image in images:
        assert digest(WEB/'assets/sector-atlas'/image['file'])==image['sha256']
    assert all(v['old']==v['new'] and not v['raw']['pixels'] for v in read('plates')['views'].values())
    tests=read('checks/regression')
    assert tests['assemblies']['after']==release['serverSha256']
    assert tests['revisions']=={k:[r['before'],r['after']] for k,r in sectors.items()}
    assert set(tests['geometry']['unchanged'])==set(sectors)-{WORLD}
    assert tests['geometry']['totals']==dict(faces=664546,meshes=814,instances=966)
    assert tests['starts']==384 and tests['motion']['visits']==2368 and not tests['motion']['wallContacts']
    assert tests['guidedWalks']==22 and tests['sight']['samples']==2211840
    assert all(a['defaults']==dict(bed=False,steps=False) for a in tests['audio'].values())
    ferry=tests['ferry']
    assert ferry['circuits']['routes']==56 and ferry['circuits']['botLegs']==76
    assert ferry['timing']['contacts']==128 and ferry['timing']['deck']==dict(cyanFirst=64,amberFirst=64,tied=0)
    assert sum(c['windows'] for c in ferry['clocks'].values())==64
    assert sum(ferry['shots'][k]['attempts'] for k in ('spawn','fixture'))==213640
    assert [m[:2] for m in tests['geometry']['changedMesh']]==[['rime-ferry',892],['rime-ferry',918]]
    marks=read('marks/report')
    assert digest(ROOT/'marks/masks.json.gz')==marks['masks']
    assert len(marks['measurements'])==132
    for key,pair in marks['measurements'].items():
        left,right=pair['after']['frame']
        assert left['strong'] and right['strong'] and right['gap']>=1
        if key.count('-')==3 and 'Pick' in key:
            side=int('firPick' in key)
            assert not pair['before']['frame'][side]['strong']
            assert pair['after']['tray'][side]['strong']>pair['before']['tray'][side]['strong']
    for tag,build in marks['builds'].items():
        assert sectors[WORLD][tag]==build['revision']
        assert len(build['photos'])==36
        for name,h in build['photos'].items():
            assert digest(ROOT/'marks'/f'{tag}-{name}.webp')==h
    album=read('viewer')
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==86 and r['pictures']==182 and r['trials']==2 for r in album['results'])
    story=read('story/tour')
    assert len(story['photos'])==48 and len(story['cues'])==4
    for key,pair in story['photos'].items():
        for stage in ('before','after'):
            assert digest(ROOT/'story'/(stage+'-'+key))==pair[stage]
    for key,value in story['cues'].items():
        assert digest(ROOT/'story'/key)==value
    assert sum(m['visits'] for m in story['matches'])==256
    assert all(m['retries']==8 and m['immediate']==6 and m['restored'] for m in story['matches'])
    glaze=read('glaze/checks')
    assert glaze['released'] and not glaze['errors']
    assert glaze['version']==sectors['seoul']['after'] and len(glaze['views']['photos'])==144
    assert len(read('glaze/final')['inputs'])==253
    returns=read('returns')
    assert sum(len(b['visits']) for b in returns['bowls'])==108
    assert sum(len(b['visits']) for b in returns['cableway'])==198
    receipt=read('receipt/results')
    assert digest(ROOT/'receipt/masks.json.gz')==receipt['masks']
    assert sum(len(r['visits']) for r in receipt['tours'])==86
    for name,h in receipt['photos'].items():
        assert digest(ROOT/'receipt'/name)==h
    timing=read('timing')
    assert timing['versions']=={k:sectors[WORLD][k] for k in ('before','after')}
    assert len(timing['modes'])==3
    for data in timing['modes'].values():
        assert len(data['rows'])==24
        assert all(len(b['before']['samples'])==len(b['after']['samples'])==24 for b in data['rows'])
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==64 and r['returns']==3 and r['postcards']==6 and r['immediate']==6
    print('Checked 24 worlds, 144 atlas files, 132 crane samples, 86 picture pairs and both local replays.')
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
        for k,h in release['changedFiles'].items():
            assert sha256(fetch(k)).hexdigest()==h,k
        print('Quaymark matches the running game at',args.url)
