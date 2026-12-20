"""Compare Runout and Eyelet gameplay on two isolated publications."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

import sailcloth_sight as sails
import sailframe_checks as suite
import starboard_sight as sight
import starboard_checks as starboard
from caprail_checks import sensitive_routes
from fanlight_checks import paired
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH, WORLD

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'runout/checks/regression.json'


def browser(root, folders, i):
    tag = BOTH[i]
    out = str(root / tag)

    def actors(url):
        suite.run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
        suite.run('detent_checks', 'capture', url, out + '-views.json')
        suite.run('bellflower_departures', url, ARCHIVE / 'wickglass', out + '-direct.json')
        if tag == 'after':
            with suite.serve(folders[0], root, 7261) as old:
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')

    with suite.serve(folders[i], root, (7260, 7263)[i]) as url, ThreadPoolExecutor(max_workers=1) as pool:
        images = pool.submit(actors, url)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('gullwing_tour_check', url, out + '-hall')
        suite.run('breakline_tour_check', url, out + '-receiver')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        suite.run('tidemark_tour_check', url, out + '-water')
        images.result()


def silhouettes(root, folders, i):
    tests, keys = sight.cases()
    ramp = sight.traverse(tests, keys)
    with suite.serve(folders[i], root, (7261, 7262)[i]) as url, sync_playwright() as pw, \
            pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=360, height=204))
        page.goto(url + '/health')
        revision = page.evaluate(sight.OPEN.replace('gyumri', WORLD))
        walks = sails.poses(page)
        # Every walk is filmed from both ends. Check the physical camera
        # positions, leaving the displayed rival at RivalMotion's sampled
        # height between server observations on a slope.
        sources = [test['camera'] for test in walks.values()]
        sources.extend(actor for test in ramp.values() for actor in (test['camera'], test['actors'][0]))
        xyz = [[actor[k] for k in ('x', 'y', 'z')] for actor in sources]
        assert all(page.evaluate(sails.VERIFY, xyz))
        assert len(walks) == 736 and len(ramp) == 17
        report = dict(revision=revision, chrome=browser.version, walks=digest(walks), ramp=digest(ramp), modes={})
        for mode in sight.MODES:
            sight.prepare(page, '360-off' if mode == 'canvas' else mode)
            sight.instrument(page, mode, 1)
            row = report['modes'][mode] = dict(walk=sight.distinct(page, walks), normal=sight.distinct(page, ramp))
            sight.instrument(page, mode, 2)
            row['zoom'] = sight.distinct(page, ramp)
            print(BOTH[i], mode, len(row['walk']), 'moving poses', flush=True)
        write(root / (BOTH[i] + '-silhouettes.json'), report)


def compare_silhouettes(read, revisions):
    before, after = [read(tag + '-silhouettes') for tag in BOTH]
    assert [before.pop('revision'), after.pop('revision')] == revisions
    assert before == after
    reference = sight.read(ARCHIVE / 'starboard/sight/after/data.json.gz')
    assert reference['revision'] == revisions[0]
    result = dict(chrome=before['chrome'], walksSha256=before['walks'], rampSha256=before['ramp'],
                  modeChecks={}, paired=0)
    for mode in sight.MODES:
        controls = reference['modes'][mode]
        records = before['modes'][mode]
        walks = records['walk']
        assert {k: v for k, v in walks.items() if k.startswith(('uphill-', 'gallery-'))} == controls['walk']
        assert records['normal'] == controls['travel']['1'] and records['zoom'] == controls['travel']['2']
        sections = result['modeChecks'][mode] = {}
        for name in ('market', 'quay', 'uphill', 'gallery', 'normal', 'zoom'):
            if name in ('normal', 'zoom'):
                tests = records[name]
                assert len(tests) == 17
            else:
                tests = {k: v for k, v in walks.items() if k.startswith(name + '-')}
                assert len(tests) == 184
            assert all(v['body'] and v['bodyHash'] and v['onBody'] for v in tests.values())
            if mode != 'canvas':
                assert all(v['colourSupportHash'] and v['colourDeltaHash'] for v in tests.values())
            sections[name] = dict(checks=len(tests), minBody=min(v['body'] for v in tests.values()),
                                  minOnBody=min(v['onBody'] for v in tests.values()), sha256=digest(tests))
            if name == 'zoom':
                sections[name]['step11'] = tests['north-11-1-SC']['body']
            result['paired'] += len(tests)
    assert result['paired'] == 2310
    return result


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    baseline = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == baseline['assemblies']['after'] and hashes[0] != hashes[1]
    controls = paired(root, *folders, {WORLD})
    stations = controls['stations']
    assert stations['beforeSha256'] == baseline['stations']['afterSha256']
    revisions = stations['revisions']
    assert all(v[0] == baseline['stations']['revisions'][k][1] for k, v in revisions.items())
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
                                  revision=revisions[WORLD][1], serverSha256=hashes[1])
    local['silhouettes'] = compare_silhouettes(read, revisions[WORLD])
    # Runout kept a single web manifest because both of its builds shared it.
    published = dict(client=dict(after=baseline['client']['sha256']))
    result.update(client=starboard.client(folders, urls, published, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read),
                  walkProgress=progress['total'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], local['silhouettes']['paired'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', choices=('all', 'native', 'local', 'shots', 'silhouettes', 'browser', 'verify'),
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
        if args.suite in ('all', 'local'):
            starboard.local(root, folders, i)
        if args.suite in ('all', 'silhouettes'):
            silhouettes(root, folders, i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7260) as old, suite.serve(folders[1], root, 7263) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
