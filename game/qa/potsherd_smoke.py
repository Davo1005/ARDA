"""Check the Potsherd release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/potsherd'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='reedline-conservatory'
ART='assets/worlds/reedline-conservatory/power.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        if name in ('feed','bank'):
            assert not delta['pixels']
        elif name not in ('stamp','back') or stance=='s':
            assert delta['pixels']>0
    assert sum(bool(change['pixels']) for change in shots['changes'].values())==152
    story=read('story/tour')
    assert len(story['photos'])==32 and len(story['matches'])==2
    for record in story['matches']:
        assert record['visits']==44 and record['wide']==8 and record['restored'] and record['replayed']
        assert record['choices']==20 and record['walks']==31 and record['survey']==10 and record['guide']==11
        assert all(min(row['changed'])>0 and not row['outside'] and min(row['centreRedDrop'])>50 and not any(row['underButton']) for row in record['frames'].values())
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['errors'] and len(run['visits'])==44 and len(run['wide'])==8
            assert run['revision']==atlas[KEY][stage]
            assert run['visits'][0]['camera']['zoom'] and run['visits'][0]['step']=='feed'
            samples=[row['samples']for row in run['wide']if 'file'in row.get('samples',{})]
            assert len(samples)==8
            for sample in samples:
                raw=gzip.decompress((ROOT/'story'/sample['file']).read_bytes())
                assert sha256(raw).hexdigest()==sample['sha256']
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
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Reed cuttings'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/08-crew-now.webp','client.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==48 and fit['addedVertices']==276
    assert fit['mesh']=='reed-bed'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    assert all(v['triangles']==90 and v['labels']==3 and v['marginMm']==5.125 for v in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663899,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (122,170)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['reedline']
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==14286 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and not sector['pursuits']['pursuitContacts']
    assert sector['visits']['visits']==112 and not sector['visits']['wallContacts']
    circuit=sector['circuits']
    assert circuit['routes']==168 and circuit['botLegs']==106 and circuit['doorReturns']==288
    assert circuit['shots']==129056 and circuit['damagingShots']==704
    assert circuit['protectedStarts']==256 and circuit['shelterReturns']==96
    assert sector['openings']['races']==128 and sector['arrivals']['samples']==34968
    assert checks['client']['atlas']['unchanged']==143 and checks['stations']['unchangedRgba']==142
    for place in ('reedCuttings','nurseryLamp'):
        for engine in ('WebGL','Canvas'):
            trial=checks['stations'][place][engine]
            assert not trial['changedTarget'] and not trial['outside']
            assert not trial['overlap']
    timing=read('timing')
    assert digest(ROOT/'timing.json.gz')==timing['blocksSha256']
    assert set(timing['modes'])=={'webgl','canvas','narrow'}
    assert all(v['summary']['game']['blocks']==144 for v in timing['modes'].values())
    assert timing['versions']['control']==atlas[KEY]['before']
    for stage in ('before','after'):
        assert timing['versions'][stage]==atlas[KEY][stage]
        sound=checks['audio'][stage]
        assert sound['defaults']==dict(bed=False,steps=False) and sound['persisted'] and not sound['pageErrors']
    assert release['serverSha256']==checks['assemblies']['after']
    assert {v['input'] for v in read('live')}=={'touch','keyboard'}
    assert all(v['visits']==44 and v['choices']==20 and v['wide']==8 and v['sameAsPreview']
               and v['restored'] and not v['browserErrors'] for v in read('live'))
    kiln=read('kiln/comparison')
    assert kiln['server']==checks['assemblies']['before']
    assert digest(ROOT/'kiln/trials.json.gz')==kiln['sha256']
    assert kiln['mapRevision']==atlas['kiln-arcade']['after']
    assert kiln['editions']==13 and kiln['identicalTracks']==32 and kiln['identicalTrips']==160
    assert kiln['unchangedRaces']==128 and [r['replyMm']for r in kiln['variants'][:2]]==[79,340]
    walk=read('walk/walk')
    assert walk['revision']==atlas['harbor']['after']
    archive=ROOT/'walk/frames.json.gz'
    assert digest(archive)==walk['sha256']
    traces=json.loads(gzip.decompress(archive.read_bytes()))
    assert walk['choices']==272 and walk['poses']==144 and walk['regular']==32
    cards=[]
    for tag,expected in (('prior',0),('test',2)):
        probe=walk['checks'][tag]
        assert probe['held']['touch']==expected
        assert all(r['secondFinger']==expected and not r['unwanted'] for r in probe['contacts'])
        for run in traces[tag]['runs']:
            assert run['revision']==walk['revision'] and not run['errors']
            cards.extend(run['shots'].values())
        for run in traces[tag]['cards']:
            cards.extend(row['postcard']for row in run['rows'].values()if 'postcard'in row)
    for view in traces['sweep']:
        cards.extend(dict(file=row['photo'],sha256=row['sha256'])for row in view['records']if 'photo'in row)
    assert len(cards)==walk['photos']==28
    for card in cards:
        assert digest(ROOT/'walk'/card['file'])==card['sha256']
    final=read('final')
    assert final['checks']==digest(ROOT/'checks/regression.json')
    assert final['layout']==digest(ROOT/'layout/report.json')
    assert final['changed']==['client.js'] and final['sameServer']==release['serverSha256']
    assert final['poses']==45 and final['worlds']==24 and final['finalClient']==digest(WEB/'client.js')
    layout=read('layout/report')
    assert len(layout['results'])==5
    assert all(min(screen['after']['reeds'])>=0 for screen in layout['results'])
    for tag in ('before','after'):
        for screen in layout[tag]:
            assert len(screen['rows'])==9
            assert screen['client']==final['originalClient' if tag=='before' else 'finalClient']
            for r in screen['rows']:
                if 'photo' in r:
                    assert digest(ROOT/'layout'/r['photo'])==r['sha256']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 224 photo pairs, 168 routes and 129,056 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Reedline Conservatory labels match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
