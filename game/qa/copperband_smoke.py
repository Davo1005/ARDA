"""Check the Copperband release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/copperband'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='salt-archive'
ART='assets/worlds/salt-archive/ledger.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        if name=='bank' or (name=='record' and stance=='c'):
            assert not delta['pixels']
        elif name=='record':
            assert delta['pixels']<=60
        elif stance=='s' and zoom=='1':
            assert delta['strong']>0
    assert sum(bool(change['pixels']) for change in shots['changes'].values())==167
    story=read('story/tour')
    assert len(story['photos'])==30 and len(story['matches'])==2
    for record in story['matches']:
        assert record['visits']==42 and record['wide']==27 and record['restored'] and record['replayed']
        assert record['choices']==20 and record['walks']==25 and record['surveyChoices']==18
        assert all(min(row['bright'])>=3 and not row['outside'] and row['crystal']==12 for row in record['frames'].values())
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['errors'] and len(run['visits'])==42 and len(run['wide'])==27
            assert run['revision']==atlas[KEY][stage]
            assert run['visits'][0]['camera']['zoom'] and run['visits'][0]['step']=='dish'
            samples=[row['samples']for row in run['wide']if 'file'in row.get('samples',{})]
            assert len(samples)==4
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
    assert all(r['comparisons']==222 and r['pictures']==444 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Salt peaks','Missing record'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/06-crew-now.webp','assets/sector-atlas/06-machine-now.webp']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==30 and fit['addedVertices']==198
    assert fit['mesh']=='archive-register-radio'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    assert all(v['triangles']==69 and v['bearings']==[-.86,.24,1.16] for v in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663797,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (156,186)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    archive=checks['archive']
    motion=archive['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==34860 and motion['samples']==92160 and not motion['positionChanges']
    assert archive['pursuits']['arrived']==16 and not archive['pursuits']['pursuitContacts']
    assert archive['visits']['visits']==80 and not archive['visits']['wallContacts']
    circuit=archive['circuits']
    assert circuit['routes']==104 and circuit['botLegs']==98 and circuit['doors']==160
    assert circuit['shots']==124696 and circuit['damagingShots']==896
    assert circuit['directedStarts']==256 and not circuit['directHits']
    assert archive['openings']['races']==128 and archive['arrivals']['samples']==23366
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==141
    for place in ('saltPeaks','fieldRadio'):
        for engine in ('WebGL','Canvas'):
            trial=checks['stations'][place][engine]
            assert not trial['changedTarget'] and not trial['outside']
            assert trial['overlap']==(3 if engine=='WebGL' else 0)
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
    assert all(v['visits']==42 and v['choices']==20 and v['wide']==27 and v['sameAsPreview']
               and v['restored'] and not v['browserErrors'] for v in read('live'))
    kiln=read('kiln/comparison')
    assert kiln['server']==checks['assemblies']['before']
    assert digest(ROOT/'kiln/trials.json.gz')==kiln['sha256']
    assert kiln['revisions'][0]==atlas['kiln-arcade']['after']
    assert kiln['dense']['before']==2456 and kiln['dense']['after']==336
    assert kiln['moving']['changedPositions']==kiln['moving']['newSight']==0
    assert kiln['moving']['screened']==164 and kiln['deck']['unchangedEntries']==128
    assert kiln['extraTrips']==160 and not kiln['changedTrips']
    walk=read('walk/walk')
    assert walk['revision']==atlas['harbor']['after']
    archive=ROOT/'walk/frames.json.gz'
    assert digest(archive)==walk['sha256']
    traces=json.loads(gzip.decompress(archive.read_bytes()))
    for name,value in traces['shipped']['scripts'].items():
        assert digest(WEB/name)==value
    for key in ('shipped','trial'):
        assert {r['input']for r in traces[key]['runs']}=={'keyboard','touch'}
        for r in traces[key]['runs']:
            stats=walk['builds'][key][r['input']]
            assert r['revision']==walk['revision'] and not r['errors']
            assert len(r['frames'])==stats['frameCount']
            assert stats['firstStepMm']==(380 if key=='shipped' else 6.1798)
            for card in r['shots'].values():
                assert digest(ROOT/'walk'/card['file'])==card['sha256']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 222 photo pairs, 104 routes and 124,696 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Salt Archive radio match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
