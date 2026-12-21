"""Check the Boundleaf release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/boundleaf'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='cinder-library'
ART='assets/worlds/cinder-library/marbling.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,_,zoom=key.split('-')
        same=zoom=='2' and (name=='pair' or (mode=='canvas' and name=='leaf'))
        assert bool(delta['pixels'])!=same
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
    assert all(r['comparisons']==224 and r['pictures']==448 for r in viewer['results'])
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
    fit=read('fit')
    assert fit['addedFaces']==478 and fit['triangles']==952 and fit['addedVertices']==740
    for key,stops in zip(('original','linen','timber','both'),(48,56,112,120)):
        row=fit[key]
        assert (row['open'],row['clear'],row['stopped'])==(96,628,stops)
    assert fit['both']['closed']=={'seam':8,'edges':64}
    assert fit['hashes']['after']==digest(WEB/ART)
    span=read('span')
    assert span['marbling']==fit['hashes']['after']
    north=span['racks']['endpaper-north-rack']
    assert sum(r['rays']for r in north.values())==7720 and all(r['open']==0 for r in north.values())
    west=span['racks']['endpaper-west-rack']
    assert west['width-1.21']['open']==west['width-0.83']['open']==804
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663457,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (15822,16300)]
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
        assert data['server']==checks['assemblies'][stage] and data['marbling']==fit['hashes'][stage]
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    for name,value in routes['sha256'].items():
        assert digest(ROOT/'routes'/name)==value
    visits=routes['visits']
    assert visits['legs']==48 and visits['passes']==8 and not visits['contacts']
    assert [visits[k] for k in ('shots','hits','blocked','unmarked','closed')]==[216,96,120,0,72]
    assert visits['distinct']==208 and visits['closeTicks']==628
    assert routes['sweep']['gaps']=={'before':3188,'after':0} and routes['sweep']['outside']==5760
    coverage=routes['coverage']
    assert coverage['clear']==dict(samples=768,visible=768,minimum=746)
    assert coverage['edges']['visible']==512 and coverage['seam']['visible']==64
    assert coverage['current']['visible']==coverage['shown']['visible']==832
    assert routes['openings']['shots']==129056 and routes['shelf']['moving']==368
    controls=[row for v in routes['masks'].values() for row in v['controls'].values()]
    assert len(controls)==8 and all(r['samples']==512 for r in controls)
    assert sum(r['changedFootprints']for r in controls)==1536
    assert sum(r['changedPixelCounts']for r in controls)==1536
    assert {v['input']for v in read('live')}=={'touch','keyboard'}
    assert all(v['visits']==34 and v['sameAsPreview'] and v['restored'] and not v['browserErrors'] for v in read('live'))
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    salt=read('salt/comparison')
    assert salt['mapRevision']==release['worlds']['salt-archive']
    assert salt['server']==checks['assemblies']['before']
    for duration in ('95','100'):
        trials=salt['focus'][duration]['outcomes']
        assert .7134<trials['turn']['minimum']<.7135 and trials['turn']['step']==328
        assert trials['reserve']['minimum']>1.097 and trials['reserve']['command'][0]==325
    for tag in ('a1First','allyFirst'):
        data=salt[tag]
        for key,count in [('stress',222),('grid',432),('jitter',180),('dense',368),('marker',42)]:
            assert data[key]['count']==count and not data[key]['reserve']['misses']
        assert data['early']['reserve']['overlapsCleared']==463
    assert len(salt['residual']['reserve']['spans'])==2
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 224 photo pairs, 4,096 visibility checks and 170 story states.')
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
