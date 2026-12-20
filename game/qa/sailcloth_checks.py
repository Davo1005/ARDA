"""Paired Spindle Quay checks on two published ARDA builds."""
from hashlib import sha256
import json
import math
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from fanlight_checks import paired
from frontline_render_check import write
from moonwake_regression import digest, fields
from rimshift_checks import summarise as pursuit
from station_walk_check import WALKS
from wheeltrack_checks import manifest, summarise

WORLD = 'cape-town'
BOTH = ('before', 'after')


def walk(read):
    saved = ('hiddenAndReopened', 'resumedFromFirstStop', 'reloadedCompleted', 'replayed',
             'resumedFromJournal', 'restoredLegacyYerevanCheckpoint')
    devices = {}
    for layout, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
        for stage in BOTH:
            r = read(f'{stage}-walk/{layout}')
            assert r['world'] == WORLD and r['input'] == device and not r['browserErrors']
            assert all(r[k] for k in saved)
            assert r['stops'] == [name for name, stop in WALKS[WORLD]['stops']]
            stable = fields(r, 'input', 'stops', 'finishClue', *saved)
            record = devices.setdefault(device, dict(route=stable))
            assert record['route'] == stable
            feet = r['feet']
            distances = [math.dist((x,z), stop) for (x,_,z), (_,stop)
                         in zip(feet, WALKS[WORLD]['stops'], strict=True)]
            assert max(distances) < 1.7 and [row[1] for row in feet] == [0,1.6,0]
            detour, = r['scenicDetours']
            assert detour['turnedOnReturn'] and detour['feet'] == r['loftReturnFromTokyo']
            assert math.dist(detour['feet'], feet[1]) < .001
            record[stage] = dict(feet=feet, distancesMetres=distances, restoredLoft=detour)
    return devices


def tours(read):
    tested = {}
    for suffix, count, distinct, edges in [('water/tidemark',61,16,None),
            ('receiver/breakline',42,10,20), ('hall/hall',34,8,16)]:
        left, right = [read(stage + '-' + suffix) for stage in BOTH]
        assert left == right, suffix
        layouts = []
        assert {r['width'] for r in left} == {320,1120}
        for r in left:
            v = r['visits']
            assert not r['errors'] and len(v) == count and r.get('edges') == edges
            assert (r['width'] == 320) == r['touchEmulation']
            steps = sorted({row['step'] for row in v})
            assert len(steps) == distinct and min(row['sceneHeight'] for row in v) >= 120
            probes = [row['walk'] for row in v if 'walk' in row]
            clearance = min(p['clearance'] for p in probes)
            assert clearance > .45 and min(p['metres'] for p in probes) > .2
            layouts.append(dict(width=r['width'], touch=r['touchEmulation'], visits=count,
                steps=steps, choices=edges, groundProbes=len(probes), minClearanceM=clearance,
                transcriptSha256=digest(v)))
        tested[suffix.split('/')[-1]] = layouts
    return tested


def panels(read, revisions):
    tested = {}
    for name, key in [('sail-patches','Crew'), ('crane-sling','Machine')]:
        runs = [read(f'{s}-panels/{name}') for s in BOTH]
        assert {r['width'] for r in runs[0]} == {320,1120}
        tested[name] = []
        for a,b in zip(*runs,strict=True):
            assert [a.pop('revision'),b.pop('revision')] == revisions
            # W or touch is released after the first observed movement over 18 cm.
            # Exact panel returns are asserted independently by ferry_banks_check.
            origin = a['restoredMagnified' + key]
            held = []
            for row in (a,b):
                p = row.pop('restoredMoved' + key)
                assert p['yaw'] == origin['yaw'] and not p['zoom'] and not p['crouch']
                dx,dz = p['x']-origin['x'],p['z']-origin['z']
                assert abs(dx*math.cos(p['yaw']) - dz*math.sin(p['yaw'])) < 1e-8
                step = dx*math.sin(p['yaw']) + dz*math.cos(p['yaw'])
                assert step > .18
                held.append(round(step,6))
            assert a == b and a['world'] == WORLD and not a['pageErrors']
            assert a['scenicReturn'] and a['directOutpostReturn'] and a['directTourExit']
            tested[name].append(dict(**fields(a,'width','touch','travel','viewpoint','postcard',
                'scenicReturn','directOutpostReturn','directTourExit'), inputMetres=held))
    return tested


def circuits(read, revisions, hashes):
    a,b = [read(stage + '-spindle') for stage in BOTH]
    assert [r.pop('revision') for r in (a,b)] == revisions
    assert [r.pop('serverSha256') for r in (a,b)] == hashes
    assert a == b and a['tickRate'] == 60 and a['world'] == WORLD
    trips = a['trips']
    assert {(r['team'],r['crouch']) for r in trips} == {
        (team,duck) for team in ('cyan','amber') for duck in (False,True)}
    turns = [row for bot in a['bots'] for row in bot['turns']]
    doors = [row for seat in a['doorReturns'] for row in seat['doors']]
    protected = [m for posture in a['protections'] for m in posture['matrices']]
    assert len(trips) == len(protected) == 4 and len(turns) == 70
    assert len(doors) == 224 and max(d['returnError'] for d in doors) <= .003
    assert all(m['lines'] == m['pulses'] == [0]*8 and m['opposingSeatsPerStart'] == 8 for m in protected)
    assert all(len(r['routes']) == 34 and len(r['rooms']) == 6 and len(r['visits']) == 5 for r in trips)
    sights = [row for r in trips for row in r['sight']]
    assert len(sights) == 40 and sum(row['hitMetres'] is None for row in sights) == 16
    heights = [s['trace'] for r in trips for s in r['crossings'] if s['name']=='Workshop floor and both ramps']
    assert len(heights) == 8 and all(len(trace)==9 and max(v['height'] for v in trace)==1.6 for trace in heights)
    return dict(nativeSha256=digest(a), protectedStarts=256, routes=136, roomEntries=24,
        doorReturns=len(doors), maxDoorErrorM=max(row['returnError'] for row in doors),
        sight=dict(clear=16, blocked=24), botLegs=len(turns), turnErrorM=max(row['error'] for row in turns),
        crossingSamples=sum(len(c['trace']) for r in trips for c in r['crossings']),
        loftSamples=72, loftForward=heights[0], loftReverse=heights[1],
        circuits=[fields(r,'team','crouch','spawnError','totalTicks','totalMetres') for r in trips])


def encounters(read, revisions, hashes):
    result = {}
    for stage, rev, sha in zip(BOTH, revisions, hashes, strict=True):
        report = read(stage + '-rooms')
        assert report['serverSha256'] == sha
        rows = report['observations']
        assert len(rows)==4 and {(v['mode'],v['sample']) for v in rows} == {
            ('classic',1),('classic',2),('gun-game',1),('gun-game',2)}
        for r in rows:
            assert r['MapRevision'] == rev and r['Key'] == WORLD and r['elapsedSeconds'] >= 90
            assert r['snapshots'] and r['deviceUsers'] and r['botToBotImpacts']
        result[stage] = [fields(r,'mode','sample','elapsedSeconds','snapshots','deviceUsers',
            'botToBotImpacts','firstObservedSeconds') for r in rows]
    return result


def compare(work, before, after, url, parallel_package):
    def read(key):
        return json.loads((work / (key + '.json')).read_bytes())

    result = paired(work, before, after, {WORLD})
    revisions = result['stations']['revisions'][WORLD]
    hashes = [result['files'][i]['serverSha256'] for i in ('before', 'after')]
    old, new = manifest(before), manifest(after)
    changes = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))

    script = 'assets/worlds/cape-town/repair-loft.js'
    plates = [f'assets/sector-atlas/14-{k}-now.webp' for k in ('front','crew','machine')]
    updated = [p for p in plates if old[p] != new[p]]
    allowed = {script+suffix for suffix in ('', '.br', '.gz')}
    assert set(changes) == allowed | set(updated), changes
    assert (result["files"]["before"]["plateManifestSha256"] == result["files"]["after"]["plateManifestSha256"]) == (not updated)

    def served(path):
        with urlopen(url.rstrip('/') + '/' + path, timeout=30) as response:
            return response.read()

    assert json.loads(served('api/arena?world=' + WORLD))['mapRevision'] == revisions[1]
    for path in (script, *plates):
        assert sha256(served(path)).hexdigest() == new[path]
    result['atlas'] = dict(unchanged=144-len(updated), updated=updated, served={p:new[p] for p in plates})
    if parallel_package != after:
        trial = manifest(parallel_package)
        assert sorted(k for k in trial.keys() | new.keys() if new.get(k) != trial.get(k)) == sorted(updated)
        assert sha256((parallel_package/'PrismYard.Server.dll').read_bytes()).hexdigest() == hashes[1]
        result['atlas']['playedClientSha256'] = digest(trial)
    result['client'] = dict(changes=changes, before=digest(old), after=digest(new), servedLoftScript=new[script])

    # This receipt pins the earlier publication and camera data, even on a fresh run.
    history = Path(__file__).resolve().parents[1]/'verification/arda-worlds/northreed/checks/regression.json'
    prior = json.loads(history.read_bytes())
    assert result['client']['before'] == prior['client']['after']
    assert hashes[0] == prior['files']['after']['serverSha256']
    assert result['stations']['beforeSha256'] == prior['stations']['afterSha256']
    assert result['routesSha256'] == prior['routesSha256']
    assert result['visitHashByWorld'] == prior['visitHashByWorld']
    result['priorReportSha256'] = sha256(history.read_bytes()).hexdigest()

    sight = read('sight')
    assert [sight['priorRevision'], sight['revision']] == revisions
    assert sight['samples'] == 92160 and sight['serverSha256'] == hashes[1]
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    result['spindle'] = dict(moving=sight, native=circuits(read,revisions,hashes),
        rooms=encounters(read,revisions,hashes), harbour=walk(read),
        stories=tours(read), panels=panels(read,revisions))
    for stage, sha in zip(('before', 'after'), hashes, strict=True):
        motion, chase = read(stage + '-motion'), read(stage + '-chase')
        assert motion['assembly'] == chase['assembly'] == sha
        if stage == 'before':
            comparison = motion['visits'], chase['runs']
        else:
            assert (motion['visits'], chase['runs']) == comparison
    result['motion'] = summarise(motion['visits'])
    result['chase'] = pursuit(chase['runs'])
    assert result['motion'] == prior['motion'] and result['chase'] == prior['chase']
    seats = {(world, team, i) for world in result['visitHashByWorld']
             for team in ('cyan','amber') for i in range(8)}
    assert len(chase['runs']) == 384
    assert {(r['world'],r['team'],r['slot']) for r in chase['runs']} == seats
    assert all(r['arrived'] and 0 <= r['acquired'] <= r['tick'] and r['miss'] <= 1.35
               for r in chase['runs'])
    local = result['spindle']
    local['visits'] = summarise([r for r in motion['visits'] if r['world']==WORLD])
    local['chase'] = pursuit([r for r in chase['runs'] if r['world']==WORLD])
    local['cover'] = next(row for row in read('after-routes')['worlds'] if row['world']==WORLD)
    assert local['visits']['visits'] == 128 and local['cover']['coverCount'] == 2
    local['lofts'] = {}
    places = read('after-spindle')['trips'][0]['rooms']
    for label, room, total in [('west','harbour-sail-repair-loft',0), ('east','sailmakers-loft',29)]:
        rows = [r for r in motion['visits'] if r['world'] == WORLD and r['target'] == room]
        assert len(rows) == 16 and sum(r['contacts'] for r in rows) == total
        assert all(r['plans']==1 and r['missMetres'] <= .8 for r in rows)
        assert label != 'east' or all(1 <= r['contacts'] <= 2 for r in rows)
        reached = next(v['reached'] for v in places if v['id'] == room)
        local['lofts'][label] = dict(target=room, firstPlayerEndpoint=reached, contacts=total,
            matchedInBothBuilds=True, traceSha256=digest(rows),
            arrivals=[fields(r,'team','slot','ticks','plans','missMetres','contacts') for r in rows])
    assert all(row['turnWithoutFootsteps'] for row in result['audio'].values())
    result['directSha256'] = digest(read('before-direct'))
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    result['walkProgress'] = dict(states=98, keys=22, harbour=progress['checkpoints'][WORLD], sha256=digest(progress))
    return result


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    scratch, old_game, new_game = (Path(arg).resolve() for arg in argv[1:4])
    parallel_package = Path(argv[5]).resolve() if len(argv) > 5 else new_game
    summary = compare(scratch, old_game, new_game, argv[4], parallel_package)
    out = scratch / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', summary)
    print('Passed all 24 worlds, Spindle Quay and the Harbour walk, three guided stories and both outpost panels.')
