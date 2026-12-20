"""Verify the Wickflash feedback change against both published clients and servers."""
from pathlib import Path
import json
import sys

from springseal_checks import explore, native, read
from frontline_render_check import write
from detent_checks import RIVALS
from drawell_regression import package
from hashlib import sha256
from imprint_checks import active_rooms
from moonwake_regression import SUITES
from punchmark_checks import modules
from moonwake_regression import digest, fields
from rimshift_checks import summarise as pursuits
from wheeltrack_checks import manifest, summarise


WORLD = 'salt-archive'
LABELS = {'before':'Larkstamp','after':'Wickflash'}
ARCHIVED = {
    'depot', 'observatory', 'harbor', 'kiln-arcade', 'rain-gardens', 'salt-archive',
    'tideglass-works', 'reedline-conservatory', 'opal-viaduct', 'cinder-library',
    'saffron-tideworks', 'cloudbell-conservatory', 'kestrel-cableway',
}


def rose_walk(root, stage):
    controls = []
    for suffix, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
        row = read(root, f'{stage}-rose/{suffix}')
        assert row['world']=='yerevan' and row['input']==device and not row['browserErrors']
        assert all(row[key] for key in ('hiddenAndReopened','resumedFromFirstStop','reloadedCompleted','replayed'))
        assert len(row['stops'])==3 and row['scenicDetours'][0]['turnedOnReturn']
        controls.append(fields(row,'input','stops','finishClue'))
    return controls


def world_checks(root, before, after, read):
    """Check play in 24 rooms, route choices and visible station samples."""
    nav={}
    rooms={}
    files={}
    for stage, folder in [('before',before),('after',after)]:
        data=read(stage+'-nav')
        stations=nav[stage]={r['world']:r for r in data['results']}
        assert len(stations)==24 and set(stations)=={r['world'] for r in data['liveRooms']} and not data['errors']
        assert all(r['reachableCover'] and r['stalledRouteReplans'] and r['alternateLaneCells']
                   and r['deckTraces']==4 for r in stations.values())
        assert len(data['pulseGeometry'])==22 and data['pulseGeometry']==read('before-nav')['pulseGeometry']
        rooms[stage]=active_rooms(data)
        stamp={'serverSha256':sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest()}
        files[stage]=dict(**package(folder,stamp),**stamp)
    assert all(files['before'][k]==files['after'][k] for k in ('layoutSha256','mapManifestSha256'))
    assert [fields(r,'world','mode','botCount') for r in rooms['before']]==[
        fields(r,'world','mode','botCount') for r in rooms['after']]
    worlds=nav['before'].keys()
    assert worlds==nav['after'].keys()
    def equal(key):
        a,b=(read(stage+'-'+key) for stage in nav)
        assert a==b,key
        return b
    visits={w:nav['after'][w]['visits'] for w in worlds}
    for w,t in visits.items():
        assert t==nav['before'][w]['visits'] and all(v['arrived'] for v in t)
        assert {v['team'] for v in t}=={'cyan','amber'} and len({(v['team'],v['slot']) for v in t})==16
    assert sum(map(len,visits.values()))==2368
    revisions={w:[stage[w]['geometryRevision'] for stage in nav.values()] for w in worlds}
    # ArenaVersion.ComputeMapRevision uses fixed historical inputs for these 13 arenas.
    # Other arenas hash the published arena.js. The root feedback module is outside this manifest.
    changed_keys={w for w,(x,y) in revisions.items() if x!=y}
    arena_changed=(before/'wwwroot/arena.js').read_bytes()!=(after/'wwwroot/arena.js').read_bytes()
    assert len(ARCHIVED)==13 and ARCHIVED < set(worlds)
    assert arena_changed and changed_keys == set(worlds)-ARCHIVED, changed_keys
    races={}
    for suite in SUITES:
        pair=read('after-'+suite)
        assert pair['baseline']==read('before-'+suite)['baseline']
        for stage,side in zip(nav,['baseline','candidate']):
            assert pair[side]['serverSha256']==files[stage]['serverSha256']
        assert pair['candidateBotGameplay']['navReportSha256']==sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for a,b in zip(pair['baseline']['sectors'],pair['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
            assert [a['mapRevision'],b['mapRevision']] in revisions.values()
            row=dict(**fields(a['summary'],'races','cyanFirstEntries','amberFirstEntries','tiedEntries'),
                     fingerprint=digest(fields(a,'name','summary','sides','legs')))
            assert races.setdefault(a['name'],row)==row
    assert len(races)==24 and sum(s['races'] for s in races.values())==3072
    paths=read('paths')
    route=equal('routes')
    assert len(route['worlds'])==24 and sum(w['coverCount'] for w in route['worlds'])==150
    assert all([t['spawnSlots'] for t in w['teams']]==[8,8] for w in route['worlds'])
    assert len(read('balance'))==24 and all(r['baseLines']==r['sectorLines'] for r in read('balance'))
    assert len(paths)==286 and sum(p['matchingFrames'] for p in paths)==196788
    for k in ('exit','walks'):
        assert (root/f'before-{k}.txt').read_bytes()==(root/f'after-{k}.txt').read_bytes()
    txt=(root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in txt.decode('utf-16' if txt.startswith(bytes([255,254])) else 'utf-8-sig')
    assert len(equal('direct'))==24
    audio={stage:read(stage+'-audio') for stage in nav}
    for a in audio.values():
        assert a['defaults']==dict(bed=False,steps=False) and a['persisted'] and a['mutedMixStops']
        assert a['stepsOnlyHasNoBedSources'] and not a['hiddenOnNavigation']['sources'] and not a['pageErrors']
        assert a['waitingRoom']['roomAfterClosingExplore']=='silent'
    static=read('static')['sectors']
    lights=read('lighting')['worlds']
    assert len(static)==len(lights)==24 and not any(r['differences'] for r in static)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])
    shots=[read(stage+'-views') for stage in nav]
    assert shots[0].keys()==shots[1].keys()==worlds
    for world in worlds:
        a,b=[v[world] for v in shots]
        assert [a['revision'],b['revision']]==revisions[world]
        assert all(a[k]==b[k] for k in ('actor','rigs'))
        for k in ('cover','crew','machine'):
            assert b[k]['clearance']>.45 and b[k]['moved']>=.75 and len(b[k]['hashes'])==2
        for rig,choice in zip(b['rigs'],RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==choice
            assert len(rig['samples'])==6 and all(s['visible']>0 for s in rig['samples'])
        assert {k:v for k,v in a.items() if k!='revision'}=={k:v for k,v in b.items() if k!='revision'}, world
        assert set(a['color']['frames'])=={'WebGL','Canvas'}
        assert all(len(set(v))==2 for v in a['color']['frames'].values())
    station=dict(revisions=revisions,actorMasks=720,reference=720,staticRgba=144,matchedStatic=144,
                 changedStatic=[],viewHashes=[digest(v) for v in shots],
                 archivedArenaInput=sorted(ARCHIVED),currentArenaInput=sorted(changed_keys))
    return dict(worlds=24,starts=384,cover=150,visits=2368,races=races,files=files,liveRooms=rooms,
                coverChecks=data['pulseGeometry'],routesSha256=digest(route),visitsSha256=digest(visits),
                guidedWalks=22,stops=76,guidedFrames=9002,directedPaths=286,pairedFrames=196788,
                storyExits=24,stations=station,audio=audio,walkModulesSha256=modules(before,after),
                floorChecks=sum(v['floorSamples'] for v in static),staticFrames=sum(v['frames'] for v in static),
                lightingHeadings=sum(len(r['headings']) for r in lights))


def verify(root, ledger, before, after):
    def load(key):
        return read(root, key)

    report = world_checks(root, before, after, load)
    old, new = manifest(before), manifest(after)
    changes = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
    required = {'arena.js','loadout-view.js','long-emitter-view.js','long-emitter-feedback.js'}
    assert set(changes)=={f+ext for f in required for ext in ('','.gz','.br')}, changes
    assert report['files']['before']['plateManifestSha256']==report['files']['after']['plateManifestSha256']
    report['client'] = dict(changes=changes, before=digest(old), after=digest(new), changedPhotos=[],
                            modules={key:[old.get(key),new[key]] for key in sorted(required)})
    archive = Path(__file__).resolve().parents[1]/'verification/arda-worlds/larkstamp/checks'
    reference = read(archive, 'regression')
    assert report['client']['before'] == reference['client']['after']
    assert report['stations']['viewHashes'][0]==reference['stations']['viewHashes'][1]
    assert report['files']['before']==reference['files']['after']
    assert report['routesSha256'] == reference['routesSha256']
    assert report['visitsSha256'] == reference['visitsSha256']
    assert all(row[0] == reference['stations']['revisions'][world][1]
               for world, row in report['stations']['revisions'].items())
    report['baselineReportSha256'] = sha256((archive/'regression.json').read_bytes()).hexdigest()
    progress = load('progress')
    checks = progress['checkpoints']
    assert len(checks) == 22 and progress['total'] == sum(len(r['states']) for r in checks.values()) == 98
    assert all(r['states'][-1]['verb'] == 'Repeat' for r in checks.values())
    report['progress'] = dict(keys=len(checks), states=progress['total'], sha256=digest(checks),
                              salt=checks[WORLD], counts={world:len(row['states']) for world,row in checks.items()})

    revisions = report['stations']['revisions'][WORLD]
    editions, rooms, tours, cards = {}, {}, {}, {}
    damage = load('damage')
    assert damage['comparison']['passed']
    assert damage['before']['fixtures'] == damage['after']['fixtures']
    assert damage['before']['damage'] == damage['after']['damage']
    for stage, revision in zip(LABELS, revisions, strict=True):
        server = report['files'][stage]['serverSha256']
        editions[stage] = dict(release=LABELS[stage], mapRevision=revision, serverSha256=server)
        visits = load(stage + '-motion')
        runs = load(stage + '-chase')
        assert visits['assembly'] == runs['assembly'] == server
        if stage == 'before':
            motion_baseline = (visits['visits'], runs['runs'])
        else:
            assert motion_baseline == (visits['visits'], runs['runs'])
        battles = load(stage + '-rooms')
        assert battles['serverSha256'] == server and len(battles['observations']) == 4
        rooms[stage] = []
        for row in battles['observations']:
            assert row['MapRevision'] == revision and row['deviceUsers'] and row['botToBotImpacts']
            assert row['elapsedSeconds'] >= 90 and row['snapshots'] > 0
            rooms[stage].append(fields(row, 'mode', 'sample', 'elapsedSeconds', 'snapshots',
                                       'deviceUsers', 'botToBotImpacts', 'firstObservedSeconds'))
        assert damage[stage]['acceptedShots'] == 124696
        assert revision == damage[stage]['mapRevision'] and server == damage[stage]['serverSha256']
        tours[stage], cards[stage] = explore(root, stage, revision)
    assert tours['before'] == tours['after'] == read(archive.parents[1]/'threadwell/checks','regression')['salt']['controls']
    rose=rose_walk(root,'before')
    assert rose == rose_walk(root,'after')
    assert rose == [fields(r,'input','stops','finishClue') for r in reference['tours']['after']['walk']]
    report['rosevault']=dict(walk=rose,progress=checks['yerevan'])
    assert all(r['arrived'] for r in runs['runs'])
    report['motion'] = summarise(visits['visits'])
    report['chase'] = pursuits(runs['runs'])
    assert report['motion']==reference['motion'] and report['chase']==reference['chase']
    sight = load('sight')
    assert [sight['priorRevision'], sight['revision']] == revisions and sight['samples'] == 92160
    assert sight['serverSha256'] == editions['after']['serverSha256']
    assert not any(sight[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    fixtures = damage['after']['fixtures']
    attempts = {f['fixture']: f['acceptedShots'] for f in fixtures}
    assert attempts == dict(uniformWayfinder=55808, uniformFitter=55808, mixedDrawer=11772, isolatedPair=1308)
    assert all(not f['interveningHits'] for f in fixtures)
    assert all(not f['damagingShots'] for f in fixtures if f['fixture'] in ('mixedDrawer', 'isolatedPair'))
    report['salt'] = dict(editions=editions, sight=sight, routes=native(ledger, editions),
                          rooms=rooms, controls=tours['after'], postcards=cards,
                          damageSha256=digest(damage['after']['damage']),
                          shots=[fields(f, 'fixture', 'acceptedShots', 'damagingShots', 'interveningHits')
                                 for f in fixtures])
    return report


if __name__ == '__main__':
    scratch, ledger_path, old_path, new_path = (Path(arg).resolve() for arg in sys.argv[1:])
    result = verify(scratch, ledger_path, old_path, new_path)
    folder = scratch / 'verified'
    folder.mkdir(exist_ok=True)
    write(folder / 'regression.json', result)
    print('24 worlds passed, Salt Archive controls', result['salt']['shots'])
