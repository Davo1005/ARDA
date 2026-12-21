"""Check the Slingpost release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/slingpost'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='lisbon'
ART='assets/worlds/lisbon/handline.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==224
    for key,delta in shots['changes'].items():
        if key.split('-')[1] in ('idle','pack','steps'):
            assert not delta['pixels']
    assert sum(bool(r['pixels'])for r in shots['changes'].values())==176
    story=read('story/tour')
    assert len(story['photos'])==36 and len(story['matches'])==2
    for result in story['matches']:
        assert result['visits']==27 and result['walks']==7 and result['moving']==result['reduced']==8
        assert result['sameRoutes'] and result['interrupted']==3 and result['restored']
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
        for build in story['builds'][stage]:
            assert len(build['cards'])==(4 if build['width']==320 else 2)
            for card in build['cards']:
                assert card['exactFrame'] and digest(ROOT/'story'/(stage+'-'+card['file']))==card['sha256']
    cards=[story['cardChanges'][name+'-320.png'] for name in ('hook','half','top','sent')]
    assert [card['redPixels'] for card in cards]==[22,22,24,0]
    assert [card['redBounds'][1] for card in cards[:3]]==[113,86,59]
    skiff=read('skiff/report')
    assert digest(ROOT/'skiff/samples.json.gz')==skiff['samples']
    assert len(skiff['photos'])==26
    assert [skiff['counts'][k]['wanted'] for k in ('before','after')]==[4,16]
    assert skiff['counts']['after']==dict(visits=24,views=360,picks=168,outside=72,attempts=16,wanted=16,scrolled=0)
    assert len(skiff['stress']['after'])==8
    assert all(row['middle']>=44 and row['result']==['loaded',1] for row in skiff['stress']['after'])
    for name in ('yard.css','client.js','frontline-tour.js'):
        assert digest(WEB/name)==skiff['files']['after'][name]
    for name,value in skiff['photos'].items():
        assert digest(ROOT/'skiff'/name)==value
    film=read('rope/film')
    assert film['revision']==atlas[KEY]['after'] and len(film['photos'])==42
    series=[film['photos'][str(i)+'.webp']['bounds'][1] for i in range(41)]
    assert all(a>b for a,b in zip(series,series[1:])) and not film['photos']['sent.webp']['red']
    for name,row in film['photos'].items():
        assert digest(ROOT/'rope'/name)==row['sha256']
    motion=read('rope/motion')
    assert motion['sha256']==digest(WEB/ART) and motion['samples']==324 and motion['reversals']==316
    reel=read('rope/viewer')
    assert len(reel['results'])==4 and all(not r['errors'] for r in reel['results'])
    for name,expected in reel['files'].items():
        assert digest(ROOT/'rope'/name)==expected
    notch=read('notch/test')
    assert notch['revision']==atlas['marrakesh']['after'] and len(notch['photos'])==64
    assert len(notch['walks'])==2 and all(len(w['visits'])==18 and not w['errors'] for w in notch['walks'])
    assert notch['script']==digest(WEB/'assets/worlds/marrakesh/quill.js')
    assert [notch['pairs']['original-smooth-288-'+zoom]['strong'] for zoom in ('1','2')]==[11,42]
    assert all(not row['pixels'] for key,row in notch['pairs'].items() if key.startswith('copy-'))
    for name,expected in notch['photos'].items():
        assert digest(ROOT/'notch'/name)==expected
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==273 and r['pictures']==546 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert all(row['old']==row['new']==row['saved'] and not row['raw']['pixels'] for row in read('plates')['views'].values())


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/worlds/lisbon/scene.js','yard.css','client.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)
    assert geometry['totals']==dict(meshes=814,faces=664237,instances=966)
    assert not geometry['changedMesh']
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['cerulean']
    clinic=sector['clinic']
    assert clinic['matchedMasks']==42 and clinic['matchedMatchFrames']==28
    assert [clinic['inspections'][k]['faces']for k in ('bare','low','half','top','delivered')]==[0,253,253,253,127]
    assert sector['moving']['samples']==92160 and sector['moving']['unchangedVisible']==47222
    assert sector['pursuits']['arrived']==16 and not sector['pursuits']['pursuitContacts']
    assert sector['combat']['shots']==137776 and not sector['combat']['newDamage']
    assert sector['arrivals']['samples']==27519 and sector['arrivals']['acceptedShots']==7808
    assert checks['client']['atlas']['unchanged']==checks['stations']['unchangedRgba']==144
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    assert checks['stations']['matchedColour']==dict(WebGL=48,Canvas=48)
    assert checks['assemblies']['after']==release['serverSha256']
    assert len(read('timing')['modes'])==3
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    assert digest(ROOT/'timing.json.gz')==read('timing')['blocksSha256']
    for name in ('live','skiff/live'):
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        for r in rows:
            if name=='skiff/live':
                assert r['revision']==atlas['saffron-tideworks']['after'] and min(r['middle'])>=44
                assert r['taps']==['loaded','answer','home'] and r['restored']=='kiln-arcade'
            else:
                assert r['revision']==atlas[KEY]['after'] and r['restored'] and not r['browserErrors']
                assert r['visits']==27 and r['walks']==7 and r['sameRouteAsPreview'] and r['sameRedSeal']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 273 photo pairs, 12 postcards and 42 pulley images.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Cerulean Lift match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
