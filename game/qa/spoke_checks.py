"""Spoke controls on both published servers and all 24 maps."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import caprail_checks as cap
import sailframe_checks as suite
import typebar_smoke
from freewheel_checks import frostwheel, WORLD
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH
from typebar_trace import load_visit

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'caprail/checks/regression.json'


def encounters(root, package, tag):
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    binary = 'PrismYard.Server.dll'
    assert (bot.parent / binary).read_bytes() == (package / binary).read_bytes()
    for check, result in [('return', 'frostwheel'), ('encounters', 'rooms')]:
        suite.invoke('dotnet', bot, '--frostwheel-' + check, package, root / f'{tag}-{result}.json')


def browser(root, folders, i):
    tag = BOTH[i]
    # The harbour and the market use separate Chrome processes and profiles.
    # Run the routes concurrently. Neither suite samples frame durations.
    with suite.serve(folders[i], root, (7256, 7259)[i]) as url, ThreadPoolExecutor(max_workers=1) as pool:
        harbour = pool.submit(suite.chrome, url, root, tag)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome',
                  '--evidence', root / (tag + '-market'))
        suite.run('spokeline_tour_check', url, root / (tag + '-medics'))
        if tag == 'after':
            with suite.serve(folders[0], root, 7256) as old:
                suite.run('frostwheel_trail_check', old, url, root / 'trail.json')
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')
        harbour.result()


def intervals(root, package, tag):
    out = root / (tag + '-typebar')
    out.mkdir(exist_ok=True)
    typebar_smoke.check(package, out)


def ink_controls(read, hashes, revisions):
    result = {}
    for mode, total in (('rates', 1184), ('offsets', 444)):
        archive = load_visit(ARCHIVE / 'typebar/traces' / f'after-{mode}.json.gz')
        rows = archive['trials']
        assert len(rows) == total and all(r['arrived'] and not r['contacts'] and not r['footing'] for r in rows)
        for i, tag in enumerate(BOTH):
            replay = read(f'{tag}-typebar/{mode}')
            assert replay['server'] == hashes[i] and replay['mapRevision'] == revisions['melbourne'][i]
            assert all(replay[k] == archive[k] for k in archive.keys() - {'server', 'mapRevision'})
        result['typebar-' + mode] = dict(visits=total, steps=sum(r['tick'] + 1 for r in rows), sha256=digest(rows))
    return result


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    def market(name):
        # The earlier Frostwheel fixture expects its own guide under *-walk.
        # Keep that separate here from the Caprail loft return.
        return read(name.replace('-walk/', '-market/'))

    baseline = json.loads(BASELINE.read_bytes())
    sail = json.loads(cap.BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    ice = json.loads((ARCHIVE / 'icebound/checks/regression.json').read_bytes())
    assert sha256(cap.BASELINE.read_bytes()).hexdigest() == baseline['referenceSha256']
    assert sha256(suite.REFERENCE.read_bytes()).hexdigest() == sail['referenceSha256']
    hashes = [sha256((package / 'PrismYard.Server.dll').read_bytes()).hexdigest() for package in folders]
    assert hashes[0] == baseline['assemblies']['after'] and hashes[1] != hashes[0]
    client, revisions = cap.check_clients(folders, urls, sail, prior)
    result, nav = suite.gameplay(read, root, hashes, revisions, prior)
    result.update(cap.display(read, root, folders, nav, prior))
    result.update(client=client, sensitiveRoutes=cap.sensitive_routes(read))
    for key in result.keys() - {'audio', 'harbour'}:
        assert result[key] == baseline[key], key

    local = frostwheel(market, hashes, revisions[WORLD][0], ice)
    for key in ('visits', 'chase'):
        field = 'motion' if key == 'visits' else 'chase'
        source = 'visits' if key == 'visits' else 'runs'
        rows = [v for v in read('after-' + field)[source] if v['world'] == WORLD]
        assert len(rows) == (112 if key == 'visits' else 16)
        local[key] = suite.summarise(rows) if key == 'visits' else suite.pursuit(rows)
        local[key]['seatTwo'] = [v for v in rows if v['slot'] == 1 and v.get('target') in (None, 'opposing-spawn')]
        assert len(local[key]['seatTwo']) == 2
    local['openings'] = prior['races']['Frostwheel']
    local['sight'] = {k: v for k, v in prior['movingSight']['byLane'].items() if k.startswith(WORLD + '/')}
    intervals = ink_controls(read, hashes, revisions)
    assert all(v == baseline['intervals'][k] for k, v in intervals.items())
    result.update(referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), assemblies=dict(zip(BOTH, hashes)),
                  intervals=intervals, frostwheel=local)
    output = root / 'verified'
    output.mkdir(exist_ok=True)
    write(output / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], intervals)


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', choices=('all', 'native', 'encounters', 'browser', 'intervals', 'verify'),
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
        if args.suite in ('all', 'encounters'):
            encounters(root, folders[i], tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
