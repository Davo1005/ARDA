"""Verify Filigree with separate Spoke and candidate server publications."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from math import dist
from pathlib import Path

import sailframe_checks as suite
from fanlight_checks import bakery, combat, lift, paired
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH
from station_walk_check import WALKS

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'spoke/checks/regression.json'
WORLD = 'lisbon'
SCRIPT = 'assets/worlds/lisbon/fanlight.js'
PLATE = 'assets/sector-atlas/16-front-now.webp'


def local(root, folders, i):
    package = folders[i]
    tag = BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    binary = 'PrismYard.Server.dll'
    assert (bot.parent / binary).read_bytes() == (package / binary).read_bytes()
    if tag == 'after':
        suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
        suite.invoke('dotnet', bot, '--cerulean-room-damage', *folders, root / 'damage.json')
    suite.invoke('dotnet', bot, '--cerulean-return', package, root / (tag + '-return.json'))
    suite.invoke('dotnet', bot, '--cerulean-encounters', package, root / (tag + '-rooms.json'))


def browser(root, folders, i):
    tag = BOTH[i]
    out = str(root / tag)

    def actors(url):
        suite.run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
        suite.run('detent_checks', 'capture', url, out + '-views.json')
        suite.run('bellflower_departures', url, ARCHIVE / 'wickglass', out + '-direct.json')
        if tag == 'after':
            with suite.serve(folders[0], root, 7256) as old:
                suite.run('cerulean_stairs_check', old, url, root / 'stairs.json')
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')

    with suite.serve(folders[i], root, (7256, 7259)[i]) as url, ThreadPoolExecutor(max_workers=1) as pool:
        images = pool.submit(actors, url)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('wickglass_tour_check', url, out + '-light')
        suite.run('handline_tour_check', url, out + '-lift')
        suite.run('lisbon_wayfinding_check', url, out + '-way', '--channel', 'chrome')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        images.result()


def client(folders, urls, recorded, prior, revisions, tested):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    assert changes == [PLATE, SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    assert new[PLATE] == 'e1e4ca334a9fa6bc51e569d55d036d6455e3c7ab56b248f4ac046cd65ae610d5'
    played = new
    if tested != folders[1]:
        # Captures can precede the atlas re-export only when the running game matches.
        played = suite.manifest(tested)
        assert played.keys() == new.keys() and [k for k in played if played[k] != new[k]] == [PLATE]
        assert played[PLATE] == old[PLATE]
        assert (tested / 'PrismYard.Server.dll').read_bytes() == (folders[1] / 'PrismYard.Server.dll').read_bytes()
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in (SCRIPT, PLATE):
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
    return dict(files=len(new), before=digest(old), after=digest(new), layouts=digest(prior['servedLayouts']),
                changed={k: [old[k], new[k]] for k in changes}, tested=digest(played),
                atlas=dict(unchanged=143, updated=[PLATE], testedPlate=played[PLATE], servedPlate=new[PLATE]))


def circuits(read, revisions, hashes):
    records = []
    for i, tag in enumerate(BOTH):
        data = read(tag + '-return')
        assert data.pop('revision') == revisions[i] and data.pop('serverSha256') == hashes[i]
        records.append(data)
    assert records[0] == records[1] and data['world'] == WORLD and data['tickRate'] == 60
    trips, bots = data['trips'], data['bots']
    teams = {'cyan', 'amber'}
    assert len(trips) == 4 and {(v['team'], v['crouch']) for v in trips} == {
        (team, stance) for team in teams for stance in (False, True)}
    for row in trips:
        assert not row['replans'] and row['spawnError'] <= .002
        assert (len(row['visits']), len(row['routes']), len(row['rooms']), len(row['crossings'])) == (5, 50, 7, 4)
        clear = [v['hitMetres'] is None for v in row['sight']]
        assert clear == [not row['crouch']] * 2 + [True, True, False, False]
    assert len(bots) == 2 and {v['team'] for v in bots} == teams
    assert all(len(v['turns']) == 13 and all(t['plans'] == 1 for t in v['turns']) for v in bots)
    return dict(sha256=digest(data), routes=sum(len(v['routes']) for v in trips),
                rooms=sum(len(v['rooms']) for v in trips), crossings=sum(len(v['crossings']) for v in trips),
                maxSpawnErrorM=max(v['spawnError'] for v in trips), botTurns=sum(len(v['turns']) for v in bots),
                clear=sum(s['hitMetres'] is None for v in trips for s in v['sight']),
                blocked=sum(s['hitMetres'] is not None for v in trips for s in v['sight']))


def cerulean(read, revisions, hashes, prior):
    rev = revisions[WORLD]
    local = lift(read, rev)
    local['bakery'] = bakery(read)
    for device, folder in [('keyboard', 'walk'), ('touch', 'portrait/walk')]:
        for stage in BOTH:
            feet = read(stage + '-walk/' + folder)['feet']
            distances = [dist((x, z), stop) for (x, _, z), (_, stop) in zip(feet, WALKS[WORLD]['stops'], strict=True)]
            assert max(distances) < 1.7
            local['bakery'][device][stage] = dict(feet=feet, distancesMetres=distances)
    local['circuits'] = circuits(read, rev, hashes)
    local['combat'] = combat(read, rev, hashes)
    blue = json.loads((ARCHIVE / 'bluewake/checks/regression.json').read_bytes())['cerulean']
    assert local['combat']['damageSha256'] == blue['combat']['damageSha256']
    local['visits'] = suite.summarise([r for r in read('after-motion')['visits'] if r['world'] == WORLD])
    local['pursuits'] = suite.pursuit([r for r in read('after-chase')['runs'] if r['world'] == WORLD])
    local['cover'] = next(row for row in read('after-routes')['worlds'] if row['world'] == WORLD)
    local['openings'] = prior['races']['Cerulean Lift']
    moving = local['moving'] = read('sight')
    assert [moving['priorRevision'], moving['revision']] == rev
    assert moving['samples'] == 92160 and moving['serverSha256'] == hashes[1]
    assert not any(moving[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert moving['unchangedVisible'] == sum(prior['movingSight']['byLane'][WORLD + '/' + ab]['visible']
                                              for ab in ('AB', 'BA'))
    return local


def verify(root, folders, urls, tested):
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
        assert value == recorded[key], key
    for key in ('stations', 'audio', 'guidedWalks', 'stops', 'guidedFrames', 'directedPaths', 'pairedFrames',
                'storyExits', 'staticFrames', 'floorChecks', 'lightingHeadings'):
        result[key] = controls[key]
    assert all(v['turnWithoutFootsteps'] for v in result['audio'].values())
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    assert controls['walkModulesSha256'] == prior['walkModulesSha256']
    result.update(client=client(folders, urls, recorded, prior, revisions, tested),
                  assemblies=dict(zip(BOTH, hashes)), cerulean=cerulean(read, revisions, hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['cerulean']['circuits'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', choices=('all', 'native', 'local', 'browser', 'verify'),
                        default='all')
    parser.add_argument('--stage', choices=BOTH)
    parser.add_argument('--sealed', type=Path, help='Final publication if the atlas was exported after playback')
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
        if args.suite in ('all', 'local'):
            local(root, folders, i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        final = args.sealed.resolve() if args.sealed else folders[1]
        with suite.serve(folders[0], root, 7256) as old, suite.serve(final, root, 7259) as new:
            verify(root, (folders[0], final), (old, new), folders[1])


if __name__ == '__main__':
    main()
