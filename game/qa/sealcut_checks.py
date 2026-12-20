"""Compare Reedwax and Sealcut gameplay and art from two isolated publications."""
import argparse
import gzip
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from filigree_checks import ARCHIVE
from foilmark_checks import GEOMETRY as ASSEMBLER, interval_controls, presentation
from frontline_render_check import write
from goldspoke_checks import stations as check_stations
from inkflight_checks import walk
from keelson_checks import intervals
from moonwake_regression import digest, fields
from reedwax_checks import browser
from sailcloth_checks import BOTH
from undertow_regression import salt

BASELINE = ARCHIVE / 'reedwax/checks/regression.json'
WORLD = 'tokyo'
GEOMETRY = ASSEMBLER.replace("'salt-archive'", "'tokyo'")
SCRIPTS = {
    'assets/worlds/tokyo/shelter.js': 'fe93ef2cb1101db1360e68f8ea611546e35b054678c12a4a836645b1150a52d0',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert changes == sorted(k + suffix for k in SCRIPTS for suffix in ('', '.gz', '.br'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('23-'))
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


def coil(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / tag)
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--coil-return', package, out + '-coil-return.json')
        suite.invoke('dotnet', bot, '--coil-sight', package, out + '-coil-rays.json')
        suite.invoke('dotnet', bot, '--coil-encounters', package, out + '-coil-rooms.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with suite.serve(package, root, 7274 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        suite.run('waxwing_tour_check', url, out + '-mail')
        rooms.result()


def approaches(root, package, tag):
    label = 'Reedwax' if tag == 'before' else 'Sealcut'
    output = root / 'arrivals'
    output.mkdir(parents=True, exist_ok=True)
    binary = output / (tag + '-bin')
    project = suite.QA / 'ParallaxArrivals/Parallax.csproj'
    suite.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', output / (tag + '-obj'),
                 '-o', binary, '-p:GameDir=' + str(package), '-v:q')
    bot = binary / 'BotNavigationChecks.dll'
    suite.invoke('dotnet', bot, package, output / tag, label, 'coil')
    suite.invoke('dotnet', bot, '--coil-walk', package, output / (tag + '-walk.json'))
    suite.invoke('dotnet', bot, '--coil-couriers', package, output / (tag + '-coil'), label)
    for flags in ([], ['--east-pair']):
        suite.invoke(sys.executable, '-B', suite.QA / 'CoilFoot/run.py', tag, package, root / 'locker', label, *flags)


def geometry_report(read, revisions, recorded):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = recorded['after'] if world == 'gyumri' else recorded['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a = old.pop(WORLD)
    b = new.pop(WORLD)
    changed, = [[x, y] for x, y in zip(a.pop('details'), b.pop('details'), strict=True) if x != y]
    assert changed[0][:2] == ['goldfold-shelter', 260] and changed[1][:2] == ['goldfold-shelter', 260]
    assert a == dict(b, faces=a['faces'], data=a['data'])
    assert b['faces'] - a['faces'] == changed[1][1] - changed[0][1]
    return dict(unchanged=old, changedMesh=changed, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def circuits(root, read, revisions, hashes):
    summaries = {}

    def paired(name):
        previous = None
        for tag, rev, sha, label in zip(BOTH, revisions, hashes, ('Reedwax', 'Sealcut'), strict=True):
            if name == 'tracks':
                path = root / 'arrivals' / (tag + '-coil-tracks.json.gz')
                row = json.loads(gzip.decompress(path.read_bytes()))
            elif name in ('rays', 'return'):
                row = read(tag + '-coil-' + name)
            else:
                row = read('arrivals/' + tag + ('-' if name == 'walk' else '-coil-') + name)
            assert row.pop('revision' if 'revision' in row else 'mapRevision') == rev
            if name not in ('contact', 'parked'):
                assert row.pop('serverSha256') == sha
            if 'release' in row:
                assert row.pop('release') == label
            if 'race' in row:
                assert row['race'].pop('mapRevision') == rev
            if name != 'walk':
                assert row['tickRate'] == 60
            if previous is not None:
                assert row == previous, name
            previous = row
        summaries[name] = digest(previous)
        return previous

    paths = paired('return')
    assert paths == paired('returns')
    trips = paths['trips']
    assert {(r['team'], r['crouch']) for r in trips} == {(t, s) for t in ('cyan', 'amber') for s in (True, False)}
    assert all(not r['replans'] and r['spawnError'] <= .002 for r in trips)
    assert [len(r['turns']) for r in paths['bots']] == [13, 13]
    rays = paired('rays')
    assert len(rays['motion']) == len(rays['shelters']) == 16
    assert all(not r[direction]['tickZero']['ray']['pulseReaches']
               for r in rays['motion'] for direction in ('cyanToAmber', 'amberToCyan'))
    tracks = paired('tracks')['tracks']
    assert len(tracks) == 32 and sum(map(len, tracks.values())) == 23746
    races = paired('openings')['contacts']
    assert len({(r['cyan'], r['amber'], r['cyanMark']) for r in races}) == len(races) == 128
    split = sum(len(r['cyanToAmber']) > 1 for r in races)
    held = sum(r['cyanToAmber'] != r['stopped']['cyanToAmber'] for r in races)
    assert (split, held) == (79, 14)
    samples = {}
    for name in ('contact', 'parked'):
        details = paired(name)['assignments']
        assert len(details) == 12
        samples[name] = sum(len(r['samples']) for r in details)
    walks = paired('walk')['paths']
    assert len(walks) == 32 and all(len(r['sequence']) == 10 and r['returnError'] < .0021 for r in walks)
    couriers = paired('couriers')['results']
    assert len(couriers) == 16 and all(len(row['legs']) == 10 for row in couriers)
    seats = paired('seats')
    starts = [r for stance in seats['protections'] for r in stance['matrices']]
    assert len(starts) == 4 and all(r['lines'] == r['pulses'] == [0] * 8 for r in starts)
    doors = [door for r in seats['doorReturns'] for door in r['doors']]
    assert len(doors) == 416 and max(r['returnError'] for r in doors) <= .002
    totals = {key: sum(len(r[key]) for r in trips)
              for key in ('visits', 'routes', 'rooms', 'crossings', 'sight', 'views')}
    return dict(totals, sha256=summaries, patrolTurns=26, shelterWalks=16, pairedMotions=16,
                directedStarts=256, clear=0, hits=0, doorReturns=len(doors), deckPaths=len(tracks),
                positions=sum(map(len, tracks.values())), sightWindows=split, heldChanges=held,
                samples=samples, walkSteps=320, courierLegs=160)


def locker(read, revisions, hashes):
    result = {}
    for suffix, key in (('', 'locker'), ('-east', 'east')):
        first, last = [read('locker/sealed/' + tag + suffix + '-coil-foot') for tag in BOTH]
        assert [r['revision'] for r in (first, last)] == revisions
        assert [r['serverSha256'] for r in (first, last)] == hashes
        assert not any(last['changes'].values())
        keys = ('renderFrames', 'signedLockerPoses', 'acceptedMovingShots', 'acceptedControlShots',
                'firstTick', 'lastTick', 'stationaryControls')
        assert fields(first, *keys) == fields(last, *keys)
        result[key] = dict(**fields(last, *keys), changes=last['changes'])
    return result


def local_report(root, read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, stops = {}, {}
    for tag, rev, sha in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-coil-rooms')
        assert play['serverSha256'] == sha
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts',
                            'botToStationaryHostImpacts') for r in samples]
        for stop in ('locker-row', 'sorting-tray'):
            rows = read(tag + '-panels/' + stop)
            assert [r['width'] for r in rows] == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert stops.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 160 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, controls=walk(root), encounters=live, panels=stops,
                circuits=circuits(root, read, revisions, hashes), movingSight=views,
                lockers=locker(read, revisions, hashes), visits=suite.summarise(fixed),
                pursuits=suite.pursuit(moving), openings=prior['races']['Coil Market'])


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
                  assemblies=dict(zip(BOTH, hashes)), coil=local_report(root, read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['coil']['visits'])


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
            coil(root, folders, i)
        if args.suite in ('all', 'geometry'):
            geometry(root, folders[i], i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7277) as old, suite.serve(folders[1], root, 7279) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
