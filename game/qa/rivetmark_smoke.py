"""Check the Rivetmark release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/rivetmark'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='opal-viaduct'
ART='assets/worlds/opal-viaduct/trestle.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        if name in ('survey','chart'):
            assert not delta['pixels']
        else:
            assert delta['pixels']>0
    assert sum(bool(change['pixels']) for change in shots['changes'].values())==160
    story=read('story/tour')
    assert len(story['photos'])==32 and len(story['matches'])==2
    for record in story['matches']:
        assert record['visits']==40 and record['wide']==5 and record['restored'] and record['replayed']
        assert record['choices']==20 and record['walks']==25 and record['survey']==12 and record['guide']==22 and record['guideChoices']==16
        assert all(sum(row['changed'])>0 and not row['outside'] for row in record['frames'].values())
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['errors'] and len(run['visits'])==40 and len(run['wide'])==5
            assert run['revision']==atlas[KEY][stage]
            assert run['visits'][0]['camera']['zoom'] and run['visits'][0]['step']=='van'
            samples=[row['samples']for row in run['wide']if 'file'in row.get('samples',{})]
            assert len(samples)==5
            for sample in samples:
                raw=gzip.decompress((ROOT/'story'/sample['file']).read_bytes())
                assert sha256(raw).hexdigest()==sample['sha256']
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    for row in story['control']['frames']:
        sample=row['samples']
        raw=gzip.decompress((ROOT/'story'/sample['file']).read_bytes())
        assert sha256(raw).hexdigest()==sample['sha256']
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==224 and r['pictures']==448 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Survey van','Broken span'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/09-crew-now.webp','assets/sector-atlas/09-front-now.webp','yard.css']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==96 and fit['addedVertices']==384
    assert fit['mesh']=='survey-van'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    assert all(v['triangles']==96 and v['washers']==8 and v['marginMm']>1.16 for v in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663995,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (210,306)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['opal']
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==11616 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and sector['pursuits']['pursuitContacts']==2
    assert sector['visits']['visits']==144 and not sector['visits']['wallContacts']
    circuit=sector['circuits']
    assert circuit['routes']==112 and circuit['botLegs']==90 and circuit['doorReturns']==192
    assert circuit['shots']==129056 and circuit['damagingShots']==1512
    assert circuit['protectedStarts']==256 and circuit['shelterReturns']==96
    assert sector['openings']['races']==128 and sector['arrivals']['samples']==31640
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==140
    for place in ('brokenSpan','surveyVan','nearVan','surveyPanels'):
        for engine in ('WebGL','Canvas'):
            trial=checks['stations'][place][engine]
            assert not trial['changedTarget'] and not trial['outside']
            assert trial['overlap']==(3 if place=='surveyVan' and engine=='WebGL' else 0)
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
    assert all(v['visits']==40 and v['choices']==20 and v['wide']==5 and v['sameAsPreview']
               and v['restored'] and not v['browserErrors'] for v in read('live'))
    kiln=read('kiln/comparison')
    assert kiln['server']==release['serverSha256'] and kiln['revision']==release['worlds']['kiln-arcade']
    assert kiln['sha256']==digest(ROOT/'kiln/trials.json.gz')
    controls,trial=[kiln['editions'][tag] for tag in ('original','shallow')]
    assert controls['accepted']+trial['accepted']==1676376
    assert controls['positions']['79']['c7Reply']['firstMm']==-33
    assert controls['positions']['340']['bothCentres']['count']==801
    assert trial['positions']['79']['c7Reply'] is None
    assert trial['positions']['340']['bothCentres'] is None
    walk=read('walk/walk')
    assert walk['revision']==atlas['harbor']['after']
    assert digest(ROOT/'walk/frames.json.gz')==walk['sha256']
    assert walk['choices']==272 and walk['poses']==144 and walk['regular']==32
    for tag,expected in (('prior',2),('test',0)):
        probe=walk['checks'][tag]
        assert probe['held']['touch']==2
        assert all(r['secondFinger']==2 and not r['unwanted'] for r in probe['contacts'])
        assert [r['stale'] for r in probe['interrupt']]==[expected,expected]
    assert len(walk['photos'])==32
    for name,expected in walk['photos'].items():
        assert digest(ROOT/'walk'/name)==expected
    layout=read('layout/report')
    assert layout['styles']['after']==digest(WEB/'yard.css')
    assert sha256(gzip.decompress((ROOT/'layout/samples.json.gz').read_bytes())).hexdigest()==layout['samples']
    crossed=layout['worlds']
    assert crossed['worlds']==24 and crossed['circuits']==20 and crossed['pairs']==610
    assert crossed['controls']==294 and crossed['platform']==316 and crossed['clippedBefore']==82
    assert crossed['overflowAfter']==0 and crossed['hintInset']>29
    for name,expected in layout['files'].items():
        assert digest(ROOT/'layout'/name)==expected
    pocket=read('pocket/comparison')
    assert digest(ROOT/'pocket/trials.json.gz')==pocket['sha256']
    first=pocket['frameHeights'][0]
    assert first['width']==320 and first['trim'][0]-first['original'][0]==50
    for name,pair in pocket['photos'].items():
        for stage,value in pair.items():
            assert digest(ROOT/'pocket'/(stage+'-'+name))==value
    landscape=read('landscape/report')
    assert sha256(landscape['css'].encode()).hexdigest()==landscape['digest']
    assert sum(r['result']['visits']for r in landscape['pairs'])==44
    for pair in landscape['pairs']:
        if pair['result']['size'][0]>700:
            assert pair['result']['journal'][1]==pair['result']['crew'][1]==0
            first,second=pair['postcards']
            assert first==second and first['sha256']==digest(ROOT/'landscape'/first['file'])
        for stage in ('before','trial'):
            for row in pair[stage]['rows']:
                if 'photo'in row:
                    assert digest(ROOT/'landscape'/row['photo'])==row['sha256']
    assert {sample['port'] for sample in read('layout/live')}=={5080,5081}
    for sample in read('layout/live'):
        assert sample['style']==layout['styles']['after'] and not sample['errors']
        assert sample['postcards']==2 and sample['steps']==46
    ribbon=read('ribbon/trial')
    case=WEB/'assets/worlds/cinder-library/bookmark.js'
    assert ribbon['source']==digest(case) and ribbon['revision']==atlas['cinder-library']['after']
    assert len(ribbon['samples'])==36 and sum(bool(row['pixels'])for row in ribbon['samples'].values())==27
    for name,expected in ribbon['files'].items():
        assert digest(ROOT/'ribbon'/name)==expected
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 224 photo pairs, 112 routes and 129,056 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Opal Viaduct washers match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
