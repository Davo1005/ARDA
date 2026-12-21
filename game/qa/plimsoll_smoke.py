"""Check the Plimsoll release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/plimsoll'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='cloudbell-conservatory'
ART='assets/worlds/cloudbell-conservatory/vent.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        if key.split('-')[1] in ('gauges','spike'):
            assert not delta['pixels']
    assert sum(bool(r['pixels'])for r in shots['changes'].values())==144
    story=read('story/tour')
    assert len(story['photos'])==34 and len(story['matches'])==2
    for result in story['matches']:
        assert result['visits']==53 and result['walks']==34 and result['pump']==25 and result['rapid']==4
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
    for folder in ('layout','controls','glass'):
        report=read(folder+'/report')
        archive=ROOT/folder/'samples.json.gz'
        assert digest(archive)==report['samples']
        data=json.loads(gzip.decompress(archive.read_bytes()))
        for stage in ('before','after'):
            if folder=='glass':
                assert len(report['sizes'])==len(data[stage])==5
                assert all(row['after']['detail']==row['after']['wide']==[3,18] for row in report['sizes'])
                photos={r['file']:r['digest'] for d in data[stage] for r in d['rows'].values() if 'file' in r}
                assert len(photos)==18
            elif folder=='controls':
                photos={k:v[stage]for k,v in report['photos'].items()}
                assert len(photos)==5
            else:
                photos={r['photo']:r['sha256']for d in data[stage].values()for r in d['rows'] if 'photo' in r}
                assert len(photos)==10
            for name,value in photos.items():
                assert digest(ROOT/folder/(stage+'-'+name))==value
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==259 and r['pictures']==518 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Signal relay','Glass dome'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/12-crew-now.webp','assets/sector-atlas/12-front-now.webp',
           'yard.css','client.js','frontline-tour.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==30 and fit['addedVertices']==120
    assert fit['mesh']=='frontline-salvage'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    for side in fit['sides']:
        assert len(side['tanks'])==3 and min(t['goldGapMm'] for t in side['tanks'])==16
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664093,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (504,534)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['cloudbell']
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==6760 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and sector['pursuits']['pursuitContacts']==0
    assert sector['visits']['visits']==80 and not sector['visits']['wallContacts']
    circuit=sector['circuits']
    assert circuit['routes']==128 and circuit['botLegs']==82 and circuit['doorReturns']==128
    assert circuit['shots']==181376 and circuit['damagingShots']==3024
    assert circuit['protectedStarts']==256 and circuit['crossings']==24
    assert sector['arrivals']['samples']==45044 and sector['openings']['races']==128
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==142
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    assert checks['stations']['manualCinder']['matched']==10
    for place in ('dome','water','signal','front','rear','lowFront','lowRear','gauges','lowGauges','lowDome'):
        for suffix in ('','2x'):
            for engine in ('WebGL','Canvas'):
                assert not checks['stations'][place+suffix][engine]['changedTarget']
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    for name in ('live','layout/live','controls/live','glass/live'):
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        for r in rows:
            if name=='layout/live':
                assert r['style']==digest(WEB/'yard.css') and not r['errors']
                assert r['steps']==18 and r['compass']=='"↑"' and not any(r['overflow'].values())
            elif name=='controls/live':
                assert r['sameAsPreview'] and not r['browserErrors'] and r['movement']==12 and r['skiffPicks']==28
            else:
                assert r['revision']==atlas[KEY]['after'] and r['restored'] and not r['browserErrors']
                if name=='live':
                    assert r['visits']==53 and r['walks']==34 and r['pump']==25 and r['rapid']==4
                else:
                    assert r['totals']['detail']==r['totals']['wide']==[3,18]
    layout=read('layout/report')
    assert layout['style']['after']==digest(WEB/'yard.css') and layout['worlds']==24
    assert layout['layoutPairs']==1488 and layout['clues']==168 and layout['phonePairs']==204
    assert not any(layout['after']['overflows'].values()) and layout['after']['minTarget']>=44
    controls=read('controls/report')
    assert controls['cinder']['firstTurn']['yawDelta']>0>controls['cinder']['corrected']['yawDelta']
    assert controls['skiff']['picks']==168 and controls['software']['picks']==28
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 259 photo pairs, 128 routes and 181,376 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Cloudbell Conservatory match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
