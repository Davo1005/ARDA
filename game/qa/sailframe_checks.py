"""Reproduce gameplay checks for Sailframe with two independent server publications."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.request import urlopen

from drydock_checks import SHARED, served
from frontline_render_check import write
from goldspoke_checks import stations
from imprint_checks import active_rooms
from keelturn_checks import sight
from moonwake_regression import digest, fields, SUITES
from punchmark_checks import modules
from rimshift_checks import summarise as pursuit
from sailcloth_checks import BOTH, WORLD, circuits, walk
from wheeltrack_checks import manifest, summarise

QA = Path(__file__).resolve().parent
ROUTES = QA.parent / 'work/full-game/checks/CityDistrictRoutes'
REFERENCE = QA.parent / 'verification/arda-worlds/freewheel/checks/regression.json'


def invoke(*args, output=None):
    if output is None:
        subprocess.run(args, check=True)
    else:
        with output.open('wb') as handle:
            subprocess.run(args, check=True, stdout=handle)


def native(scratch, before, package, tag):
    def build(name, project):
        dest = scratch / (tag + '-' + name)
        invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', str(dest) + '-obj',
               '-p:GameDir=' + str(package), '-o', dest, '-v:q')
        return dest

    out = str(scratch / tag)
    bot = build('bot', QA / 'BotNavigationChecks') / 'BotNavigationChecks.dll'
    # BotNavigationChecks references the current source project. Bind it to
    # the publication used for this stage before launching any of its runs.
    shutil.copyfile(package / 'PrismYard.Server.dll', bot.parent / 'PrismYard.Server.dll')
    invoke('dotnet', bot, package / 'wwwroot', out + '-nav.json')
    invoke('dotnet', bot, '--spindle-return', package, out + '-spindle.json')
    for suite in SUITES:
        base = scratch / ('before-' + suite + '.json')
        args = ((package, base) if tag == 'before' else
                (base, out + '-' + suite + '.json', package, out + '-nav.json'))
        invoke('dotnet', bot, '--openings', '--suite', suite, *args)
    for project, check in [('wheeltrack', 'motion'), ('rimshift', 'chase'),
                           ('tideguard', 'edge'), ('keelturn', 'directions')]:
        binary = build(project, QA / (project + '_checks.csproj')) / 'BotNavigationChecks.dll'
        extra = [scratch / 'before-motion.json'] if check == 'directions' else []
        invoke('dotnet', binary, package, out + '-' + check + '.json', *extra)

    city = build('city', ROUTES) / 'CityDistrictRoutes.dll'
    invoke('dotnet', city, '--frontlines', package, out + '-routes.json')
    invoke('node', ROUTES / 'frontline-walks.mjs', package / 'wwwroot', '--baseline', before / 'wwwroot',
           output=scratch / (tag + '-walks.txt'))
    if tag == 'after':
        invoke('dotnet', city, '--balance', before, package, scratch / 'balance.json')
        invoke('node', ROUTES / 'frontline-paths.mjs', before / 'wwwroot', package / 'wwwroot',
               scratch / 'paths.json', '--all')
        invoke('node', QA / 'threadwell_checks_walk.mjs', before, package, scratch / 'progress.json')
        invoke('node', QA / 'guided_walk_exit_check.mjs')


@contextmanager
def serve(folder, scratch, port):
    url = f'http://127.0.0.1:{port}'
    env = dict(os.environ, ECONOMY_DB_PATH=str(scratch / f'{port}-economy.db'),
               SOCIAL_DB_PATH=str(scratch / f'{port}-social.db'),
               Identity__Mail__Mode='Loopback', Logging__LogLevel__Default='Warning')
    exe = 'PrismYard.Server.exe' if os.name == 'nt' else 'PrismYard.Server'
    with (scratch / f'{port}.log').open('wb') as log:
        proc = subprocess.Popen([folder / exe, '--urls', url], cwd=folder,
                                env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            for _ in range(60):
                time.sleep(.2)
                if proc.poll() is not None:
                    raise RuntimeError(f'Server startup failed on {port}')
                try:
                    if json.load(urlopen(url + '/health', timeout=3))['status'] == 'ok':
                        break
                except OSError:
                    pass
            else:
                raise TimeoutError(f'Server startup failed on {port}')
            yield url
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)


def run(script, *args):
    invoke(sys.executable, '-B', '-X', 'utf8', QA / (script + '.py'), *args)


def chrome(url, scratch, tag):
    out = str(scratch / tag)
    run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
    run('detent_checks', 'capture', url, out + '-views.json')
    run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
    run('bellflower_departures', url, QA.parent / 'verification/arda-worlds/wickglass', out + '-direct.json')


def publications(folders, urls, reference):
    old, new = [manifest(path) for path in folders]
    assert digest(old) == reference['client']['sha256']
    changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
    scripts = [k for k in changed if not k.endswith(('.br', '.gz'))]
    assert scripts == ['world-renderer.js'], changed
    assert set(changed) == {f + ext for f in scripts for ext in ('', '.gz', '.br')}
    report = dict(changed=changed, before=digest(old), after=digest(new), served={}, plates=144)
    for tag, url, client in zip(BOTH, urls, (old, new), strict=True):
        data = {k: sha256(served(url, k)).hexdigest() for k in scripts + ['depot-renderer.js']}
        assert all(client[k] == v for k, v in data.items())
        report['served'][tag] = data
    assert len([k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]) == 144
    revisions = {}
    for world, recorded in reference['servedLayouts'].items():
        pair = []
        for url in urls:
            layout = json.loads(served(url, 'api/arena?world=' + world))
            pair.append(layout.pop('mapRevision'))
            assert digest(layout) == recorded and layout['world'] == world
        assert pair[0] == reference['stations']['revisions'][world][1]
        revisions[world] = pair
    assert len(revisions) == 24 and {k for k, (a, b) in revisions.items() if a != b} == SHARED
    return report, revisions


def gameplay(read, root, hashes, revisions, prior):
    nav = {}
    rooms = {}
    for i, stage in enumerate(BOTH):
        data = read(stage + '-nav')
        rooms[stage] = active_rooms(data)
        rows = nav[stage] = {r['world']: r for r in data['results']}
        assert not data['errors'] and set(rows) == set(revisions) == {r['world'] for r in rooms[stage]}
        assert data['pulseGeometry'] == prior['coverChecks']
        for key, row in rows.items():
            assert row['geometryRevision'] == revisions[key][i]
            assert row['reachableCover'] and row['deckTraces'] == 4 and row['alternateLaneCells']
            assert row['stalledRouteReplans'] and digest(row['visits']) == prior['visitHashByWorld'][key]
    race = {}
    nav_hash = sha256((root / 'after-nav.json').read_bytes()).hexdigest()
    for suite in SUITES:
        pair = read('after-' + suite)
        assert pair['baseline'] == read('before-' + suite)['baseline']
        assert pair['candidateBotGameplay']['navReportSha256'] == nav_hash
        assert [pair[k]['serverSha256'] for k in ('baseline', 'candidate')] == hashes
        assert pair['baseline']['geometrySha256'] == pair['candidate']['geometrySha256']
        for a, b in zip(pair['baseline']['sectors'], pair['candidate']['sectors'], strict=True):
            assert [a['mapRevision'], b['mapRevision']] in revisions.values()
            keys = ('name', 'summary', 'sides', 'legs')
            assert fields(a, *keys) == fields(b, *keys)
            row = prior['races'][a['name']]
            assert digest(fields(b, *keys)) == row['outcomeSha256']
            race[a['name']] = row
    assert len(race) == 24 and sum(v['races'] for v in race.values()) == 3072
    paired = {}
    for label, key in [('motion', 'visits'), ('chase', 'runs'), ('edge', 'runs')]:
        a, b = [read(tag + '-' + label) for tag in BOTH]
        assert [a['assembly'], b['assembly']] == hashes and a[key] == b[key]
        paired[label] = b[key]
        if label == 'edge':
            assert [a['revision'], b['revision']] == revisions[WORLD]
            assert len(b[key]) == 160 and digest(b[key]) == prior['schedules']['fixedRateLofts']['sha256']
    visits, pursuits = paired['motion'], paired['chase']
    seats = {(k, team, n) for k in revisions for team in ('cyan', 'amber') for n in range(8)}
    for rows in (visits, pursuits):
        assert {(v['world'], v['team'], v['slot']) for v in rows} == seats
    assert all(v['plans'] == 1 and not v['contacts'] and v['missMetres'] <= .8 for v in visits)
    assert all(v['arrived'] and v['miss'] <= 1.35 and 0 <= v['acquired'] <= v['tick'] for v in pursuits)
    motion, chase = summarise(visits), pursuit(pursuits)
    assert motion == prior['motion'] and chase == prior['chase']

    # Compare every racer position and sight bit after verifying version labels.
    logs = {tag + '-directions': read(tag + '-directions') for tag in BOTH}
    for i, data in enumerate(logs.values()):
        assert not data['turns']
        for lane in data['recordings']:
            pair = revisions[lane['Key']]
            assert lane['MapRevision'] == pair[i]
            lane['MapRevision'] = pair[0]
    rays = sight(logs.__getitem__, hashes, {k: v[0] for k, v in revisions.items()})
    assert rays == prior['movingSight']
    route = read('after-routes')
    assert route == read('before-routes') and digest(route) == prior['routesSha256']
    assert all([team['spawnSlots'] for team in w['teams']] == [8, 8] for w in route['worlds'])
    assert len(route['worlds']) == 24 and sum(w['coverCount'] for w in route['worlds']) == 150
    assert len(read('balance')) == 24 and all(r['baseLines'] == r['sectorLines'] for r in read('balance'))
    local = dict(native=circuits(read, revisions[WORLD], hashes),
                 motion=summarise([r for r in visits if r['world'] == WORLD]),
                 chase=pursuit([r for r in pursuits if r['world'] == WORLD]),
                 cover=next(w for w in route['worlds'] if w['world'] == WORLD),
                 sight={k: v for k, v in rays['byLane'].items() if k.startswith(WORLD + '/')},
                 openings=race['Spindle Quay'])
    assert local['motion']['visits'] == 128 and local['cover']['coverCount'] == 2
    return dict(worlds=24, starts=len(seats), cover=150, routesSha256=digest(route),
                liveRooms={k: len(v) for k, v in rooms.items()}, motion=motion, chase=chase,
                sight=fields(rays, 'positions', 'samples', 'visible'), sightSha256=digest(rays),
                deckRays=24 * 4, coverChecks=len(prior['coverChecks']), fixedLoftRuns=len(paired['edge']),
                openings=3072, openingsSha256=digest(race), quay=local), nav


def presentation(read, root, folders, nav, prior):
    audio = {}
    for stage in BOTH:
        v = audio[stage] = read(stage + '-audio')
        assert v['defaults'] == dict(bed=False, steps=False) and v['persisted'] and v['mutedMixStops']
        assert v['stepsOnlyHasNoBedSources'] and not v['hiddenOnNavigation']['sources'] and not v['pageErrors']
        assert v['turnWithoutFootsteps'] and v['waitingRoom']['roomAfterClosingExplore'] == 'silent'
    paths = read('paths')
    assert len(paths) == 286 and sum(p['matchingFrames'] for p in paths) == 196788
    before, after = [(root / (e + '-walks.txt')).read_bytes() for e in BOTH]
    assert before == after and '22 walks, 76 stops, 9002 matching camera frames' in before.decode('utf-8-sig')
    assert modules(*folders) == prior['walkModulesSha256']
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    assert digest(progress) == prior['progressSha256']
    direct = read('after-direct')
    assert len(direct) == 24 and read('before-direct') == direct
    fixed = read('static')['sectors']
    lights = read('lighting')['worlds']
    assert len(lights) == len(fixed) == 24 and not any(r['differences'] for r in fixed)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0
               for r in lights for h in r['headings'])
    poses = stations(read, nav, SHARED)
    assert poses['beforeSha256'] == prior['stations']['afterSha256']
    return dict(audio=audio, guidedWalks=22, stops=76, guidedFrames=9002, storyExits=len(direct),
                directedPaths=len(paths), pairedFrames=196788, walkProgress=progress['total'],
                harbour=walk(read), stations=poses, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed),
                lightingHeadings=sum(len(r['headings']) for r in lights))


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    reference = json.loads(REFERENCE.read_bytes())
    hashes = [sha256((folder / 'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0] == reference['files']['after']['serverSha256']
    client, revisions = publications(folders, urls, reference)
    result, nav = gameplay(read, root, hashes, revisions, reference)
    result.update(presentation(read, root, folders, nav, reference))
    result.update(referenceSha256=sha256(REFERENCE.read_bytes()).hexdigest(),
                  assemblies=dict(zip(BOTH, hashes)), client=client)
    output = root / 'verified'
    output.mkdir(exist_ok=True)
    write(output / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', choices=('native', 'browser', 'verify', 'all'), default='all')
    parser.add_argument('--stage', choices=BOTH)
    args = parser.parse_args()
    root = args.scratch.resolve()
    root.mkdir(parents=True, exist_ok=True)
    folders = args.before.resolve(), args.after.resolve()
    for tag, folder, port in zip(BOTH, folders, (7256, 7259), strict=True):
        if args.stage and args.stage != tag:
            continue
        if args.suite in ('all', 'native'):
            native(root, folders[0], folder, tag)
        if args.suite in ('all', 'browser'):
            with serve(folder, root, port) as url:
                chrome(url, root, tag)
                if tag == 'after':
                    with serve(folders[0], root, 7256) as old:
                        run('frontline_static_check', url, old, root / 'static.json')
                    run('frontline_lighting_check', url, '--output', root / 'lighting.json')
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with serve(folders[0], root, 7256) as old, serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
