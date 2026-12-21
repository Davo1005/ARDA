"""Check the Brineglass release and optional running server using Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/brineglass'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
KEY='harbor'
ART='assets/worlds/harbor/drawdown.js'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures(atlas):
    shots=read('views/comparison')
    assert len(shots['changes'])==192
    for key,delta in shots['changes'].items():
        mode,name,stance,zoom=key.split('-')
        same=name in ('bank','locker') or (zoom=='2' and (name=='tug' or (name=='rear' and stance=='c')))
        assert bool(delta['pixels'])!=same
    story=read('story/tour')
    assert len(story['photos'])==28 and len(story['matches'])==2
    for stage in ('before','after'):
        for run in story['builds'][stage]:
            assert not run['sand']['errors'] and len(run['sand']['stops'])==5
            assert not run['flag']['errors'] and len(run['flag']['visits'])==19
            assert len(run['wide'])==2 and not any(r['camera']['zoom'] for r in run['wide'])
            stages=[r['stage'] for r in run['flag']['visits']]
            assert stages.count('clear')==2 and stages.count('hook')==2 and stages.count('divert')==2
        assert shots[stage]['revision']==atlas[KEY][stage]
        assert shots[stage]['photos'].keys()==shots['changes'].keys()
        for key,value in shots[stage]['photos'].items():
            assert digest(ROOT/'views'/(stage+'-'+key+'.webp'))==value
        for name,pair in story['photos'].items():
            assert digest(ROOT/'story'/(stage+'-'+name))==pair[stage]
    frames=read('framing/comparison')
    assert len(frames['rows'])==8 and frames['summary']['wide']['all']==16
    assert frames['summary']['close']['gauge']==0 and frames['summary']['trial']['all']==16
    for row in frames['rows']:
        for shot in [*row['player'].values(),*row['trial'].values()]:
            assert shot['parts']['paint']['vertices']==120
            if 'file' in shot:
                assert digest(ROOT/'framing'/shot['file'])==shot['sha256']
    viewer=read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    assert all(r['comparisons']==220 and r['pictures']==440 for r in viewer['results'])
    for name,expected in viewer['files'].items():
        assert digest(ROOT/name)==expected
    cards=[v for row in atlas.values() for p in row['poses'] for v in p['photos'].values()]
    assert len(cards)==144
    for card in cards:
        assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert {k for k,v in read('plates')['views'].items() if v['raw']['pixels']}=={'Water tug','Water point'}


def verify():
    release=read('release')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24
    assert release['worlds']=={k:v['after']for k,v in atlas.items()}
    assert release['changedWorlds']==release['artWorlds']==[k for k,v in atlas.items()if v['before']!=v['after']]==[KEY]
    files=[ART,'assets/sector-atlas/03-crew-now.webp','assets/sector-atlas/03-front-now.webp']
    assert release['changedFiles']==read('portable')['changed']=={p:digest(WEB/p)for p in files}
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    fit=read('fit')
    assert fit['hashes']['after']==digest(WEB/ART)
    assert fit['addedFaces']==54 and fit['addedVertices']==240
    assert all(p['faces']==27 and p['tickGapMm']==13 and p['belowNeedleMm']==2 for p in fit['sides'])
    checks=read('checks/regression')
    geometry=checks['geometry']
    assert set(geometry['unchanged'])==set(atlas)-{KEY}
    assert geometry['totals']==dict(meshes=814,faces=663541,instances=966)
    assert [v[:2]for v in geometry['changedMesh']]==[[fit['mesh'],n]for n in (646,700)]
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    pier=checks['breakwater']
    motion=pier['movingSight']
    assert motion['revision']==atlas[KEY]['after'] and motion['priorRevision']==atlas[KEY]['before']
    assert motion['unchangedVisible']==40040 and motion['samples']==92160 and not motion['positionChanges']
    assert pier['pursuits']['arrived']==16 and not pier['pursuits']['pursuitContacts']
    assert pier['visits']['visits']==64 and not pier['visits']['wallContacts']
    circuits=pier['circuits']
    assert circuits['routes']==120 and circuits['botLegs']==42 and circuits['shelterWalks']==8
    assert circuits['shots']==120336 and circuits['damagingShots']==2040
    assert pier['openings']['races']==128 and pier['openings']['tiedEntries']==2
    assert checks['client']['atlas']['unchanged']==142 and checks['stations']['unchangedRgba']==143
    for place in ('waterTug','waterPoint'):
        for engine in ('WebGL','Canvas'):
            trial=checks['stations'][place][engine]
            assert not trial['changedTarget'] and not trial['outside']
            assert trial['overlap']==(3 if (place,engine)==('waterPoint','WebGL') else 0)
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
    assert all(v['visits']==19 and v['timers']==5 and v['wide']==2 and v['sameAsPreview']
               and v['restored'] and not v['browserErrors'] for v in read('live'))
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    edges=read('edges/comparison')
    assert edges['private'] and edges['studySource']==digest(GAME/'qa/brineglass_edges.js')
    assert edges['builds']['before']['server']==checks['assemblies']['before']
    assert edges['visits']['hits']==192 and edges['visits']['blocked']==240 and edges['visits']['closed']==54
    assert edges['coverage']['clear']['visible']==1536 and edges['coverage']['all']['hidden']==152
    assert edges['oblique']['after']['lines']==63624 and not edges['oblique']['after']['empty']
    salt=read('salt/comparison')
    assert salt['server']==checks['assemblies']['before'] and salt['mapRevision']==release['worlds']['salt-archive']
    release_trial=salt['focus']['release1170']['rules']['progress']
    assert release_trial['release']==353 and release_trial['gap']>.9 and not release_trial['withinMs']
    for order in ('a1First','allyFirst'):
        near=salt[order]['matched']['progress']
        assert near['finishes']==205 and not near['misses'] and not near['noBrakeClose']
        wide=salt[order]['wide']
        assert wide['progress']['active']==302 and wide['progress']['noBrakeClose']==33
        assert wide['entry']['noBrakeClose']==4 and wide['entry']['plans']==10
    pictures(atlas)
    print('Verified 24 worlds, 144 atlas images, 220 photo pairs, 120 routes and 120,336 shots.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    for name,expected in release['changedFiles'].items():
        assert sha256(fetch(name)).hexdigest()==expected,name
    print('Running catalog and Breakwater gauge match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
