"""Check the Shutter release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/shutter'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='kestrel-cableway'
ART='assets/worlds/kestrel-cableway/lantern.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        if key.split('-')[1] in ('watch','lens'):
            assert not delta['pixels']
    assert sum(bool(r['pixels'])for r in shots['changes'].values())==152
    story=read('story/tour')
    assert len(story['photos'])==54 and len(story['matches'])==2
    for result in story['matches']:
        assert result['visits']==56 and result['walks']==4 and result['winch']==33 and result['replies']==8
        assert result['sameRoutes'] and result['sameFrames'] and result['restored']
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    for name,value in story['cards'].items():
        assert digest(ROOT/'story'/name)==value
    for folder in ('layout','watch'):
        report=read(folder+'/report')
        archive=ROOT/folder/'samples.json.gz'
        assert digest(archive)==report['samples']
        data=json.loads(gzip.decompress(archive.read_bytes()))
        for stage in ('before','after'):
            if folder=='watch':
                assert len(report['sizes'])==len(data[stage])==5
                photos={r['file']:r['digest'] for d in data[stage] for r in d['rows'].values() if 'file' in r}
                assert len(photos)==21
            else:
                photos={r['photo']:r['sha256']for d in data[stage].values()for r in d['rows'] if 'photo' in r}
                assert len(photos)==8
            for name,value in photos.items():
                assert digest(ROOT/folder/(stage+'-'+name))==value
    skiff=read('skiff/report')
    assert digest(ROOT/'skiff/samples.json.gz')==skiff['samples']
    assert len(skiff['photos'])==21
    for name,value in skiff['photos'].items():
        assert digest(ROOT/'skiff'/name)==value
    signals=read('story/signal')
    assert signals['before']['samples']==signals['after']['samples']
    assert len(signals['after']['samples'])==8
    assert all(len(r['visits'])==33 and not r['errors']for s in signals.values()for r in s['winch'])
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==275 and r['pictures']==550 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Field radio','Rescue gondola'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/13-crew-now.webp','assets/sector-atlas/13-front-now.webp',
           'yard.css','assets/sector-atlas/views.js','frontline-tour.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==72 and fit['addedVertices']==302
    assert fit['mesh']=='frontline-salvage'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    for side in fit['sides']:
        assert side['strapGapMm']>30 and side['lidGapMm']>=50
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664165,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (612,684)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['kestrel']
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==33006 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and sector['pursuits']['pursuitContacts']==0
    assert sector['visits']['visits']==80 and not sector['visits']['wallContacts']
    circuit=sector['circuits']
    assert circuit['routes']==128 and circuit['botLegs']==50 and circuit['doorReturns']==192
    assert circuit['shots']==245904 and circuit['damagingShots']==2184
    assert circuit['protectedStarts']==256 and circuit['crossings']==32
    assert sector['arrivals']['samples']==18472 and sector['openings']['races']==128
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==143
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    stations=checks['stations']
    occupied=[r for r in stations.values()if isinstance(r,dict) and 'pose' in r]
    assert len(occupied)==32
    for row in occupied:
        assert not any(row[engine]['changedTarget'] for engine in ('WebGL','Canvas'))
    assert stations['gondola']['WebGL']['paintPixels']==3086 and not stations['lowGondola2x']['WebGL']['paintPixels']
    assert sector['radio']['outward']==72
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    for name in ('live','layout/live','watch/live'):
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        for r in rows:
            if name=='layout/live':
                assert r['style']==digest(WEB/'yard.css') and not r['errors']
                assert r['steps']==22 and r['compass']=='"↑"' and not any(r['overflow'].values())
            else:
                assert r['revision']==atlas[KEY]['after'] and r['restored'] and not r['browserErrors']
                if name=='live':
                    assert r['visits']==56 and r['walks']==4 and r['winch']==33 and r['replies']==8
                else:
                    assert r['sizes']['return']==[288,88]
    layout=read('layout/report')
    assert layout['style']['after']==digest(WEB/'yard.css') and layout['worlds']==24
    assert layout['layoutPairs']==1488 and layout['clues']==168 and layout['phonePairs']==204
    assert not any(layout['after']['overflows'].values()) and layout['after']['minTarget']>=44
    assert layout['scalePairs']==324 and not layout['after']['scaleOverflow']
    assert layout['before']['overflows']['largeNotice']==208
    assert layout['after']['focus']['wheel']['notice']==0
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 275 photo pairs, 128 routes and 245,904 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Kestrel Cableway match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
