"""Check Seedrise from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/seedrise'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='seoul'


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
    assert [k for k,v in sectors.items() if v['before']!=v['after']]==release['changedWorlds']==[WORLD]
    assets={k:digest(WEB/k) for k in ('client.js','yard.css','assets/worlds/seoul/seed-trays.js')}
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
    assert tests['geometry']['totals']==dict(faces=664520,meshes=814,instances=966)
    assert tests['starts']==384 and tests['motion']['visits']==2368 and not tests['motion']['wallContacts']
    assert tests['guidedWalks']==22 and tests['sight']['samples']==2211840
    assert all(a['defaults']==dict(bed=False,steps=False) for a in tests['audio'].values())
    glaze=tests['glaze']
    assert glaze['circuits']['routes']==112 and glaze['circuits']['botTurns']==36
    assert glaze['combat']['samples']==29394
    assert sum(c['windows'] for c in glaze['clocks'].values())==64
    assert sum(s['shots'] for s in glaze['combat']['static'].values())==253752
    views=read('views/views')
    g=views['geometry']
    assert g['ordinary']==621 and g['joined']==581 and len(g['removed'])==40
    assert sorted(g['omitted'].values())==[10]*4
    assert views['repeated']==len(views['pairs'])==36
    for key,p in views['pairs'].items():
        hashes=p['sha256']
        assert hashes['before']==hashes['grown']!=hashes['joined'] and p['strong']>0
        for label,value in hashes.items():
            assert digest(ROOT/'views'/f'{label}-{key}.webp')==value
    album=read('viewer')
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==88 and r['pictures']==212 for r in album['results'])
    for name,count in [('story',40),('jar',12)]:
        t=read(name+'/tour')
        assert len(t['photos'])==count and all(m['restored'] for m in t['matches'])
        for key,pair in t['photos'].items():
            for stage in ('before','after'):
                assert digest(ROOT/name/(stage+'-'+key))==pair[stage]
    story=read('story/tour')
    assert sum(m['visits'] for m in story['matches'])==108
    assert len(story['differences'])==32
    assert all(bool(d['changed'])==('-repair-' in name) for name,d in story['differences'].items())
    jar=read('jar/tour')
    assert digest(ROOT/'jar/trial-open-1-320.jpg')==jar['trialPhoto']
    assert [sum(m[k] for m in jar['matches']) for k in ('opened','closed')]==[76,152]
    assert sum(len(m['changes']) for m in jar['matches'])==22
    for k,v in read('story/fit')['photos'].items():
        assert digest(ROOT/'story'/k)==v
    control=read('cableway/controls')
    assert len(control['after'])==6
    for a,b in zip(control['before'],control['after'],strict=True):
        assert a['visits']==b['visits'] and len(b['visits'])==33 and not b['errors']
        if b['mode']=='webgl':
            card=b['postcard']
            assert a['postcard']==card and card['exactFrame']
            assert digest(ROOT/'cableway'/card['file'])==card['sha256']
    time=read('timing')
    assert time['versions']==views['versions']=={t:sectors[WORLD][t] for t in ('before','after')}
    assert len(time['modes'])==3
    for block in time['modes'].values():
        assert len(block['rows'])==24
        for row in block['rows']:
            assert len(row['before']['samples'])==len(row['after']['samples'])==24
    assert all(v['first']['n']==12 for v in read('preparation').values())
    ferry=read('ferry/study')
    assert len(ferry['measurements'])==24
    assert digest(ROOT/'ferry/masks.json.gz')==ferry['maskDigest']
    for section in [ferry,*ferry['tours']]:
        for k,v in section['photos'].items():
            assert digest(ROOT/'ferry'/k)==v
    for trial in ferry['tours']:
        assert trial['revision']==release['worlds']['stockholm'] and not trial['errors']
    for file,key in [('live',WORLD),('jar/live','marrakesh')]:
        rows=read(file)
        assert {r['port'] for r in rows}=={5080,5081}
        assert {r['input'] for r in rows}=={'touch','keyboard'}
        for r in rows:
            assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][key]
            if file=='live':
                assert r['visits']==27 and r['returns']==3 and r['postcards']==8 and r['immediate']==2
            else:
                assert r['filters']==6 and r['poses']==(24 if r['width']==320 else 44)
    print('Checked 24 worlds, 144 atlas images, 88 comparisons, 36 planted views and both local replays.')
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
        print('Seedrise matches the running game at',args.url)
