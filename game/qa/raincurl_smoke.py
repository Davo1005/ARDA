"""Check Raincurl from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/raincurl'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='tokyo'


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
    assets={k:digest(WEB/k) for k in ('depot-renderer.js','arena.js','assets/worlds/tokyo/waxwing.js')}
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
    assert set(tests['geometry']['unchanged'])==set(sectors)
    assert tests['geometry']['totals']==dict(faces=664546,meshes=814,instances=966)
    assert tests['starts']==384 and tests['motion']['visits']==2368 and not tests['motion']['wallContacts']
    assert tests['guidedWalks']==22 and tests['sight']['samples']==2211840
    assert all(a['defaults']==dict(bed=False,steps=False) for a in tests['audio'].values())
    market=tests['coil']
    assert market['circuits']['positions']==23746 and market['circuits']['courierLegs']==160
    assert market['circuits']['routes']==240 and market['circuits']['doorReturns']==416
    assert market['openings']['cyanFirstEntries']==market['openings']['amberFirstEntries']==64
    assert len(market['actors'])==14 and market['paper']['samples']==2101
    assert market['paper']['firstInkMs']==[1366,1345]
    assert sum(c['windows'] for c in market['clocks'].values())==64
    marks=read('marks/results')
    assert digest(ROOT/'marks/masks.json.gz')==marks['masks']
    assert marks['modules']['after']==assets['assets/worlds/tokyo/waxwing.js']
    assert len(marks['measurements'])==16
    for pair in marks['measurements'].values():
        assert len(pair['before'])==len(pair['after'])==3
        for a,b in zip(pair['before'],pair['after']):
            assert b['strong']>a['strong'] and b['strong']>=5 and b['edgeConnected']
    album=read('viewer')
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==52 and r['pictures']==104 and r['trials']==3 for r in album['results'])
    story=read('story/tour')
    assert len(story['photos'])==44
    for key,pair in story['photos'].items():
        for stage in ('before','after'):
            assert digest(ROOT/'story'/(stage+'-'+key))==pair[stage]
    assert sum(m['visits'] for m in story['matches'])==172
    assert all(m['retries']==3 and m['immediate']==4 and m['restored'] for m in story['matches'])
    glaze=read('glaze/checks')
    assert glaze['revision']==sectors['seoul']['after'] and len(glaze['photos'])==152
    assert not glaze['errors'] and set(glaze['cleared'])=={'revision','world','combat'}
    assert len(glaze['resources'])==5 and glaze['resources'][-1]['counts']['uploads']>0
    for r in glaze['resources'][:4]:
        assert r['maskBytes']==12248 and r['tiles']==12 and not any(r['counts'].values())
    assert all(v['freed'] and v['restored'] and not v['errors'] for v in read('glaze/travel').values())
    returns=read('returns')
    assert sum(len(r['visits']) for r in returns['bowls'])==108
    assert sum(len(r['visits']) for r in returns['cableway'])==198
    assert sum(len(r['cards']) for r in returns['bowls'])==32
    rose=read('rose/results')
    assert rose['source']==digest(WEB/'assets/worlds/yerevan/fourfold.js')
    assert digest(ROOT/'rose/pixels.json.gz')==rose['pixels']
    photos=dict(rose['photos'])
    for row in rose['tours']:
        photos.update(row['photos'])
    assert len(rose['results'])==10 and len(photos)==8
    for name,h in photos.items():
        assert digest(ROOT/'rose'/name)==h
    start=read('openings/openings')
    assert start['serverSha256'][1]==release['serverSha256']
    for sector in sectors.values():
        if sector['name'] in start['worlds']:
            room=start['worlds'][sector['name']]
            assert room['revisions']==[sector['before'],sector['after']]
            assert room['races']['races']==128
    rose=start['worlds']['Rosevault']
    assert not rose['allCentresPassed'] and rose['shots']['centreDamage']==24
    print('Known baseline issue in Rosevault: 24 centre hits on Amber 3. See openings/README.md.')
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
        assert r['visits']==43 and r['returns']==3 and r['postcards']==4 and r['immediate']==4
    print('Checked 24 worlds, 144 atlas files, 48 printed hooks, 52 picture pairs and both local replays.')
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
        print('Raincurl matches the running game at',args.url)
