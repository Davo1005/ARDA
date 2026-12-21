"""Check the Waystitch release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/waystitch'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='montreal'
ART='assets/worlds/montreal/spokeline.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==224
    for key,delta in shots['changes'].items():
        assert bool(delta['pixels'])==(key.split('-')[1] not in ('die','wheel','chest','press'))
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,count in [('jar',22),('story',24)]:
            tour=read(name+'/tour')
            assert len(tour['photos'])==count and all(m['restored'] for m in tour['matches'])
            for key,hashes in tour['photos'].items():
                assert digest(ROOT/name/(stage+'-'+key))==hashes[stage]
    story=read('story/tour')['matches']
    assert sum(m['visits'] for m in story)==240 and sum(m['postcards'] for m in story)==6
    jars=read('jar/tour')['matches']
    assert [len(m['formerlyClipped']) for m in jars]==[30,0,3,0]
    assert all(m['minMarginPx']>7 for m in jars)
    arrow=read('arrow/report')
    assert arrow['sha256']==digest(WEB/ART) and len(arrow['photos'])==30
    for name,value in arrow['photos'].items():
        assert digest(ROOT/'arrow'/name)==value
    assert len(arrow['measurements'])==10
    assert all(v['gray32']>=14 and v['grayPeak']>=100 for v in arrow['measurements'].values())
    quiz=read('arrow/browser')
    assert digest(ROOT/'arrow/index.html')==quiz['sha256']
    assert [v['cases'] for v in quiz['results']]==[10]*4
    pins=read('pins/report')
    assert pins['revision']==atlas['rio-de-janeiro']['after']
    assert [len(t['visits']) for t in pins['tours']]==[35,35]
    for name,value in pins['photos'].items():
        assert digest(ROOT/'pins'/name)==value
    assert len(pins['measurements'])==8
    for key,group in pins['measurements'].items():
        trial=pins['trial'][key]
        assert len(group)==len(trial)==5
        assert all(0<a['strong']<b['strong'] for a,b in zip(group,trial))
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==270 and r['pictures']==540 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    plates=read('plates')['views']
    assert len(plates)==3
    assert all(r['old']==r['new']==r['saved'] and r['raw']['pixels']==0 for r in plates.values())


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert set(release['changedWorlds'])=={k for k,v in atlas.items() if v['before']!=v['after']}
    assert len(release['changedWorlds'])==11 and release['artWorlds']==[KEY]
    files=[ART,'arena.js','client.js','frontline-tour.js','yard.css']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664454,instances=966)
    assert [p[:2] for p in geometry['changedMesh']]==[['spokeline-cues',n] for n in (376,425)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['frostwheel']
    assert sector['mural']['addedFaces']==49 and not sector['mural']['coplanarConflicts']
    assert sector['combat']['shots']==252008 and sector['arrivals']['samples']==20441
    assert sector['circuits']['doorReturns']==256 and sector['circuits']['shelterReturns']==96
    assert sector['circuits']['protectedStarts']==256 and sector['circuits']['botTurns']==22
    assert checks['client']['atlas']['unchanged']==checks['stations']['unchangedRgba']==144
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    assert checks['stations']['matchedColour']==dict(WebGL=48,Canvas=48)
    assert checks['assemblies']['after']==release['serverSha256']
    assert len(read('timing')['modes'])==3
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    assert digest(ROOT/'timing.json.gz')==read('timing')['blocksSha256']
    for name,key in [('live',KEY),('jar/live','marrakesh')]:
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        assert {r['input'] for r in rows}=={'keyboard','touch'}
        for r in rows:
            assert r['revision']==atlas[key]['after'] and r['restored'] and not r['browserErrors']
            if name=='live':
                assert r['visits']==60 and r['returns']==3
            else:
                assert r['sameRouteAsPreview'] and r['poses']==8 and r['minMarginPx']>9
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas pictures, 270 photo pairs and the 10 arrow comparisons.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and mural match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
