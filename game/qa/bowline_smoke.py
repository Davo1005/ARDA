"""Check the Bowline release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/bowline'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='cape-town'
ART='assets/worlds/cape-town/selvedge.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==224
    for key,delta in shots['changes'].items():
        if key.split('-')[1] in ('relay','dock'):
            assert not delta['pixels']
    assert sum(bool(r['pixels'])for r in shots['changes'].values())==184
    story=read('story/tour')
    assert len(story['photos'])==52 and len(story['matches'])==2
    for result in story['matches']:
        assert result['visits']==61 and result['walks']==45 and result['rescue']==42 and result['edges']==20
        assert result['sameRoutes'] and result['raised']==7 and result['restored']
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    assert digest(ROOT/'story/trial-load-320.jpg')==story['trial']
    watch=read('watch/report')
    archive=ROOT/'watch/samples.json.gz'
    assert digest(archive)==watch['samples']
    recordings=json.loads(gzip.decompress(archive.read_bytes()))
    assert len(watch['sizes'])==5
    assert all(set(size['after'].values())=={6} for size in watch['sizes'])
    for stage,rows in recordings.items():
        photos={r['file']:r['digest'] for d in rows for r in d['rows'].values() if 'file' in r}
        assert len(photos)==18
        for name,value in photos.items():
            assert digest(ROOT/'watch'/(stage+'-'+name))==value
    skiff=read('skiff/report')
    assert digest(ROOT/'skiff/samples.json.gz')==skiff['samples']
    assert len(skiff['photos'])==22
    assert skiff['counts']['after']['wanted']==12 and skiff['counts']['before']['wanted']==0
    for name in ('yard.css','client.js'):
        assert digest(WEB/name)==skiff['files']['after'][name]
    for name,value in skiff['photos'].items():
        assert digest(ROOT/'skiff'/name)==value
    colour=read('colour/report')
    assert digest(ROOT/'colour/runs.json.gz')==colour['records']
    assert digest(ROOT/'colour/differences.rgba.gz')==colour['differences']
    assert colour['maskPairs']==1944 and colour['fullOrderMatches']==colour['fullExplicitMatches']==128
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==305 and r['pictures']==610 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Twin sails'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/14-crew-now.webp','yard.css','client.js','frontline-tour.js']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664237,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[['frontline-salvage',n]for n in (604,676)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['spindle']
    fit=sector['sacks']
    assert fit['insetClearanceMm']==6.3 and fit['added']==72 and fit['moved']==150
    motion=sector['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==15936 and motion['samples']==92160 and not motion['positionChanges']
    assert sector['water']['starts']==16 and sector['water']['botLegs']==128
    circuit=sector['circuits']
    assert circuit['routes']==136 and circuit['botLegs']==70 and circuit['doorReturns']==224
    assert circuit['shots']==669696 and circuit['damagingShots']==0
    assert circuit['protectedStarts']==256 and sector['arrivals']['samples']==32007
    assert checks['client']['atlas']['unchanged']==143 and checks['stations']['unchangedRgba']==142
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    stations=checks['stations']
    assert stations['previewZoom']['unchanged']==143
    occupied=[r for r in stations.values()if isinstance(r,dict) and isinstance(r.get('WebGL'),dict)]
    assert len(occupied)==28
    for row in occupied:
        assert not any(row[engine]['changedTarget'] for engine in ('WebGL','Canvas'))
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    for name in ('live','skiff/live','watch/live'):
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        for r in rows:
            if name=='skiff/live':
                assert r['revision']==atlas['saffron-tideworks']['after'] and r['middle']>=44
                assert r['taps']==['loaded','answer','home'] and r['restored']=='kiln-arcade'
            else:
                assert r['revision']==atlas[KEY]['after'] and r['restored'] and not r['browserErrors']
                if name=='live':
                    assert r['visits']==61 and r['walks']==45 and r['rescue']==42 and r['edges']==20
                else:
                    assert set(r['sizes'].values())=={6}
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 305 photo pairs, 136 routes and 669,696 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Spindle Quay match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
