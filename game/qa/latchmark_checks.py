"""Compare Chalkline and Latchmark in isolated native games and browsers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from math import hypot
from pathlib import Path

import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from fanlight_checks import paired
from filigree_checks import ARCHIVE, browser
from frontline_render_check import write
from inkferry_checks import PAIRS, outcomes
from keelson_checks import intervals
from moonwake_regression import digest, fields
from sailcloth_checks import BOTH
from undertow_regression import interval_controls, salt

BASELINE = ARCHIVE / 'chalkline/checks/regression.json'
WORLD = 'stockholm'
SCRIPT = 'assets/worlds/stockholm/icewire.js'


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert new[SCRIPT] == '43eee54f3b2806a75f3e2d2100b47c5a58e33aa94c46fe1ff2c7ce3ef73d18fa'
    assert changes == [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('22-'))
    assert len(served) == 7
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
        suite.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), file = process.argv[1]
            const moduleBytes = read(file)
            if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            """, folders[i] / 'wwwroot' / SCRIPT)
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas), updated=[]))


def rime_local(root, folders, i):
    package = folders[i]
    tag = BOTH[i]
    out = str(root / tag)
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    suite.invoke('dotnet', bot, '--rime-return', package, out + '-return.json')

    def encounters():
        suite.invoke('dotnet', bot, '--rime-encounters', package, out + '-encounters.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
        fixtures = root / (tag + '-pairs.json')
        suite.run('inkferry_checks_local', 'fixtures', fixtures)
        room = root / (tag + '-room')
        suite.invoke('dotnet', 'build', suite.QA / 'inkferry_checks.csproj', '-c', 'Release',
                     '-p:Publication=' + str(package), '--artifacts-path', out + '-room-obj',
                     '-o', room, '-v:q')
        assert (room / server).read_bytes() == (package / server).read_bytes()
        suite.invoke('dotnet', room / bot.name, package, fixtures, out + '-damage.json')

    with suite.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-ferry')
        suite.run('ferry_tour_check', url, out + '-tour')
        suite.run('seedwake_tour_check', url, out + '-seed')
        suite.run('ferry_banks_check', url, out + '-banks', '--world', WORLD)
        rooms.result()


def circuits(read, revisions, hashes):
    runs = [read(tag + '-return') for tag in BOTH]
    assert [row.pop('revision') for row in runs] == revisions
    assert [row.pop('serverSha256') for row in runs] == hashes
    before, after = runs
    assert before == after and after['world'] == WORLD and after['tickRate'] == 60
    group = after['district']
    teams = {(team, crouch) for team in ('cyan', 'amber') for crouch in (False, True)}
    for rows in (after['trips'], after['handRelease'], group['circuits']):
        assert len(rows) == 4 and {(r['team'], r['crouch']) for r in rows} == teams
    assert all(len(r['crossings']) == 2 for r in after['trips'])
    assert all(not r['wallContacts'] for r in after['handRelease'])
    assert all(len(r['routes']) == 14 and len(r['rooms']) == 3 for r in group['circuits'])
    assert len(group['seats']) == 32 and all(not (r['sightings'] or r['hits']) for r in group['seats'])
    assert len(group['bots']) == 2 and all(len(r['legs']) == 38 for r in group['bots'])
    return dict(sha256=digest(after), crossings=8, releases=4, routes=56, rooms=12, seats=32, botLegs=76,
                maxSpawnErrorM=max(r['spawnError'] for r in group['circuits']))


def rooms(read, revisions, hashes):
    live, replay = {}, []
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        assert read(tag + '-pairs') == json.loads(json.dumps(PAIRS))
        shots, play = read(tag + '-damage'), read(tag + '-encounters')
        assert shots['serverSha256'] == play['serverSha256'] == server and shots['mapRevision'] == rev
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['snapshots'] and r['deviceUsers'] and r['botToBotImpacts']
                   for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        replay.append(fields(shots, 'offsets', 'local', 'spawn'))
    a, b = replay
    assert a == b and len(a['offsets']) == 109 and a['offsets'][8] == 0
    assert len(a['local']) == 53 * 8 and len(a['spawn']) == 3 * 2 * 8 * 8 * 4
    assert all(v == '.' * 109 for v in a['spawn'].values())
    shots = dict(spawn=outcomes(''.join(a['spawn'].values())), fixture=outcomes(''.join(a['local'].values())),
                 centre=outcomes(v[8] for v in a['local'].values()), sha256=digest(a))
    assert shots == json.loads((ARCHIVE / 'inkferry/checks/regression.json').read_bytes())['ferry']['shots']
    return live, shots


def stories(read, revisions):
    flows, steps = {}, {}
    for name in ('tour/ferry-tour', 'banks/ferry-banks', 'banks/hand-release', 'seed/seedwake'):
        a, b = [read(tag + '-' + name) for tag in BOTH]
        for rows, rev in zip((a, b), revisions, strict=True):
            assert sorted(r['width'] for r in rows) == [320, 1120]
            for row in rows:
                if name == 'seed/seedwake':
                    assert len(row['visits']) == 40 and not row['errors']
                else:
                    assert row.pop('revision') == rev and not row['pageErrors']
                    if name.startswith('banks/'):
                        # Input is released after 18 cm. The exact point depends on the browser frame.
                        # ferry_banks_check has checked restoration to that run's own final pose.
                        key = 'Crew' if name.endswith('ferry-banks') else 'Machine'
                        start, end = row['restoredMagnified' + key], row['restoredMoved' + key]
                        metres = hypot(end.pop('x') - start['x'], end.pop('z') - start['z'])
                        assert metres > .18 and end['yaw'] == start['yaw']
                        steps.setdefault(name + '/' + str(row['width']), []).append(round(metres, 6))
        assert a == b, name
        flows[name] = digest(a)
    for layout, control in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
        walks = [read(tag + '-ferry/' + layout) for tag in BOTH]
        for walk in walks:
            assert walk['input'] == control and walk['world'] == WORLD and not walk['browserErrors']
            assert walk['stops'] == ['Ticket window', 'Waiting porch', 'Chart table']
            assert all(walk[k] for k in ('hiddenAndReopened', 'resumedFromFirstStop', 'reloadedCompleted', 'replayed'))
        assert walks[0]['finishClue'] == walks[1]['finishClue']
    return dict(layouts=[320, 1120], stops=walks[0]['stops'], sha256=flows, stepMetresBeforeAfter=steps)


def ferry(read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, shots = rooms(read, revisions, hashes)
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 80 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(circuits=circuits(read, revisions, hashes), cover=routes, stories=stories(read, revisions),
                encounters=live, shots=shots, movingSight=views, visits=suite.summarise(fixed),
                pursuits=suite.pursuit(moving), openings=prior['races']['Rime Ferry'])


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    controls = paired(root, *folders, {WORLD})
    stations = controls['stations']
    revisions = stations['revisions']
    assert stations['beforeSha256'] == recorded['stations']['afterSha256']
    assert all(pair[0] == recorded['stations']['revisions'][k][1] for k, pair in revisions.items())
    result, _ = suite.gameplay(read, root, hashes, revisions, prior)
    for key, value in result.items():
        if key == 'quay':
            assert all(part == recorded[key][k] for k, part in value.items())
        else:
            assert value == recorded[key], key
    for key in ('stations', 'audio', 'guidedWalks', 'stops', 'guidedFrames', 'directedPaths', 'pairedFrames',
                'storyExits', 'staticFrames', 'floorChecks', 'lightingHeadings'):
        result[key] = controls[key]
    assert all(v['turnWithoutFootsteps'] for v in result['audio'].values())
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    assert controls['walkModulesSha256'] == prior['walkModulesSha256']
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), ferry=ferry(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions)
    for mode, item in result['intervals'].items():
        assert item['sha256']['before'] == recorded['intervals'][mode]['sha256']['after']
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['ferry']['shots'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'browser', 'salt', 'intervals', 'verify'))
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
            rime_local(root, folders, i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
