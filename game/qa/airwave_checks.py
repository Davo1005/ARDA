"""Check the Cinder Library release against Nightpost on two isolated publications."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from unittest.mock import patch

import sailframe_checks as suite
import sealcut_checks
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from filigree_checks import ARCHIVE
from foilmark_checks import GEOMETRY, interval_controls, presentation
from frontline_render_check import write
from goldspoke_checks import stations as check_stations
from keelson_checks import intervals
from moonwake_regression import digest, fields
from reedwax_checks import browser
from sailcloth_checks import BOTH
from undertow_regression import salt


BASELINE = ARCHIVE / 'nightpost/checks/regression.json'
LABELS = ('Nightpost', 'Airwave')
WORLD = 'cinder-library'
SCRIPT = 'assets/worlds/cinder-library/marbling.js'
SCRIPTS = {SCRIPT: '3b3758ea5ac454570de8c404553331d48dd64487ef661631376034267adc44b8'}
PLATES = {}


def geometry(root, package, i):
    assembler = GEOMETRY.replace("'salt-archive'", f"'{WORLD}'")
    assembler = assembler.replace('m.faces.length, await hash(m)', 'm.faces.length, await hash(m), m.vertices.length')
    with patch.object(sealcut_checks, 'GEOMETRY', assembler):
        sealcut_checks.geometry(root, package, i)


def approaches(root, package, tag):
    suite.invoke(sys.executable, '-B', suite.QA / 'ParallaxArrivals/run.py', tag, package, root / 'arrivals',
                 LABELS[BOTH.index(tag)], '--world', 'cinder')


def library(root, folders, i):
    package, tag = folders[i], BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--cinder-return', package, root / (tag + '-return.json'))
        suite.invoke('dotnet', bot, '--cinder-encounters', package, root / (tag + '-rooms.json'))
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with suite.serve(package, root, 7274 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome',
                  '--evidence', root / (tag + '-walk'))
        rooms.result()


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert set(changes) == set(PLATES) | {k + suffix for k in SCRIPTS for suffix in ('', '.gz', '.br')}
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('10-'))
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
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'tokyo' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'cinder-endpaper-marbling' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(15426, 17426), (15822, 19022)]
    assert a == dict(b, faces=a['faces'], data=a['data'])
    assert b['faces'] - a['faces'] == changed[1][1] - changed[0][1]
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def library_report(read, revisions, hashes):
    walks, feet, rooms, circuits, arrivals = {}, {}, {}, [], []
    for tag, label, rev, sha in zip(BOTH, LABELS, revisions, hashes, strict=True):
        prefix = 'arrivals/sealed/' + tag + '-cinder'
        traces = read(prefix)
        assert [traces.pop(k) for k in ('release', 'mapRevision', 'serverSha256')] == [label, rev, sha]
        arrivals.append(traces)
        trip = read(tag + '-return')
        assert trip == read(prefix + '-returns')
        assert trip.pop('revision') == rev and trip.pop('serverSha256') == sha
        circuits.append(trip)

        play = read(tag + '-rooms')
        assert play['serverSha256'] == sha
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        rooms[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts',
                             'botToStationaryHostImpacts') for r in samples]

        feet[tag] = {}
        for path, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            row = read(tag + '-walk/' + path)
            assert row['world'] == WORLD and row['input'] == device and not row['browserErrors']
            assert row['stops'] == ['Empty slot', 'Paper moth', 'Diamond key', 'Starling']
            assert all(row[k] for k in ('resumedFromFirstStop', 'hiddenAndReopened', 'resumedFromJournal',
                                        'replayed', 'reloadedCompleted', 'restoredLegacyYerevanCheckpoint'))
            feet[tag][device] = row.pop('feet')
            assert walks.setdefault(device, row) == row

    assert arrivals[0] == arrivals[1] and circuits[0] == circuits[1]
    deck, trip = arrivals[1], circuits[1]
    assert deck['arrivalFirsts']['races'] == 128 and deck['samples'] == 21232 and deck['paths'] == 32
    assert deck['oneTickOpenings'] == 4 and deck['splitWindows'] == 95 and not deck['changedWhenHeld']
    starts = [r for stance in trip['protections'] for r in stance['matrices']]
    assert len(starts) == 4 and all(r['lines'] == r['pulses'] == [0] * 8 for r in starts)
    doors = [d for path in trip['doorReturns'] for d in path['doors']]
    assert len(doors) == 128 and max(d['returnError'] for d in doors) <= .002
    assert {(r['team'], r['crouch']) for r in trip['trips']} == {(t, c) for t in ('cyan', 'amber') for c in (0, 1)}
    assert all(not r['replans'] and r['spawnError'] <= .002 for r in trip['trips'])
    totals = {k: sum(len(r[k]) for r in trip['trips']) for k in ('routes', 'crossings', 'sight', 'visits', 'rooms')}
    assert all(len(r['turns']) == 17 for r in trip['bots'])
    totals.update(sha256=digest(trip), patrolTurns=34, doorReturns=len(doors), directedStarts=256, clear=0, hits=0)

    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    fixed = [r for r in read('after-motion')['visits'] if r['world'] == WORLD]
    moving = [r for r in read('after-chase')['runs'] if r['world'] == WORLD]
    assert len(fixed) == 112 and len(moving) == 16
    cover = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    for k in ('examples', 'windowEdges'):
        deck[k + 'Sha256'] = digest(deck.pop(k))
    return dict(cover=cover, visits=suite.summarise(fixed), pursuits=suite.pursuit(moving), movingSight=views,
                openings=deck, circuits=totals, encounters=rooms, controls=walks, feet=feet)


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    nav = {tag: {r['world']: r for r in read(tag + '-nav')['results']} for tag in BOTH}
    poses = check_stations(read, nav, {WORLD})
    assert poses['beforeSha256'] == recorded['stations']['afterSha256']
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
                  assemblies=dict(zip(BOTH, hashes)), cinder=library_report(read, revisions[WORLD], hashes),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['cinder']['visits'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'geometry', 'browser', 'approaches', 'salt', 'intervals', 'verify'))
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
        if args.suite in ('all', 'approaches'):
            approaches(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            library(root, folders, i)
        if args.suite in ('all', 'geometry'):
            geometry(root, folders[i], i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7277) as old, suite.serve(folders[1], root, 7279) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
