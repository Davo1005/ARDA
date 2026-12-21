"""Check the Giltbarb release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/giltbarb'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='marrakesh'
ART='assets/worlds/marrakesh/quill.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==224
    for key,delta in shots['changes'].items():
        if key.split('-')[1] in ('seal','cloth','lens','meter','copy'):
            assert not delta['pixels']
    assert sum(bool(r['pixels'])for r in shots['changes'].values())==140
    story=read('story/tour')
    assert len(story['photos'])==38 and len(story['matches'])==2
    for result in story['matches']:
        assert result['visits']==18 and result['walks']==5 and result['turns']==13 and result['survey']==11
        assert result['sameRoutes'] and result['restored']
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
        for build in story['builds'][stage]:
            assert len(build['cards'])==(10 if build['width']==320 else 3)
            for card in build['cards'].values():
                assert card['exactFrame'] and digest(ROOT/'story'/(stage+'-'+card['file']))==card['sha256']
    for view in ('original','match'):
        samples=story['notch']['after'][view]
        assert samples['upperMean']==samples['lowerMean']==226 and samples['centreMean']<25
    skiff=read('skiff/report')
    assert digest(ROOT/'skiff/samples.json.gz')==skiff['samples']
    assert len(skiff['photos'])==60
    assert [skiff['counts'][k]['wanted'] for k in ('before','after')]==[32,80]
    totals=skiff['counts']['after']
    assert totals['visits']==40 and totals['picks']==280 and totals['overflow']==0
    assert totals['journal']==168 and totals['journalMargin']>=22
    for name in ('yard.css','client.js','frontline-tour.js'):
        assert digest(WEB/name)==skiff['files']['after'][name]
    for name,value in skiff['photos'].items():
        assert digest(ROOT/'skiff'/name)==value
    notch=read('notch/test')
    assert notch['script']==digest(WEB/ART) and len(notch['photos'])==16
    assert notch['controls']==16 and notch['repeated']==24 and len(notch['pairs'])==8
    for name,expected in notch['photos'].items():
        assert digest(ROOT/'notch'/name)==expected
    for pair in notch['pairs'].values():
        assert pair['after']['strong']>pair['before']['strong']
    guide=read('notch/viewer')
    assert guide['sha256']==digest(ROOT/'notch/index.html')
    assert {row['input'] for row in guide['outcomes'] if not row['errors']}=={'touch','keyboard','mouse'}
    normal=read('ink/taps')
    expanded=read('ink/expanded')
    assert len(normal)==len(expanded)==4
    trials=normal+expanded
    assert [sum(t['result']=='red' for t in row['trials']) for row in trials]==[8,12,4,4,8,12,12,12]
    for row in trials:
        assert row['revision']==atlas['melbourne']['after'] and len(row['trials'])==12 and row['restored']
        assert not row['errors'] and all(t['result']=='red' for t in row['trials'] if t['dx']==0)
        for name,value in row['photos'].items():
            assert digest(ROOT/'ink'/name)==value
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==292 and r['pictures']==584 for r in viewer['results'])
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
    files=[ART,'yard.css']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664253,instances=966)
    assert [p[:2] for p in geometry['changedMesh']]==[['frontline-screen-0',n] for n in (1351,1367)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['dyer']
    token=sector['jar']['after']
    assert token['faces']==63 and token['vertices']==253 and token['edgeMarginMm']>1.8
    assert 0<token['minGapMm']<=token['maxGapMm']<3
    assert sector['movingSight']['samples']==92160 and sector['movingSight']['unchangedVisible']==7938
    assert sector['pursuits']['arrived']==16 and sector['pursuits']['pursuitContacts']==1
    assert sector['combat']['shots']==124696 and sector['combat']['damagingShots']==1424
    assert not sector['combat']['newDamage']
    assert sector['arrivals']['samples']==28402 and sector['arrivals']['acceptedShots']==7808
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
                assert r['visits']==18 and r['walks']==5 and r['sameRouteAsPreview']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 292 photo pairs, 26 postcards and 96 ink selections.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and jar match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
