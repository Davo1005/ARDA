"""Check the Dewlace release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/dewlace'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='rain-gardens'
ART='assets/worlds/rain-gardens/rill.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        if name in ('tray','seal'):
            assert not delta['pixels']
        elif stance=='s' and zoom=='1':
            assert delta['strong']>0
    assert sum(bool(change['pixels']) for change in shots['changes'].values())==152
    story=read('story/tour')
    assert len(story['photos'])==30 and len(story['matches'])==2
    for record in story['matches']:
        assert record['visits']==53 and record['wide']==14 and record['restored'] and record['replayed']
        assert record['choices']==24 and record['walks']==36 and record['trayCycles']==2
        assert all(row['changed']>0 and row['pale']>0 and row['drops']==6 for row in record['frames'].values())
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['errors'] and len(run['visits'])==53 and len(run['wide'])==14
            assert run['revision']==atlas[KEY][stage]
            assert run['visits'][0]['camera']['zoom'] and run['visits'][0]['step']=='leaf'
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
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Seed nursery','Rain leaf'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/05-crew-now.webp','assets/sector-atlas/05-front-now.webp']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==208 and fit['addedVertices']==260 and fit['fixedFaces']==538
    assert len(fit['blades'])==26 and fit['states']==['covered','lifted']
    assert all(v['coverage']==.1673 for v in fit['blades'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663767,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (564,772)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    rain=checks['rain']
    motion=rain['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==16742 and motion['samples']==92160 and not motion['positionChanges']
    assert rain['pursuits']['arrived']==16 and not rain['pursuits']['pursuitContacts']
    assert rain['visits']['visits']==80 and not rain['visits']['wallContacts']
    circuit=rain['circuits']
    assert circuit['routes']==112 and circuit['botLegs']==78 and circuit['doors']==160
    assert circuit['shots']==116412 and circuit['damagingShots']==1608
    assert circuit['directedStarts']==256 and not circuit['directHits']
    assert rain['openings']['races']==128 and rain['arrivals']['samples']==38094
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==142
    for place in ('rainLeaf','seedNursery'):
        for engine in ('WebGL','Canvas'):
            trial=checks['stations'][place][engine]
            assert not trial['changedTarget'] and not trial['outside']
            assert trial['overlap']==(31 if (place,engine)==('rainLeaf','WebGL') else 0)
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
    assert all(v['visits']==53 and v['choices']==24 and v['wide']==14 and v['sameAsPreview']
               and v['restored'] and not v['browserErrors'] for v in read('live'))
    kiln=read('kiln/comparison')
    assert kiln['server']==checks['assemblies']['before']
    assert digest(ROOT/'kiln/trials.json.gz')==kiln['sha256']
    assert kiln['revisions'][0]==atlas['kiln-arcade']['after']
    assert kiln['dense']['before']==2456 and kiln['dense']['after']==0
    assert kiln['moving']['changedPositions']==86 and not kiln['moving']['strictGatePassed']
    turn=read('turn/visits')
    assert turn['revision']==atlas['harbor']['after']
    assert digest(ROOT/'turn/fixed-poses.json.gz')==turn['sha256']
    for script,versions in turn['scripts'].items():
        assert digest(WEB/script)==versions[0]
    for mode in ('shipped','trial','adjusted'):
        assert {r['input'] for r in turn[mode]}=={'keyboard','touch'}
        for visit in turn[mode]:
            rows=visit['rows']
            assert rows['origin']==rows['restored']
            assert (abs(rows['north']['heading']-rows['first']['heading'])>.16)==(mode=='trial')
            for step in ('entry','turn','walk'):
                card=rows[step]['postcard']
                assert digest(ROOT/'turn'/card['file'])==card['sha256']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 222 photo pairs, 112 routes and 116,412 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Rain Gardens seedlings match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
