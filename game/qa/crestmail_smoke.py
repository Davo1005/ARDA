"""Check the Crestmail release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/crestmail'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='observatory'
ART='assets/worlds/observatory/aperture.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        same=name in ('array','sensor') or (zoom=='2' and name in ('dish','chart'))
        assert bool(delta['pixels'])!=same
    story=read('story/tour')
    assert len(story['photos'])==64 and len(story['runs'])==2
    for run in story['runs']:
        assert not run['errors'] and len(run['visits'])==56
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==256 and r['pictures']==512 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Listening dish'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    plate='assets/sector-atlas/02-crew-now.webp'
    assert release['changedFiles']==read('portable')['changed']=={ART:digest(WEB/ART),plate:digest(WEB/plate)}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==124 and fit['addedVertices']==572
    assert all(p['faces']==62 and min(p['strapGapMm'])>=23 for p in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663487,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (492,616)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    hill=checks['parallax']
    rooms=hill['fixedRooms']
    assert rooms['rooms']==512 and rooms['clocks']==64
    for mode in ('classic','gun-game'):
        crosses=rooms[mode]['crosses']
        assert len(crosses)==4 and len(set(crosses.values()))==1
    motion=hill['movingSight']
    assert motion['revision']==atlas[KEY]['after']
    assert motion['unchangedVisible']==17056 and motion['samples']==92160
    assert hill['pursuits']['arrived']==16 and not hill['pursuits']['pursuitContacts']
    assert hill['visits']['visits']==48 and not hill['visits']['wallContacts']
    assert hill['protection']['directedStarts']==256 and not hill['protection']['clear']
    assert hill['openings']['races']==128 and hill['circuits']['doors']==128
    routes=read('routes/comparison')
    timing=read('timing')
    assert digest(ROOT/'timing.json.gz')==timing['blocksSha256']
    assert set(timing['modes'])=={'webgl','canvas','narrow'}
    assert all(v['summary']['game']['blocks']==144 for v in timing['modes'].values())
    assert timing['versions']['control']==atlas[KEY]['before']
    for stage in ('before','after'):
        data=routes['builds'][stage]
        assert data['revision']==timing['versions'][stage]==atlas[KEY][stage]
        assert data['server']==checks['assemblies'][stage] and data['aperture']==fit['hashes'][stage]
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    visits=routes['visits']
    assert visits['legs']==48 and visits['passes']==8 and not visits['contacts']
    assert [visits[k] for k in ('shots','hits','blocked','unmarked','closeTicks')]==[432,192,240,54,628]
    coverage=routes['coverage']
    assert coverage['all']['samples']==6656 and not coverage['all']['changedFootprints']
    assert coverage['clear']['visible']==coverage['clear']['samples']==1536
    assert coverage['gap']['visible']==432 and not coverage['patch']['visible']
    assert checks['stations']['unchangedRgba']==143
    for mode,count in [('WebGL',4815),('Canvas',4757)]:
        record=checks['stations']['listeningDish'][mode]
        assert record['paintPixels']==count and not record['overlap'] and not record['changedTarget']
    assert {v['input']for v in read('live')}=={'touch','keyboard'}
    assert all(v['visits']==56 and v['sameAsPreview'] and v['restored'] and not v['browserErrors'] for v in read('live'))
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    salt=read('salt/comparison')
    assert salt['mapRevision']==release['worlds']['salt-archive']
    assert salt['server']==checks['assemblies']['before']
    cases=salt['focus']
    for name in ('steady','shortFirst','longFirst','uneven','reversed'):
        assert cases[name]['rules']['wait']['minimum']>.9
    assert cases['steady']['rules']['wait']['steps']==[313,352]
    assert cases['uneven']['rules']['wait']['steps']==[301,346]
    for order in ('a1First','allyFirst'):
        for key,count in [('stress',222),('grid',432),('jitter',180),('dense',368),('marker',42)]:
            row=salt[order][key]['wait']
            assert row['finishes']==count and not row['misses'] and not row['delayed']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 256 photo pairs, 6,656 visibility checks and 112 story states.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Parallax radio match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
