"""Check the Stitchrail release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/stitchrail'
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
        mode,name,stance,zoom=key.split('-')
        same=zoom=='2' and ((mode=='canvas' and name in ('leaf','rack','back')) or (name=='leaf' and stance=='s'))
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
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Index fault'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    plate='assets/sector-atlas/10-machine-now.webp'
    assert release['changedFiles']==read('portable')['changed']=={ART:digest(WEB/ART),plate:digest(WEB/plate)}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert (fit['fixedFaces'],fit['fixedVertices'])==(15822,19022)
    for key,faces in [('before',16300),('inlay',16040),('after',16206)]:
        assert fit['counts'][key]['faces']==faces
        racks=fit['racks'][key]
        assert sum(row['rays'] for rack in racks.values() for row in rack.values())==15680
        assert sum(row['open'] for rack in racks.values() for row in rack.values())==(0 if key=='after' else 2011)
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663363,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (16300,16206)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    cinder=checks['cinder']
    assert cinder['movingSight']['revision']==atlas[KEY]['after']
    assert cinder['movingSight']['unchangedVisible']==51112 and cinder['movingSight']['samples']==92160
    assert cinder['pursuits']['arrived']==16 and not cinder['pursuits']['pursuitContacts']
    assert cinder['visits']['visits']==112 and not cinder['visits']['wallContacts']
    routes=read('routes/comparison')
    for group in ('inlay','north','west'):
        timing=read(group+'/timing')
        assert digest(ROOT/group/'timing.json.gz')==timing['blocksSha256']
        assert set(timing['modes'])==({'canvas'} if group=='inlay' else {'webgl','canvas','narrow'})
        assert all(v['summary']['game']['blocks']==144 for v in timing['modes'].values())
        assert timing['versions']['before']==timing['versions']['control']==atlas[KEY]['before']
        assert timing['versions']['after']==fit['versions']['inlay' if group=='inlay' else 'after']
    for stage in ('before','after'):
        data=routes['builds'][stage]
        assert data['revision']==fit['versions'][stage]==atlas[KEY][stage]
        assert data['server']==checks['assemblies'][stage] and data['marbling']==fit['hashes'][stage]
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    for name,value in routes['sha256'].items():
        assert digest(ROOT/'routes'/name)==value
    for key,distinct,closed in [('north',208,0),('visits',216,72)]:
        visits=routes[key]
        assert visits['legs']==48 and visits['passes']==8 and not visits['contacts']
        assert [visits[k] for k in ('shots','hits','blocked','unmarked','closed')]==[216,96,120,0,closed]
        assert visits['distinct']==distinct and visits['closeTicks']==628
    coverage=routes['coverage']
    assert coverage['samples']==9280 and coverage['hidden']==128
    for key,minimum in [('clear',748),('northClear',746)]:
        assert coverage[key]['visible']==coverage[key]['samples']==768 and coverage[key]['minimum']==minimum
    for key in ('northClear','current','shown','northPassing','shelf'):
        assert not coverage[key]['changedFootprints']
    assert sum(coverage[k]['visible'] for k in ('current','shown','northPassing'))==5120
    assert coverage['shelf']['samples']==704 and not coverage['shelf']['changedReadings']
    assert routes['openings']['shots']==129056 and routes['shelf']['moving']==368
    assert checks['stations']['unchangedRgba']==143
    for mode,count in [('WebGL',285),('Canvas',178)]:
        record=checks['stations']['readback'][mode]
        assert record['paintPixels']==count and not record['overlap']
    assert {v['input']for v in read('live')}=={'touch','keyboard'}
    assert all(v['visits']==34 and v['sameAsPreview'] and v['restored'] and not v['browserErrors'] for v in read('live'))
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    salt=read('salt/comparison')
    assert salt['mapRevision']==release['worlds']['salt-archive']
    assert salt['server']==checks['assemblies']['before']
    tests=salt['focus']['outcomes']
    assert [len(tests[key]['spans']) for key in ('reserve','entry','release','both')]==[2,1,1,0]
    limited=read('salt/limited')
    case=limited['case']
    assert case['minimum']>.960 and case['command'][0]==313 and case['release'][0]==352
    for order in ('a1First','allyFirst'):
        for key,count in [('stress',222),('grid',432),('jitter',180),('dense',368),('marker',42)]:
            row=limited[order][key]
            assert row['finishes']==count and not row['misses'] and not row['delayed']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 224 photo pairs, 9,280 visibility checks and 170 story states.')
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
