"""Steering regression on all 24 worlds, with Quay, Ink Junction and Frostwheel controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import sailframe_checks as suite
import spoke_checks
import spoke_smoke
import starboard_checks as starboard
from caprail_checks import sensitive_routes
from fanlight_checks import paired
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH, WORLD

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'starboard/checks/regression.json'


def intervals(root, package, tag):
    spoke_checks.intervals(root, package, tag)
    spoke_smoke.capture(package, root / (tag + '-spoke'))


def client(folders, urls, baseline, prior, revisions):
    files = suite.manifest(folders[0])
    assert files == suite.manifest(folders[1]) and digest(files) == baseline['client']['after']
    assert len(files) == baseline['client']['files']
    served = baseline['client']['atlas']['served'] | {
        starboard.SCRIPT: baseline['client']['changed'][starboard.SCRIPT][1]}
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


def interval_controls(read, hashes, revisions):
    result = spoke_checks.ink_controls(read, hashes, revisions)
    # Compare with the released Frostwheel schedules, including all earlier
    # arrivals retained in Spoke. The 2,992 Freewheel clocks are a subset.
    history = ARCHIVE / 'spoke'
    for mode, archive, count in [('rates', 'traces/after-rates.json.gz', 4736),
                                 ('stress', 'intervals/after.json.gz', 25344)]:
        prior = spoke_smoke.read(history / archive)
        rows = prior['trials']
        assert len(rows) == count
        assert revisions['montreal'] == [prior['mapRevision']] * 2
        for i, tag in enumerate(BOTH):
            data = read(f'{tag}-spoke/{mode}')
            assert data == dict(prior, server=hashes[i]), (tag, mode)
        visits = [r.get('trial', r) for r in rows]
        assert all(spoke_smoke.safe(v) for v in visits)
        result['spoke-' + mode] = dict(visits=count, steps=sum(v['tick'] + 1 for v in visits),
                                       sha256=digest(rows))
    return result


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
    result.update(client=client(folders, urls, baseline, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read), intervals=interval_controls(read, hashes, revisions),
                  walkProgress=progress['total'])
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
    parser.add_argument('--suite', choices=('all', 'native', 'local', 'shots', 'intervals', 'browser', 'verify'),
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
            starboard.shots(root, folders[i], tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            starboard.local(root, folders, i)
        if args.suite in ('all', 'browser'):
            starboard.browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
