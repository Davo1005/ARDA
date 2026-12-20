"""Pair two static releases across all worlds and replay Salt Archive controls."""
from collections import Counter
from pathlib import Path
import json
import sys

from drawell_survey import verify as check_survey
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
LABELS = {'before': 'Gatefoil', 'after': 'Springseal'}


def read(folder, name):
    return json.loads((folder / (name + '.json')).read_bytes())


def explore(root, stage, revision):
    def load(name):
        return read(root, stage + '-' + name)

    walks = []
    for path in ('walk', 'portrait/walk'):
        walk = load('walk/' + path)
        assert not walk['browserErrors'] and walk['world'] == WORLD
        assert walk['resumedFromFirstStop'] and walk['resumedFromJournal']
        assert walk['reloadedCompleted'] and walk['replayed'] and walk['hiddenAndReopened']
        assert len(walk['stops']) == 5
        walks.append(fields(walk, 'input', 'stops', 'finishClue'))
    assert {w['input'] for w in walks} == {'keyboard', 'touch'}
    panels = {}
    for panel in ('dish-reader', 'paper-drawer'):
        cards = load('panels/' + panel)
        assert len(cards) == 2 and {c['width'] for c in cards} == {320, 1120}
        assert all(c['revision'] == revision and c['scenicReturn'] and c['directOutpostReturn']
                   and c['directTourExit'] and c['muted'] and not c['pageErrors'] for c in cards)
        panels[panel] = [fields(c, 'width', 'postcard', 'directTourExit', 'scenicReturn', 'muted') for c in cards]
    tours = []
    for item in load('tour/brinefold'):
        assert not item['errors'] and len(item['visits']) == 42
        controls = [fields(x, 'step', 'text', 'camera') for x in item['visits']]
        tours.append(dict(width=item['width'], visits=len(controls), cluesAndViewsSha256=digest(controls)))
    assert {r['width'] for r in tours} == {320, 1120}
    check_survey(root / (stage + '-survey'))
    survey, cards = [], []
    for item in load('survey/runs'):
        rows = [fields(x, 'stage', 'slot', 'camera') for x in item['visits']]
        survey.append(dict(**fields(item, 'mode', 'width', 'motion'), visits=len(rows),
                           reached=Counter(x['stage'] for x in rows), controlsSha256=digest(rows)))
        for k in ('postcard', 'orchard'):
            if k in item:
                cards.append(dict(**fields(item, 'mode', 'width', 'motion'), **item[k]))
    assert len(cards) == 6
    return dict(walks=walks, panels=panels, findTheWell=tours, markWell=survey), cards


def native(ledger, editions):
    comparison = read(ledger, 'comparison')
    assert comparison['publications'] == list(editions.values())
    assert comparison['samples'] == 23366 and comparison['splitWindows'] == 109
    assert comparison['oneTickOpenings'] == 6 and len(comparison['changedWhenHeld']) == 4
    prior = None
    for stage, pub in editions.items():
        row = read(ledger, stage + '-salt-returns')
        assert row['revision'] == pub['mapRevision'] and row['serverSha256'] == pub['serverSha256']
        data = fields(row, 'mapSha256', 'archiveSha256', 'protections', 'doorReturns', 'views', 'trips', 'bots')
        if prior is not None:
            assert prior == data
        prior = data
        assert read(ledger, stage + '-salt')['fingerprints'] == comparison['fingerprints']
    assert len(row['trips']) == 4
    for trip in row['trips']:
        assert {r['id'] for r in trip['rooms']} == {'sample-hall', 'imprint-hall', 'core-gallery'}
        assert len(trip['closedShoulders']) == 7 and len(trip['sight']) == 52
    doors = sum(len(r['doors']) for r in row['doorReturns'])
    shelters = sum(len(r['shelterReturns']) for r in row['doorReturns'])
    patrols = {r['team']: len(r['turns']) for r in row['bots']}
    assert (doors, shelters) == (160, 96) and patrols == {'cyan': 49, 'amber': 49}
    return dict(**fields(comparison, 'samples', 'splitWindows', 'oneTickWindows', 'changedWhenHeld', 'fingerprints'),
                doors=doors, shelters=shelters, patrolLegs=patrols, visitsSha256=digest(data),
                circuits=[fields(r, 'team', 'crouch', 'totalTicks', 'totalMetres', 'spawnError') for r in row['trips']])


def world_checks(root, before, after, read):
    """Require matching station poses and actor masks while logging Salt Archive background differences."""
    # Keep the Claywing regression gates, reporting background-only changes on the new shelf.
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
    assert [w for w,(x,y) in revisions.items() if x!=y]==[WORLD]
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
        if world!=WORLD:
            assert a==b
        else:
            changed=[]
            for k in ('crew','cover','machine'):
                old,new=a[k],b[k]
                assert fields(old,'clearance','moved','x','z','yaw','name')==fields(new,'clearance','moved','x','z','yaw','name')
                changed.extend([f'{k}/{i}' for i,(x,y) in enumerate(zip(old['hashes'],new['hashes'],strict=True)) if x!=y])
            assert fields(a['color'],'model','slot','targetTeam','crouching')==fields(b['color'],'model','slot','targetTeam','crouching')
        for x in (a,b):
            assert set(x['color']['frames'])=={'WebGL','Canvas'}
            assert all(len(set(v))==2 for v in x['color']['frames'].values())
    assert changed == ['cover/0', 'machine/0']
    assert shots[0][WORLD]['color']['frames']['Canvas'] == shots[1][WORLD]['color']['frames']['Canvas']
    station=dict(revisions=revisions,actorMasks=720,reference=720,staticRgba=144,matchedStatic=144-len(changed),changedStatic=changed,
                 viewHashes=[digest(v) for v in shots],salt=[fields(v[WORLD],'crew','cover','machine','color') for v in shots])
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
    allowed = {'assets/worlds/salt-archive/' + filename for filename in ('counterfoil.js', 'springseal.js')}
    plate = 'assets/sector-atlas/06-machine-now.webp'
    assert {k.removesuffix('.gz').removesuffix('.br') for k in changes} == allowed | {plate}, changes
    report['client'] = dict(changes=changes, before=digest(old), after=digest(new))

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
            reference = (visits['visits'], runs['runs'])
        else:
            assert reference == (visits['visits'], runs['runs'])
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
    assert tours['before'] == tours['after']
    assert all(r['arrived'] for r in runs['runs'])
    report['motion'] = summarise(visits['visits'])
    report['chase'] = pursuits(runs['runs'])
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
