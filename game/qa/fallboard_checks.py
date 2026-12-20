"""Compare Windlass and Fallboard using isolated game servers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import runout_checks as runout
import sailframe_checks as suite
import starboard_checks as starboard
import windlass_sweep
from caprail_checks import sensitive_routes
from fanlight_checks import paired
from frontline_render_check import write
from moonwake_regression import digest
from runout_checks import MARKET
from sailcloth_checks import BOTH, WORLD

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'windlass/checks/regression.json'


def browser(root, folders, i):
    tag = BOTH[i]
    out = str(root / tag)

    def actors(url):
        suite.run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
        suite.run('detent_checks', 'capture', url, out + '-views.json')
        suite.run('bellflower_departures', url, ARCHIVE / 'wickglass', out + '-direct.json')
        if tag == 'after':
            with suite.serve(folders[0], root, 7280) as old:
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')

    with suite.serve(folders[i], root, (7280, 7283)[i]) as url, ThreadPoolExecutor(max_workers=1) as pool:
        images = pool.submit(actors, url)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('gullwing_tour_check', url, out + '-hall')
        suite.run('breakline_tour_check', url, out + '-receiver')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        suite.run('tidemark_tour_check', url, out + '-water')
        images.result()


def market(root, folders, i):
    tag = BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    package = folders[i]
    binary = 'PrismYard.Server.dll'
    assert (bot.parent / binary).read_bytes() == (package / binary).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--frostwheel-return', package, root / (tag + '-frostwheel.json'))
        if tag == 'after':
            suite.invoke('dotnet', bot, '--moving-sight', MARKET, *folders, root / 'market-sight.json')
        suite.invoke('dotnet', bot, '--frostwheel-encounters', package, root / (tag + '-market-rooms.json'))

    with ThreadPoolExecutor(max_workers=1) as pool, suite.serve(package, root, (7281, 7282)[i]) as url:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', MARKET, '--channel', 'chrome',
                  '--evidence', root / (tag + '-market'))
        suite.run('spokeline_tour_check', url, root / (tag + '-medics'))
        if tag == 'after':
            with suite.serve(folders[0], root, 7281) as old:
                suite.run('frostwheel_trail_check', old, url, root / 'trail.json')
        rooms.result()


def intervals(root, package, tag):
    original = windlass_sweep.WORK
    try:
        windlass_sweep.WORK = root / 'loft'
        windlass_sweep.build(tag, package)
    finally:
        windlass_sweep.WORK = original


def interval_controls(root, hashes, revisions):
    folder = root / 'loft'
    archive = ARCHIVE / 'windlass/sweep'
    out = {}
    # Match the full Windlass observations, including heading, plans, contact times and final miss.
    # Keep the archive as the only copy of the raw observations in source control.
    for name, total in [('raw', 25600), ('probe', 8640), ('stress', 2048), ('vary', 3456), ('regular', 16)]:
        if name == 'regular':
            expected = windlass_sweep.read(archive / 'regular.json')['after']
        else:
            suffix = '' if name == 'raw' else '-' + name
            expected = windlass_sweep.receipt(windlass_sweep.gz(archive / f'after{suffix}.json.gz'))
        receipts = {}
        for i, tag in enumerate(BOTH):
            base = folder / tag if name == 'raw' else folder / 'extra' / tag
            data = windlass_sweep.read(base / (name + '.json'))
            assert data['mapRevision'] == revisions[WORLD][i] and data['server'] == hashes[i]
            receipts[tag] = windlass_sweep.receipt(data)
            assert windlass_sweep.receipt(dict(data, server=hashes[0])) == expected, (name, tag)
        item = out[name] = dict(identical=total, sha256=receipts)
        if name == 'regular':
            assert len(data['traces']) == total
            continue
        if name == 'vary':
            rows = [v for r in data['runs'] for block in r['sets'].values() for v in block['results']]
        else:
            rows = windlass_sweep.visits(data, probe=name == 'probe').values()
        assert len(rows) == total and all(row['arrived'] for row in rows)
        item['contacts'] = sum(len(r['contacts']) for r in rows)
        assert item['contacts'] == (20 if name == 'probe' else 0)
    return out


def client(folders, urls, baseline, prior, revisions):
    files = suite.manifest(folders[0])
    assert files == suite.manifest(folders[1]) and digest(files) == baseline['client']['sha256']
    assert len(files) == baseline['client']['files']
    served = baseline['client']['served']
    assert digest(prior['servedLayouts']) == baseline['client']['layouts']
    for world, pair in revisions.items():
        assert pair == [baseline['stations']['revisions'][world][1]] * 2
        for url in urls:
            data = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert data.pop('mapRevision') == pair[0] and data['world'] == world
            assert digest(data) == prior['servedLayouts'][world]
    for url in urls:
        for path, expected in served.items():
            assert sha256(suite.served(url, path)).hexdigest() == expected == files[path]
    return dict(files=len(files), sha256=digest(files), layouts=digest(prior['servedLayouts']), served=served)


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    baseline = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == baseline['assemblies']['after'] and hashes[0] != hashes[1]
    controls = paired(root, *folders, set())
    stations = controls['stations']
    assert stations['beforeSha256'] == stations['afterSha256'] == baseline['stations']['afterSha256']
    revisions = stations['revisions']
    result, _ = suite.gameplay(read, root, hashes, revisions, prior)
    for key in result.keys() - {'quay'}:
        assert result[key] == baseline[key], key
    for key in ('stations', 'audio', 'guidedWalks', 'stops', 'guidedFrames', 'directedPaths', 'pairedFrames',
                'storyExits', 'staticFrames', 'floorChecks', 'lightingHeadings'):
        result[key] = controls[key]
    assert all(v['turnWithoutFootsteps'] for v in result['audio'].values())
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    assert controls['walkModulesSha256'] == prior['walkModulesSha256']

    local = result['quay']
    starboard.quay(read, revisions, hashes, local)
    # Live room counters and key hold distances vary with wall-clock scheduling.
    for key in local.keys() - {'moving', 'rooms', 'harbour', 'panels'}:
        assert local[key] == baseline['quay'][key], key
    assert local['moving'] == dict(baseline['quay']['moving'], priorRevision=revisions[WORLD][0],
                                  serverSha256=hashes[1])
    result.update(frostwheel=runout.market_controls(read, hashes, revisions, prior),
                  client=client(folders, urls, baseline, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read), intervals=interval_controls(root, hashes, revisions),
                  walkProgress=progress['total'])
    assert result['sensitiveRoutes'] == baseline['sensitiveRoutes']
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['intervals'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'market', 'shots', 'intervals', 'browser', 'verify'))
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
            starboard.shots(root, folders[i], tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            starboard.local(root, folders, i)
        if args.suite in ('all', 'market'):
            market(root, folders, i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7280) as old, suite.serve(folders[1], root, 7283) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
