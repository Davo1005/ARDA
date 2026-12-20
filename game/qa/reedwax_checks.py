"""Test Reedwax against Loomshade on 24 isolated, published worlds."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

from PIL import Image

import ferry_banks_check as panels
import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from filigree_checks import ARCHIVE
from foilmark_checks import interval_controls, presentation
from frontline_render_check import write
from keelson_checks import intervals
from moonwake_regression import digest, fields
from sailcloth_checks import BOTH
from twinfoil_checks import ASSEMBLER, check_stations
from undertow_regression import salt

BASELINE = ARCHIVE / 'loomshade/checks/regression.json'
WORLD = 'gyumri'
GEOMETRY = ASSEMBLER.replace("'salt-archive'", "'gyumri'")
SCRIPTS = {
    'assets/worlds/gyumri/thread-sign.js': '67c6d59ed507d27cc201a9e3c95d636bff4b807c386fcfc8343bc0c3b5c62c95',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert changes == sorted(k + suffix for k in SCRIPTS for suffix in ('', '.gz', '.br'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('15-'))
    assert len(served) == 7
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
        suite.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), files = process.argv.slice(1)
            for(const file of files){
                const moduleBytes = read(file)
                if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                    !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            }
            """, *(folders[i] / 'wwwroot' / path for path in SCRIPTS))
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas), updated=[]))


def geometry(root, package, i):
    rows = {}
    keys = json.loads((package / 'wwwroot/assets/frontlines.json').read_bytes())
    with suite.serve(package, root, 7268 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            for world in keys:
                rows[world] = page.evaluate(GEOMETRY, world)
    assert len(rows) == 24
    write(root / (BOTH[i] + '-geometry.json'), rows)


def stations(read, recorded):
    nav = {tag: {r['world']: r for r in read(tag + '-nav')['results']} for tag in BOTH}
    result = check_stations(read, nav, {WORLD})
    assert result['beforeSha256'] == recorded['stations']['afterSha256']
    return result


def browser(root, folders, i):
    out = str(root / BOTH[i])
    with suite.serve(folders[i], root, (7277, 7279)[i]) as url:
        suite.run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
        suite.run('detent_checks', 'capture', url, out + '-views.json')
        suite.run('bellflower_departures', url, ARCHIVE / 'wickglass', out + '-direct.json')
        if i:
            with suite.serve(folders[0], root, 7271) as old:
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')


def coalclay(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / (tag + '-coalclay'))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--coalclay-turn', package, out + '-turn.json')
        suite.invoke('dotnet', bot, '--coalclay-encounters', package, out + '-rooms.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with suite.serve(package, root, 7274 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        suite.run('rekindle_tour_check', url, out + '-tour')
        rooms.result()
    suite.invoke(sys.executable, '-B', suite.QA / 'CoalclayArrivals' / 'run.py', tag, package,
                 root / 'arrivals', ('Loomshade', 'Reedwax')[i])


def stills(root, package, i):
    # Keep movement and button clocks live. Freeze only the scene time at the same instant.
    out = root / (BOTH[i] + '-fixed')
    out.mkdir(exist_ok=True)
    with suite.serve(package, root, 7282 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome') as browser:
            original = panels.OBSERVE
            panels.OBSERVE = original.replace('const frame = draw.call', 'args[2]=1250; const frame = draw.call')
            assert original != panels.OBSERVE
            try:
                for stop in panels.STOPS:
                    if stop['world'] == WORLD:
                        reports = [panels.inspect(browser, url, out, width, stop) for width in (320, 1120)]
                        write(out / stop['result'], reports)
            finally:
                panels.OBSERVE = original


def geometry_report(read, revisions, recorded):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        assert dict(a, details=None) == dict(recorded['unchanged'][world], details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    changed = [[x, y] for x, y in zip(a.pop('details'), b.pop('details'), strict=True) if x != y]
    assert [pair[0][0] for pair in changed] == ['thread-yard', 'thread-ramp']
    assert all(x[0] == y[0] and (x[1], y[1]) == (20, 31) for x, y in changed)
    assert a == dict(b, faces=a['faces'], data=a['data'])
    assert b['faces'] - a['faces'] == sum(y[1] - x[1] for x, y in changed)
    return dict(unchanged=old, changedMeshes=changed, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def arrivals(read, revisions, hashes):
    summary = read('arrivals/sealed/comparison')
    archive = json.loads((ARCHIVE / 'kilnthread/after-arrivals.json').read_bytes())
    turns = []
    for index, tag in enumerate(BOTH):
        turn = read(tag + '-coalclay-turn')
        assert turn.pop('serverSha256') == hashes[index] and turn.pop('revision') == revisions[index]
        trials = turn['trials']
        assert len(trials) == 12 and all(trial['crossedArch'] and trial['anchorErrorMetres'] <= .45
                                          for trial in trials)
        assert len(turn['originalScripted']['replans']) == 1 and not turn['adjustedScripted']['replans']
        turns.append(turn)
        header = summary[tag]
        assert header['mapRevision'] == revisions[index] and header['serverSha256'] == hashes[index]
        walks = read('arrivals/sealed/' + tag + '-arrivals')
        assert walks['tickRate'] == 60 and len(walks['routes']) == 32
        for key in summary['equal']:
            assert walks[key] == archive[key], key
        physical = read('arrivals/sealed/' + tag + '-arrival-returns')
        assert physical['serverSha256'] == hashes[index] and physical['revision'] == revisions[index]
        assert all(len(t['doors']) == 7 for t in physical['seats']) and len(physical['seats']) == 32
        assert all(not t['replans'] and t['spawnReturnErrorMetres'] <= .002 for t in physical['trips'])
        assert all(len(w['rays']) == 14 and w['returnError'] <= .002 for w in physical['workshopReturns'])
        assert summary['physical']['patrolLegs'] == {'amber': 30, 'cyan': 30}
    assert turns[0] == turns[1]
    older = json.loads((ARCHIVE / 'kilnthread/coalclay-turn.json').read_bytes())['trials']
    previous = older[10]
    assert previous['scenario'] == 'lateral input' and previous['ticks'] == 596
    assert previous['closestCornerMetres'] == .0001
    older[10] = dict(previous, ticks=597, closestCornerMetres=.0002)
    assert older == trials
    assert summary['allIndependentXyzSamples'] == 25213 and summary['railHistoricBendSamples'] == 94
    return dict(**fields(summary, 'allIndependentXyzSamples', 'railHistoricBendSamples', 'railHistoricWalks',
                         'physical', 'cyanMarks', 'equal'),
                **fields(archive, 'rawTracksSha256', 'exactXyzSha256', 'physicalSha256'),
                medianTicks={team: row['ticks'] for team, row in summary['timing']['medianRoutes'].items()},
                doors=224, rays=56, turnTrips=len(trials), turnsSha256=digest(turns[0]),
                lateralReturnTicks=dict(kilnthread=previous['ticks'], before=turns[0]['trials'][10]['ticks'],
                                        after=turns[1]['trials'][10]['ticks']))


def panel_frames(root, read, revisions):
    pairs = {}
    for index, tag in enumerate(BOTH):
        here = root / (tag + '-fixed')
        for stop in ('cold-kilns', 'drying-yard'):
            fixed = read(tag + '-fixed/' + stop)
            live = read(tag + '-coalclay-panels/' + stop)
            for row, current in zip(fixed, live, strict=True):
                assert row['revision'] == revisions[index]
                # Real key / touch hold durations can vary. Each run already checks
                # that leaving for a panel and returning restores its own moved pose.
                for prop in ('restoredMovedMachine', 'restoredMovedCrew'):
                    row.pop(prop, None)
                    current.pop(prop, None)
                assert row == current
                for frame in row['phoneFrames' if row['touch'] else 'desktopFrames']:
                    name = frame['image']
                    with Image.open(here / name) as image:
                        rgba = image.convert('RGBA')
                        signature = dict(viewport=row['width'], zoom=frame['zoom'], size=rgba.size,
                                         rgba=sha256(rgba.tobytes()).hexdigest())
                    assert pairs.setdefault(name, signature) == signature
    assert len(pairs) == 8
    return dict(rendererMs=1250, matched=len(pairs), frames=pairs)


def local_report(root, read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-coalclay-rooms')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        tour = read(tag + '-coalclay-tour/rekindle')
        assert [row['width'] for row in tour] == [1120, 320]
        assert all(not row['errors'] and len(row['visits']) == 27 for row in tour)
        for row in tour:
            sequence = [visit['step'] for visit in row['visits']]
            assert sequence.count('lit') == 3 and sequence.count('cold') == 2
            assert sequence[0] == sequence[-1] == 'jar'
            assert controls.setdefault('storySteps', sequence) == sequence
        assert controls.setdefault('rekindle', digest(tour)) == digest(tour)
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-coalclay-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromFirstStop', 'restoredLegacyYerevanCheckpoint', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Carriage arch', 'Potter’s wheel', 'Apricot courtyard']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('cold-kilns', 'drying-yard'):
            rows = read(tag + '-coalclay-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            camera_key = 'deck' if stop == 'cold-kilns' else 'viewpoint'
            stable = [fields(r, 'width', 'touch', camera_key, 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 80 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, controls=controls, encounters=live, panels=panel_frames(root, read, revisions),
                arrivals=arrivals(read, revisions, hashes), movingSight=views,
                visits=suite.summarise(fixed), pursuits=suite.pursuit(moving),
                openings=prior['races']['Coalclay'])


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    poses = stations(read, recorded)
    revisions = poses['revisions']
    result, _ = suite.gameplay(read, root, hashes, revisions, prior)
    for key, value in result.items():
        if key == 'quay':
            assert all(part == recorded[key][k] for k, part in value.items())
        else:
            assert value == recorded[key], key
    result.update(stations=poses, **presentation(root, read, folders, prior))
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), coalclay=local_report(root, read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['coalclay']['visits'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'geometry', 'browser', 'stills', 'salt', 'intervals', 'verify'))
    parser.add_argument('--stage', choices=BOTH)
    args = parser.parse_args()
    root = args.scratch.resolve()
    root.mkdir(parents=True, exist_ok=True)
    folders = args.before.resolve(), args.after.resolve()
    for i, tag in enumerate(BOTH):
        if args.stage and tag != args.stage:
            continue
        if args.suite in ('all', 'native'):
            suite.native(root, folders[0], folders[i], tag)
            suite.invoke('node', suite.QA / 'guided_walk_exit_check.mjs', output=root / (tag + '-exit.txt'))
        if args.suite in ('all', 'salt'):
            salt(root, folders[i], tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            coalclay(root, folders, i)
        if args.suite in ('all', 'geometry'):
            geometry(root, folders[i], i)
        if args.suite in ('all', 'stills'):
            stills(root, folders[i], i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7277) as old, suite.serve(folders[1], root, 7279) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
