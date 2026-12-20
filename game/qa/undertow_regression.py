"""Compare the Glasswing and Undertow publications on all 24 worlds."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import fallboard_sweep
import runout_checks as runout
import sailframe_checks as suite
import starboard_checks as starboard
from caprail_checks import sensitive_routes
from fallboard_checks import ARCHIVE, browser, client, market
from fanlight_checks import paired
from keelson_checks import intervals
from frontline_render_check import write
from moonwake_regression import digest
from nightferry_routes import payload, ss, tw
from sailcloth_checks import BOTH, WORLD
from windlass_checks import masks, silhouettes

BASELINE = ARCHIVE / 'glasswing/checks/regression.json'


def interval_controls(root, hashes, revisions):
    archive = fallboard_sweep.read(fallboard_sweep.HERE / 'comparison.json')
    result = {}
    matrix = {}
    for mode, group, total in [('rates', 'main', 4736), ('stress', 'matrix', 25344), ('probe', 'probes', 8640)]:
        before, after = [fallboard_sweep.read(root / 'frostwheel' / f'{tag}-{mode}.json') for tag in BOTH]
        assert [before['server'], after['server']] == hashes
        assert [before['mapRevision'], after['mapRevision']] == revisions[runout.MARKET]
        # Require complete observations, including each trajectory and the underlying schedule.
        assert before == dict(after, server=hashes[0]), mode
        receipts = dict(zip(BOTH, map(fallboard_sweep.receipt, (before, after))))
        # Fallboard and Glasswing have different assemblies. Compare the archived
        # record with its original server identifier after checking both live hashes.
        reference = dict(before, server=archive['builds']['after']['server'])
        assert fallboard_sweep.receipt(reference) == archive['digests']['after-' + mode]
        if mode == 'rates':
            rows = after['trials']
        elif mode == 'stress':
            matrix = fallboard_sweep.identify(after)
            rows = list(matrix.values())
        else:
            rows = list(fallboard_sweep.probes(after, matrix).values())
        geometry = fallboard_sweep.geometry(rows)
        assert geometry == archive['geometry']['after'][group]
        assert geometry['visits'] == total and not geometry['contacts']
        result[mode] = dict(identical=total, sha256=receipts, contacts=0, steps=geometry['steps'],
                            maxFinalMm=geometry['maxFinalMm'])
    sample = fallboard_sweep.focus(matrix[fallboard_sweep.A2, 100, 63, 5, False])
    assert sample == archive['focus']['a2-100-63-p5']['after']
    result['stress']['amberTwo'] = sample
    return result


def salt(root, package, tag):
    work = root / ('salt-' + tag)
    ss.WORK = work
    ss.LEDGER = work / 'sealed'
    ss.LEDGER.mkdir(parents=True, exist_ok=True)
    ss.boundaries(package)
    ss.driver('shelf', tag, package)
    exe = tw.build(work / 'clock', package, [suite.QA / 'undertow_checks.cs'])
    suite.invoke('dotnet', exe, package, work / 'clock.json')


def salt_report(root, hashes, revisions):
    reference = json.loads((ARCHIVE / 'undertow/checks/regression.json').read_bytes())
    assert reference['assembly'] == hashes[0] and revisions['salt-archive'] == [reference['revision']] * 2
    # Validate the route records independently of wall-clock measurements.
    def orders(data):
        return [{k: r[k] for k in ('hz', 'order', 'steps', 'contacts', 'plans', 'plannedAt', 'touchedAt', 'trace')}
                for r in data['reports']]

    expected = orders(reference['timings'])
    for i, tag in enumerate(BOTH):
        work = root / ('salt-' + tag)
        shelf = json.loads((work / 'sealed' / (tag + '-shelf.json')).read_bytes())
        clock = json.loads((work / 'clock.json').read_bytes())
        assert shelf['serverSha256'] == clock['assembly'] == hashes[i]
        assert shelf['mapRevision'] == clock['mapRevision'] == reference['revision']
        assert payload(shelf) == reference['comparisons']['shelf']
        assert orders(clock) == expected
    return dict(shelf=reference['shelf'], orders=expected, shelfSha256=reference['comparisons']['shelf'])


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

    # Keelson is the last archive with the additional live rooms in these two worlds.
    local_reference = json.loads((ARCHIVE / 'keelson/checks/regression.json').read_bytes())
    local = result['quay']
    for key, expected in baseline['quay'].items():
        assert local[key] == expected, key
    starboard.quay(read, revisions, hashes, local)
    # Live room counters and key hold distances vary with wall-clock scheduling.
    for key in local.keys() - {'moving', 'rooms', 'harbour', 'panels'}:
        assert local[key] == local_reference['quay'][key], key
    assert local['moving'] == dict(local_reference['quay']['moving'], priorRevision=revisions[WORLD][0],
                                  serverSha256=hashes[1])
    history = json.loads((ARCHIVE / 'eyelet/checks/regression.json').read_bytes())
    local['silhouettes'] = masks(read, revisions[WORLD], history['quay']['silhouettes'])
    result.update(frostwheel=runout.market_controls(read, hashes, revisions, prior),
                  client=client(folders, urls, baseline, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read), intervals=interval_controls(root, hashes, revisions),
                  walkProgress=progress['total'])
    assert result['sensitiveRoutes'] == baseline['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions)
    market_result = result['frostwheel']
    for key in market_result.keys() - {'activeRooms', 'walks', 'moving'}:
        assert market_result[key] == local_reference['frostwheel'][key], key
    assert market_result['moving'] == dict(local_reference['frostwheel']['moving'], serverSha256=hashes[1])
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
        'all', 'native', 'local', 'market', 'shots', 'intervals', 'silhouettes', 'browser', 'salt', 'verify'))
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
        if args.suite in ('all', 'shots'):
            starboard.shots(root, folders[i], tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            starboard.local(root, folders, i)
        if args.suite in ('all', 'market'):
            market(root, folders, i)
        if args.suite in ('all', 'silhouettes'):
            silhouettes(root, folders, i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7280) as old, suite.serve(folders[1], root, 7283) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
