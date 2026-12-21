"""Check the Presswell release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/presswell'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='melbourne'
ART='assets/worlds/melbourne/hand-press.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==224
    for key,delta in shots['changes'].items():
        if key.split('-')[1] in ('relay','tower','embargo','type'):
            assert not delta['pixels']
    assert sum(bool(r['pixels']) for r in shots['changes'].values())==152
    for stage in ('before','after'):
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name in ('jar','story'):
            tour=read(name+'/tour')
            assert len(tour['photos'])==18 and all(m['restored'] for m in tour['matches'])
            for key,hashes in tour['photos'].items():
                assert digest(ROOT/name/(stage+'-'+key))==hashes[stage]
    assert sum(m['visits'] for m in read('story/tour')['matches'])==136
    cropped=read('jar/tour')['matches'][1]['changes']['original1-320']
    assert [c['below'] for c in cropped]==[13,0] and cropped[1]['bottomPx']>=10
    ink=read('ink/report')
    assert len(ink['photos'])==48
    assert ink['counts']['before']['red']==72
    assert ink['counts']['after']==dict(attempts=96,red=96,outer=64,handles=32,returns=8)
    for row in ink['metrics']['after'].values():
        for sample in row.values():
            assert sample['pitch']>=44 and not sample['overflow']
    for folder,files in [('ink',ink['photos']),('coats',read('coats/study')['photos'])]:
        for name,value in files.items():
            assert digest(ROOT/folder/name)==value
    replay=(ROOT/'ink/taps.html').read_text(encoding='utf-8')
    cases=json.loads(replay.split('const shots=',1)[1].split(';',1)[0])
    assert len(cases)==16
    for stage,n in [('before',36),('after',48)]:
        assert sum(ink=='red' for pair in cases.values() for ink in pair[stage]['inks'].values())==n
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==284 and r['pictures']==568 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    plates=read('plates')['views']
    assert [name for name,row in plates.items() if row['raw']['pixels'] or row['old']!=row['new']]==['Last edition']
    assert plates['Last edition']['new']==digest(WEB/'assets/sector-atlas/18-crew-now.webp')


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'yard.css','client.js','assets/sector-atlas/18-crew-now.webp']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=664405,instances=966)
    assert [p[:2] for p in geometry['changedMesh']]==[['frontline-salvage',n] for n in (630,782)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert checks['walkProgress']==98
    sector=checks['ink']
    assert sector['press']['clearanceMm']>=23 and sector['proof']['excludedInPlay']==17
    assert sector['combat']['shots']==115976
    assert sector['arrivals']['samples']==17468 and sector['arrivals']['acceptedShots']==488
    assert sector['circuits']['doorReturns']==320 and sector['circuits']['botTurns']==62
    assert checks['client']['atlas']['unchanged']==143 and checks['stations']['unchangedRgba']==142
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    assert checks['stations']['matchedColour']==dict(WebGL=48,Canvas=48)
    assert checks['assemblies']['after']==release['serverSha256']
    assert len(read('timing')['modes'])==3
    for mode in read('timing')['modes'].values():
        for stage in ('before','after'):
            assert mode['summary']['game'][stage]['finish']['n']==864
    assert digest(ROOT/'timing.json.gz')==read('timing')['blocksSha256']
    for name in ('live','ink/live','jar/live'):
        rows=read(name)
        assert {r['port'] for r in rows}=={5080,5081}
        for r in rows:
            key='marrakesh' if name=='jar/live' else KEY
            assert r['revision']==atlas[key]['after'] and r['restored']
            if name=='ink/live':
                assert r['pitch']>=44 and r['tap']=='red' and r['postcard']
            else:
                assert not r['browserErrors'] and r['sameRouteAsPreview']
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 284 photo pairs and 96 ink selections.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and press match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
