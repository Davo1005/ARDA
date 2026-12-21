"""Check Goldrim from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/goldrim'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='marrakesh'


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
    assets={k:digest(WEB/k) for k in ('client.js','yard.css')}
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
    assert all(checks['served']['after'][k]==v for k,v in assets.items())
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    assert checks['audio']['after']['persisted']
    assert checks['worlds']==24 and checks['geometry']['totals']['faces']==664546
    rose=read('rose/steps')
    assert rose['goldrimServer']==release['serverSha256'] and rose['stepShotsPerEdition']==5856
    assert rose['room']==dict(shots=32976,before=468,after=468,newOrTransferred=0,centres=0)
    album=read('viewer')
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==36 and r['pictures']==72 for r in album['results'])
    story=read('story/tour')
    assert len(story['photos'])==22 and sum(m['visits'] for m in story['matches'])==146
    assert all(m['returns']==3 and m['filters']==6 and m['restored'] for m in story['matches'])
    assert sum(m['recovered']for m in story['matches'])==14
    assert story['rotation']['pairs']==84 and story['rotation']['cropped']==64
    assert digest(ROOT/'story/records.json.gz')==story['records']
    assert digest(ROOT/'story/rotation.json.gz')==story['sweep']
    compact=read('compact/results')
    assert len(compact['after'])==72 and compact['after'].keys()==compact['before'].keys()
    for name,row in compact['after'].items():
        previous=compact['before'][name]
        assert previous['pose']==row['pose'] and previous['box']['inspect-panel'][5]>0
        assert row['box']['inspect-panel'][4:]==[0,0] and row['projection']['bottomPx']>0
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
        assert r['visits']==(70 if r['input']=='touch' else 38)
        assert r['downloads']==3 and r['filters']==6
    print('Checked 24 worlds, 144 atlas files, 302 paired views, 36 photo pairs and both player replays.')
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
        print('Goldrim matches the running game at',args.url)
