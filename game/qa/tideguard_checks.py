"""Replay Sailcloth's paired tests, with a fixed-cadence east and west loft comparison."""
from hashlib import sha256
import json
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from fanlight_checks import paired
from frontline_render_check import write
from moonwake_regression import digest
from rimshift_checks import summarise as pursuit
from sailcloth_checks import WORLD, BOTH, walk, tours, encounters, circuits, panels
from wheeltrack_checks import manifest, summarise


def cadence(read, hashes, revisions):
    runs = []
    for side, sha, revision in zip(BOTH, hashes, revisions, strict=True):
        probe = read(side + '-edge')
        assert probe['assembly'] == sha and probe['revision'] == revision
        runs.append(probe['runs'])
    assert runs[0] == runs[1] and len(runs[0]) == 160
    standard = {(r['target'],r['team'],r['slot']): r for r in read('after-motion')['visits']
                if r['world'] == WORLD}
    results = {}
    for hz in [20,30,40,50,60]:
        rows = [r for r in runs[0] if r['hz'] == hz]
        data = {}
        for group, target in [('east','sailmakers-loft'),('west','harbour-sail-repair-loft')]:
            selected = [r for r in rows if r['target'] == target]
            assert len(selected) == 16 and {(r['team'],r['slot']) for r in selected} == {
                (team,i) for team in ['cyan','amber'] for i in range(8)}
            arrivals, contacts = [], []
            for r in selected:
                assert r['plans'] == 1 and r['miss'] < .8
                if hz == 60:
                    record = standard[(target,r['team'],r['slot'])]
                    assert r['traceSha256'] == record['sha256'] and r['tick'] == record['ticks']
                    assert len(r['contacts']) == record['contacts']
                walls = [c['walls'] for c in r['contacts']]
                expected = [] if group == 'west' else (
                    [[20]] if r['team'] == 'cyan' and r['slot'] in (0,5,6) else [[20],[21]])
                assert walls == expected
                for event in r['contacts']:
                    wall, = event['walls']
                    z, aim = (14.79,14.8) if wall == 20 else (19.21,19.2)
                    assert event['after'][2] == z and abs(event['aim']['Z']-aim) < 1e-9
                    contacts.append(event)
                # Each row is one fixed visitor. The source logs the pre-contact position,
                # route cursor, current waypoint and post-contact position for each event.
                arrivals.append([r['team'],r['slot'],r['tick'],r['miss'],
                    [[e['tick'],e['walls'][0],*e['after']] for e in r['contacts']]])
            data[group] = dict(target=target, arrivals=arrivals, totalContacts=len(contacts),
                touched=sum(bool(v['contacts']) for v in selected),
                maxMissMetres=max(r['miss'] for r in selected), traceSetSha256=digest(selected))
        results[str(hz)] = data
    return dict(matchedRuns=len(runs[0]), fullTraceSetSha256=digest(runs[0]), matchedWheeltrackTraces=32,
        arrivalColumns=['team','slot','lastTick','missMetres','contacts'],
        contactColumns=['tick','block','x','y','z'], hz=results)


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
    history = Path(__file__).resolve().parents[1]/'verification/arda-worlds/sailcloth/checks/regression.json'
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
    local['cadence'] = cadence(read,hashes,revisions)
    assert local['native']['nativeSha256'] == prior['spindle']['native']['nativeSha256']
    assert local['visits'] == prior['spindle']['visits']
    assert local['stories'] == prior['spindle']['stories']
    assert all(row['turnWithoutFootsteps'] for row in result['audio'].values())
    result['directSha256'] = digest(read('before-direct'))
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    result['walkProgress'] = dict(states=98, keys=22, harbour=progress['checkpoints'][WORLD], sha256=digest(progress))
    assert result['walkProgress'] == prior['walkProgress']
    assert result['directSha256'] == prior['directSha256']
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
