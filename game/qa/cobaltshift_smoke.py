"""Check the Cobaltshift release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/cobaltshift'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='kiln-arcade'
ART='assets/worlds/kiln-arcade/foundry.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        if name in ('queue','arm'):
            assert not delta['pixels']
        elif stance=='s' and zoom=='1':
            assert delta['strong']>0
    assert sum(bool(change['pixels']) for change in shots['changes'].values())==108
    story=read('story/tour')
    assert len(story['photos'])==30 and len(story['matches'])==2
    for record in story['matches']:
        assert record['visits']==28 and record['wide']==7 and record['restored'] and record['replayed']
        assert record['mistakes']==record['retries']==3 and record['exited']
        assert record['previous']['diamonds']['default']==0
        assert all(n==6 for n in record['centres']['diamonds'].values())
        assert all(n==2 for n in record['centres']['ties'].values())
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['errors'] and len(run['visits'])==28 and len(run['wide'])==7
            first=run['visits'][0]['camera']
            assert first['zoom'] and first['crouch']==(stage=='before')
            assert first['y']==(.31 if stage=='after' else 0)
            assert run['revision']==atlas[KEY][stage]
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
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Night furnaces'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/04-crew-now.webp','frontline-tour.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==18 and fit['addedVertices']==96
    assert all(p['faces']==9 and p['counts']==[1,2,3] and p['gapMm']==10 for p in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663559,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (428,446)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98 and checks['client']['detailHeightM']==.31
    kiln=checks['kiln']
    motion=kiln['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==14096 and motion['samples']==92160 and not motion['positionChanges']
    assert kiln['pursuits']['arrived']==16 and not kiln['pursuits']['pursuitContacts']
    assert kiln['visits']['visits']==96 and not kiln['visits']['wallContacts']
    circuit=kiln['circuits']
    assert circuit['routes']==136 and circuit['botLegs']==82 and circuit['doors']==160
    assert circuit['shots']==137776 and circuit['damagingShots']==760
    assert circuit['directedStarts']==256 and not circuit['directHits']
    assert set(circuit['openingPairs'])=={'a1>c8','a5>c6','a6>c7','a7>c6','a8>c8'}
    assert kiln['openings']['races']==128 and kiln['arrivals']['samples']==39569
    assert checks['client']['atlas']['unchanged']==143 and checks['stations']['unchangedRgba']==143
    for place in ('furnaces','aidStation'):
        for engine in ('WebGL','Canvas'):
            trial=checks['stations'][place][engine]
            assert not trial['changedTarget'] and not trial['outside']
            assert trial['overlap']==(16 if (place,engine)==('furnaces','WebGL') else 0)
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
    assert all(v['visits']==28 and v['mistakes']==3 and v['wide']==7 and v['sameAsPreview']
               and v['restored'] and not v['browserErrors'] for v in read('live'))
    lens=read('lens/comparison')
    assert len(lens)==8
    for screen in lens:
        assert screen['revision']==atlas[KEY]['after']
        assert len(screen['states'])==4
        for name,shot in screen['states'].items():
            assert shot['pose']['y']==(0 if name=='wide' else .31)
            assert all(p['margin']>=15 and not p['overlap'] for p in shot['parts'].values())
            if 'sha256' in shot:
                assert digest(ROOT/'lens'/f"{screen['screen'][0]}-{name}.jpg")==shot['sha256']
    other=read('framing/comparison')
    assert other['mapRevision']==atlas['harbor']['after']
    assert other['storyViews']==144 and other['regularControls']==32 and other['minimumMargin']>=2
    assert digest(ROOT/'framing/visits.json.gz')==other['sha256']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 222 photo pairs, 136 routes and 137,776 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Kiln Arcade tags and story camera match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
