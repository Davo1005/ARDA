"""Check the Hemline release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/hemline'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='cinder-library'
ART='assets/worlds/cinder-library/bookmark.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        if name in ('relay','index') or (name=='stamp' and zoom=='2'):
            assert not delta['pixels']
        else:
            assert delta['pixels']>0
    assert sum(bool(change['pixels']) for change in shots['changes'].values())==152
    story=read('story/tour')
    assert len(story['photos'])==34 and len(story['matches'])==2
    for record in story['matches']:
        assert record['visits']==43 and record['wide']==7 and record['restored'] and record['replayed']
        assert record['choices']==18 and record['walks']==20 and record['survey']==12 and record['guide']==34
        assert all(row['outsideSame'] for row in record['frames'].values())
        assert {k for k,row in record['frames'].items() if row['changed']}=={'manual','manualExpanded','crewWide','crewExpandedWide'}
        assert record['frames']['crewWide']['stitchCentres']==9
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['errors'] and len(run['visits'])==43 and len(run['wide'])==7
            assert run['revision']==atlas[KEY][stage]
            assert run['visits'][0]['camera']['zoom'] and run['visits'][0]['step']=='index'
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
    assert all(r['comparisons']==226 and r['pictures']==452 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Binders’ stamp'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/10-crew-now.webp','yard.css']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==24 and fit['addedVertices']==96
    assert fit['mesh']=='frontline-salvage'
    assert [v['side'] for v in fit['sides']]==[-1,1]
    assert all(v['triangles']==24 and v['stitches']==9 and v['threadMarginMm']>4.5 for v in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664019,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (530,554)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['cinder']
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==51112 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['pursuits']['arrived']==16 and sector['pursuits']['pursuitContacts']==0
    assert sector['visits']['visits']==112 and not sector['visits']['wallContacts']
    circuit=sector['circuits']
    assert circuit['routes']==128 and circuit['patrolTurns']==34 and circuit['doorReturns']==128
    assert circuit['shots']==129056 and circuit['damagingShots']==760
    assert circuit['directedStarts']==256 and not circuit['hits'] and not circuit['clear']
    assert sector['openings']['samples']==21232 and sector['openings']['arrivalFirsts']['races']==128
    assert checks['client']['atlas']['unchanged']==143 and checks['stations']['unchangedRgba']==143
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    for place in ('stamp','centre','step','passing','along'):
        for suffix in ('','2x'):
            for engine in ('WebGL','Canvas'):
                assert not checks['stations'][place+suffix][engine]['changedTarget']
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    assert {r['port'] for r in read('live')}=={5080,5081}
    for r in read('live'):
        assert r['sameAsPreview'] and not r['browserErrors'] and r['revision']==atlas[KEY]['after']
        assert r['visits']==43 and r['restored'] and r['guide']==34
    layout=read('landscape/report')
    assert layout['style']['after']==digest(WEB/'yard.css') and layout['worlds']==24
    assert layout['signs']==876 and layout['overflowBefore']==401 and not layout['overflowAfter']
    assert digest(ROOT/'landscape/samples.json.gz')==layout['samples']
    assert all((ROOT/'landscape'/key).is_file() for key in layout['files'])
    card=read('pocket/report')
    assert card['signs']==107 and card['pairs']==176
    edges=read('pocket/edges')
    assert len(edges)==48 and all(r['style']==layout['style']['after'] for r in edges)
    for r in edges:
        if r['trial']:
            assert not r['overflow'] and r['top']>=r['insets'][0] and r['bottom']>=r['insets'][1]
    for name,value in card['images'].items():
        assert digest(ROOT/'pocket'/name)==value
    for group in ('pocket','landscape'):
        rows=read(group+'/live')
        assert {r['port'] for r in rows}=={5080,5081}
        for row in rows:
            assert not row['errors'] and row['style']==layout['style']['after']
            if group=='pocket':
                assert row['postcard'] and row['frame']>121
            else:
                assert row['postcard']['exactFrame'] and row['steps']==13 and row['compass']=='"↑"'
    trial=read('bearing/report')['matches']
    assert len(trial)==5 and all(r['trial']['send']['centres']==9 for r in trial)
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 226 photo pairs, 128 routes and 129,056 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Cinder Library bookmark match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
