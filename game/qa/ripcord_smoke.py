"""Check the Ripcord release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/ripcord'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='saffron-tideworks'
ART='assets/worlds/saffron-tideworks/vane.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        assert bool(delta['pixels'])==(key.split('-')[1]!='hold')
    story=read('story/tour')
    assert len(story['photos'])==40 and len(story['matches'])==2
    for result in story['matches']:
        assert result['visits']==35 and result['walks']==13 and result['boat']==59 and result['night']==30
        assert result['sameCameras'] and result['sameFrames'] and result['restored']
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    for name,value in story['cards'].items():
        assert digest(ROOT/'story'/name)==value
    send=read('send/report')
    assert len(send['matches'])==5 and len(send['photos'])==7
    for r in send['matches']:
        frame=r['after']['send']
        assert frame['strong']==9 and frame['tips']==2 and frame['knobs']==3
    for name,pair in send['photos'].items():
        for stage in ('before','after'):
            assert digest(ROOT/'send'/(stage+'-'+name))==pair[stage]
    passage=read('passage/report')
    assert sum(row['pairs']for row in passage)==96
    assert all(not row['after']['overflow'] and not row['after']['missed'] for row in passage)
    samples=json.loads(gzip.decompress((ROOT/'passage/samples.json.gz').read_bytes()))
    for stage,sizes in samples.items():
        assert len(sizes)==3
        photos=[r for data in sizes.values() for r in data['rows'] if 'photo' in r]
        assert len(photos)==5
        for row in photos:
            assert digest(ROOT/'passage'/(stage+'-'+row['photo']))==row['sha256']
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==251 and r['pictures']==502 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Aid station','Clinic case'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/11-crew-now.webp','assets/sector-atlas/11-front-now.webp',
           'yard.css','client.js','frontline-tour.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==44 and fit['addedVertices']==176
    assert fit['mesh']=='saffron-case'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    assert all(v['triangles']==44 and v['parcelFaces']==[6,11,5] and v['minGapMm']>2.9 for v in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664063,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (72,116)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['saffron']
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==14338 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and sector['pursuits']['pursuitContacts']==0
    assert sector['visits']['visits']==96 and not sector['visits']['wallContacts']
    circuit=sector['circuits']
    assert circuit['routes']==88 and circuit['botLegs']==82 and circuit['doorReturns']==128
    assert circuit['shots']==163960 and circuit['damagingShots']==2840
    assert circuit['protectedStarts']==256 and circuit['crossings']==32
    assert sector['arrivals']['samples']==30438 and sector['openings']['races']==128
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==142
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    assert checks['stations']['manualCinder']['matched']==10
    for place in ('clinic','aid','south','north','latch','southGap','northGap'):
        for suffix in ('','2x'):
            for engine in ('WebGL','Canvas'):
                assert not checks['stations'][place+suffix][engine]['changedTarget']
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    for name in ('live','layout/live','send/live'):
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        for r in rows:
            if name=='layout/live':
                assert r['style']==digest(WEB/'yard.css') and not r['errors']
                assert r['portrait']==17 and r['story']==8 and r['compass']=='"↑"'
            else:
                assert r['sameAsPreview'] and not r['browserErrors']
                if name=='live':
                    assert r['revision']==atlas[KEY]['after'] and r['visits']==35 and r['boat']==59
                else:
                    assert r['revision']==atlas['cinder-library']['after'] and r['photos']==7
    layout=read('layout/report')
    assert layout['style']['after']==digest(WEB/'yard.css') and layout['worlds']==24
    assert layout['pairs']==990 and layout['unchangedSigns']==876 and layout['portraitPairs']==136
    assert layout['before']['overflow']==53 and layout['before']['affectedByInset']==96
    for key in ('overflow','portraitOverflow','affectedByInset'):
        assert not layout['after'][key]
    assert digest(ROOT/'layout/samples.json.gz')==layout['samples']
    assert len(layout['photos'])==14 and all((ROOT/'layout'/key).is_file()for key in layout['photos'])
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 251 photo pairs, 88 routes and 163,960 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Saffron Tideworks case match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
