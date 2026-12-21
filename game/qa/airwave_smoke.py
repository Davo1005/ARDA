"""Check the Airwave release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/airwave'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='cinder-library'
ART='assets/worlds/cinder-library/marbling.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==160
    for key,delta in shots['changes'].items():
        control=key.split('-')[1] in {'door','vat','pair','back'}
        assert bool(delta['pixels'])!=control
    story=read('story/tour')
    assert len(story['photos'])==32 and len(story['runs'])==5
    for run in story['runs']:
        assert not run['errors'] and len(run['visits'])==34
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==192 and r['pictures']==384 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert all(not p['raw']['pixels'] for p in read('plates')['views'].values())


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    assert release['changedFiles']==read('portable')['changed']=={ART:digest(WEB/ART)}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    ink=read('ink')
    assert ink['addedFaces']==396 and ink['triangles']==804 and 0<ink['minMm']<ink['maxMm']<5
    assert ink['hashes']['after']==digest(WEB/ART)
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=662979,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[ink['mesh'],n]for n in (15426,15822)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    cinder=checks['cinder']
    assert cinder['movingSight']['revision']==atlas[KEY]['after']
    assert cinder['movingSight']['unchangedVisible']==51112 and cinder['movingSight']['samples']==92160
    assert cinder['pursuits']['arrived']==16 and not cinder['pursuits']['pursuitContacts']
    assert cinder['visits']['visits']==112 and not cinder['visits']['wallContacts']
    routes,timing=read('routes/comparison'),read('timing')
    assert digest(ROOT/'timing.json.gz')==timing['blocksSha256']
    assert set(timing['modes'])=={'webgl','canvas','narrow'}
    assert all(v['summary']['game']['blocks']==144 for v in timing['modes'].values())
    for stage in ('before','after'):
        data=routes['builds'][stage]
        assert data['revision']==timing['versions'][stage]==atlas[KEY][stage]
        assert data['server']==checks['assemblies'][stage] and data['marbling']==ink['hashes'][stage]
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    for name,value in routes['sha256'].items():
        assert digest(ROOT/'routes'/name)==value
    visits=routes['visits']
    assert visits['legs']==48 and visits['passes']==8 and not visits['contacts']
    assert [visits[k] for k in ('shots','hits','blocked','unmarked')]==[216,96,120,72]
    assert routes['openings']['shots']==129056 and routes['shelf']['moving']==368
    controls=[row for v in routes['masks'].values() for row in v['controls'].values()]
    assert len(controls)==8 and all(r['samples']==512 for r in controls)
    assert sum(r['changedFootprints']for r in controls)==152
    assert sum(r['changedPixelCounts']for r in controls)==114
    assert {v['input']for v in read('live')}=={'touch','keyboard'}
    assert all(v['visits']==34 and v['sameAsPreview'] and v['restored'] and not v['browserErrors'] for v in read('live'))
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    salt=read('salt/comparison')
    assert salt['mapRevision']==release['worlds']['salt-archive']
    assert salt['server']==checks['assemblies']['before']
    assert salt['focus']['1628']['step111Distance']<.075<salt['focus']['1629']['step111Distance']
    for tag in ('a1First','allyFirst'):
        data=salt[tag]
        assert data['early']['count']==1005 and data['jitter']['count']==180
        assert data['stress']['count']==222 and data['grid']['count']==432
        assert not any(data[k]['turn']['misses']for k in ('stress','grid'))
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 192 photo pairs, 4,096 visibility checks and 170 story states.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and printing court match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
