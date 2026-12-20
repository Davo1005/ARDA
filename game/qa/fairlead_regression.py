"""Compare the Undertow and Fairlead publications on all 24 worlds."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import runout_checks as runout
import sailframe_checks as suite
import starboard_checks as starboard
from caprail_checks import sensitive_routes
from fallboard_checks import ARCHIVE, browser, client, market
from fanlight_checks import paired
from keelson_checks import intervals
from frontline_render_check import write
from moonwake_regression import digest
from nightferry_routes import payload
from sailcloth_checks import BOTH, WORLD
from undertow_regression import interval_controls, salt
from windlass_checks import masks, silhouettes

BASELINE = ARCHIVE / 'undertow/regression/regression.json'


def salt_report(root, hashes, revisions, expected):
    for tag, binary, revision in zip(BOTH, hashes, revisions['salt-archive'], strict=True):
        work = root / ('salt-' + tag)
        shelf = json.loads((work / 'sealed' / (tag + '-shelf.json')).read_bytes())
        clock = json.loads((work / 'clock.json').read_bytes())
        assert shelf['serverSha256'] == clock['assembly'] == binary
        assert shelf['mapRevision'] == clock['mapRevision'] == revision
        assert payload(shelf) == expected['shelfSha256']
        # Compare each trajectory, turn and arrival while excluding machine timing.
        orders = [{key: row[key] for key in ('hz', 'order', 'steps', 'contacts', 'plans',
                                             'plannedAt', 'touchedAt', 'trace')} for row in clock['reports']]
        assert orders == expected['orders']
    return expected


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
    history = json.loads((ARCHIVE / 'eyelet/checks/regression.json').read_bytes())
    local['silhouettes'] = masks(read, revisions[WORLD], history['quay']['silhouettes'])
    result.update(frostwheel=runout.market_controls(read, hashes, revisions, prior),
                  client=client(folders, urls, baseline, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read), intervals=interval_controls(root, hashes, revisions),
                  walkProgress=progress['total'])
    assert result['sensitiveRoutes'] == baseline['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, baseline['salt'])
    market_result = result['frostwheel']
    for key in market_result.keys() - {'activeRooms', 'walks', 'moving'}:
        assert market_result[key] == baseline['frostwheel'][key], key
    assert market_result['moving'] == dict(baseline['frostwheel']['moving'], serverSha256=hashes[1])
    assert local['silhouettes'] == baseline['quay']['silhouettes']
    for mode, item in result['intervals'].items():
        assert item['sha256']['before'] == baseline['intervals'][mode]['sha256']['after']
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
