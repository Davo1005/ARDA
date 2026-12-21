"""Check the Pinroll release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/pinroll'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='rio-de-janeiro'
ART='assets/worlds/rio-de-janeiro/downbeat.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==224
    for key,delta in shots['changes'].items():
        assert bool(delta['pixels'])==(key.split('-')[1] not in ('bank','comb','strip','loop'))
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,count in [('jar',32),('story',24)]:
            tour=read(name+'/tour')
            assert len(tour['photos'])==count and all(m['restored'] for m in tour['matches'])
            for key,hashes in tour['photos'].items():
                assert digest(ROOT/name/(stage+'-'+key))==hashes[stage]
    story=read('story/tour')['matches']
    assert sum(m['visits'] for m in story)==140 and sum(m['postcards'] for m in story)==7
    assert all(m['retries']==4 and m['delivered']==2 for m in story)
    jars=read('jar/tour')['matches']
    assert [len(m['changes']) for m in jars]==[10,0,1,0]
    assert all(m['minMarginPx']>7 for m in jars) and sum(m['poses'] for m in jars)==152
    heads=read('heads/report')
    assert heads['sources']['after']==digest(WEB/ART)
    assert digest(ROOT/'heads/masks.json.gz')==heads['masks']
    assert len(heads['measurements'])==16
    for pair in heads['measurements'].values():
        a,b=pair['before']['strong'],pair['after']['strong']
        assert len(a)==len(b)==6 and all(i<j for i,j in zip(a,b))
        assert pair['after']['gripDistancePx']>=4
    bowl=read('bowl/study')
    assert bowl['version']==atlas['seoul']['after'] and [len(r['visits']) for r in bowl['tours']]==[18,18]
    for folder,report in [('heads',heads),('bowl',bowl)]:
        for name,value in report['photos'].items():
            assert digest(ROOT/folder/name)==value
    quiz=read('heads/browser')
    for name,value in quiz['files'].items():
        assert digest(ROOT/'heads'/name)==value
    assert [v['cases'] for v in quiz['results']]==[16]*4
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==280 and r['pictures']==560 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    plates=read('plates')['views']
    assert len(plates)==3
    assert [name for name,r in plates.items() if r['raw']['pixels'] or r['old']!=r['new']]==['Five beats']
    assert plates['Five beats']['new']==digest(WEB/'assets/sector-atlas/20-crew-now.webp')


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert set(release['changedWorlds'])=={k for k,v in atlas.items() if v['before']!=v['after']}
    assert release['changedWorlds']==release['artWorlds']==[KEY]
    files=[ART,'yard.css','assets/sector-atlas/20-crew-now.webp']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664520,instances=966)
    assert [p[:2] for p in geometry['changedMesh']]==[['frontline-salvage',n] for n in (740,806)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['resonance']
    radio=sector['radio']
    assert radio['after']['facesPerSide']==73 and radio['after']['plaqueMarginMm']['redGrip']>20
    assert radio['after']['pinHeightsMm']==radio['before']['pinHeightsMm']
    assert sector['combat']['shots']==129056 and sector['arrivals']['samples']==15594
    assert sector['arrivals']['acceptedShots']==7808 and sector['timing']['contacts']==128
    assert sector['circuits']['routes']==104 and sector['circuits']['botTurns']==22
    assert checks['client']['atlas']['unchanged']==143 and checks['stations']['unchangedRgba']==142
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
                assert r['visits']==35 and r['returns']==2 and r['retries']==4
            else:
                assert r['sameRouteAsPreview'] and r['poses']==8 and r['minMarginPx']>9
    pacing=read('pacing')
    assert pacing['revision']==release['worlds'][KEY]
    assert pacing['size']==[640,360] and pacing['tier']==1
    cases=[(camera,zoom) for camera in ('drum','reverse','crew') for zoom in (1,2)]
    assert [(b['route'],b['zoom']) for b in pacing['blocks']]==cases+cases[::-1]
    assert all(len(b['samples'])==36 for b in pacing['blocks'])
    assert pacing['summary']['frames']==432
    assert all(0<draw<=interval for b in pacing['blocks'] for draw,interval in b['samples'])
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas pictures, 280 photo pairs and 16 radio comparisons.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and radio match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
