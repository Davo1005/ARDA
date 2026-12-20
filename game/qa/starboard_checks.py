"""Compare Quay gameplay and all 24 worlds between Filigree and Starboard."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import sailframe_checks as suite
from fanlight_checks import paired
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH, WORLD, encounters, panels, tours, walk

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'filigree/checks/regression.json'
SCRIPT = 'assets/worlds/cape-town/repair-loft.js'


def shots(root, package, tag):
    project = suite.QA / 'starboard_checks.csproj'
    dest = root / (tag + '-shots-bin')
    suite.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', str(dest) + '-obj',
                 '-p:GameDir=' + str(package), '-o', dest, '-v:q')
    suite.invoke('dotnet', dest / 'BotNavigationChecks.dll', package, root / (tag + '-shots.json'))


def local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    binary = 'PrismYard.Server.dll'
    assert (bot.parent / binary).read_bytes() == (package / binary).read_bytes()
    if tag == 'after':
        suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
    suite.invoke('dotnet', bot, '--spindle-encounters', package, root / (tag + '-rooms.json'))


def browser(root, folders, i):
    tag = BOTH[i]
    out = str(root / tag)

    def actors(url):
        suite.run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
        suite.run('detent_checks', 'capture', url, out + '-views.json')
        suite.run('bellflower_departures', url, ARCHIVE / 'wickglass', out + '-direct.json')
        if tag == 'after':
            with suite.serve(folders[0], root, 7256) as old:
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')

    with suite.serve(folders[i], root, (7256, 7259)[i]) as url, ThreadPoolExecutor(max_workers=1) as pool:
        images = pool.submit(actors, url)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('gullwing_tour_check', url, out + '-hall')
        suite.run('breakline_tour_check', url, out + '-receiver')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        suite.run('tidemark_tour_check', url, out + '-water')
        images.result()


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['after'] and old.keys() == new.keys()
    plates = [f'assets/sector-atlas/14-{kind}-now.webp' for kind in ('crew', 'front', 'machine')]
    changes = sorted(k for k in old if old[k] != new[k])
    assert changes == [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz'], changes
    assert len([k for k in new if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]) == 144
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in (SCRIPT, *plates):
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
    return dict(files=len(new), before=digest(old), after=digest(new), layouts=digest(prior['servedLayouts']),
                changed={k: [old[k], new[k]] for k in changes},
                atlas=dict(unchanged=144, updated=[], served={p: new[p] for p in plates}))


def opening_shots(read, revisions, hashes):
    samples = 128 * 4 * 109
    counts = dict(uniformWayfinder=samples, uniformFitter=samples, mixedQuay=samples * 9, isolatedPair=samples)
    a, b = [read(tag + '-shots') for tag in BOTH]
    assert [r['ServerSha256'] for r in (a, b)] == hashes
    assert [r['MapRevision'] for r in (a, b)] == revisions
    assert a['Shots'] == b['Shots'] == counts and a['Hits'] == b['Hits'] == []
    return dict(directions=128, stances=4, aimSamples=109, byFixture=counts,
                acceptedShots=sum(counts.values()), damagingShots=len(a['Hits']),
                limits='Stationary starts at sampled angles. Bystanders stand at their original seats.')


def lofts(read):
    runs = read('after-edge')['runs']
    standard = {(r['target'], r['team'], r['slot']): r for r in read('after-motion')['visits']
                if r['world'] == WORLD}
    rates = [20, 30, 40, 50, 60]
    seats = {(team, i) for team in ('cyan', 'amber') for i in range(8)}
    assert len(runs) == 160 and all(r['plans'] == 1 and not r['contacts'] and r['miss'] < .8 for r in runs)
    for target in ('sailmakers-loft', 'harbour-sail-repair-loft'):
        for rate in rates:
            chosen = [r for r in runs if r['hz'] == rate and r['target'] == target]
            assert {(r['team'], r['slot']) for r in chosen} == seats
            if rate == 60:
                for r in chosen:
                    visit = standard[target, r['team'], r['slot']]
                    assert visit['sha256'] == r['traceSha256'] and visit['ticks'] == r['tick']
    return dict(sha256=digest(runs), rates=rates, runs=len(runs), maxMissM=max(r['miss'] for r in runs),
                contacts=sum(len(r['contacts']) for r in runs))


def quay(read, revisions, hashes, local):
    rev = revisions[WORLD]
    moving = read('sight')
    assert [moving['priorRevision'], moving['revision']] == rev
    assert moving['samples'] == 92160 and moving['serverSha256'] == hashes[1]
    assert not any(moving[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert moving['unchangedVisible'] == sum(v['visible'] for v in local['sight'].values())
    stories = tours(read)
    tideguard = json.loads((ARCHIVE / 'tideguard/checks/regression.json').read_bytes())
    assert stories == tideguard['spindle']['stories']
    assert digest(read('after-direct')) == tideguard['directSha256']
    local.update(moving=moving, lofts=lofts(read), harbour=walk(read), stories=stories,
                 panels=panels(read, rev), rooms=encounters(read, rev, hashes),
                 openingShots=opening_shots(read, rev, hashes))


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
        assert value == recorded[key], key
    for key in ('stations', 'audio', 'guidedWalks', 'stops', 'guidedFrames', 'directedPaths', 'pairedFrames',
                'storyExits', 'staticFrames', 'floorChecks', 'lightingHeadings'):
        result[key] = controls[key]
    assert all(v['turnWithoutFootsteps'] for v in result['audio'].values())
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    assert controls['walkModulesSha256'] == prior['walkModulesSha256']
    quay(read, revisions, hashes, result['quay'])
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['quay']['openingShots'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', choices=('all', 'native', 'local', 'shots', 'browser', 'verify'),
                        default='all')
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
        if args.suite in ('all', 'shots'):
            shots(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            local(root, folders, i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
