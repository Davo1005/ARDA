"""Compare Eyelet and Windlass gameplay on two isolated publications."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree

from playwright.sync_api import sync_playwright

import typebar_smoke
import runout_sweep
import sailcloth_sight as sails
import sailframe_checks as suite
import starboard_sight as sight
import starboard_checks as starboard
from caprail_checks import sensitive_routes
from fanlight_checks import paired
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH, WORLD
from tiller_checks import client
from typebar_trace import load_visit

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'eyelet/checks/regression.json'


def browser(root, folders, i):
    tag = BOTH[i]
    out = str(root / tag)

    def actors(url):
        suite.run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
        suite.run('detent_checks', 'capture', url, out + '-views.json')
        suite.run('bellflower_departures', url, ARCHIVE / 'wickglass', out + '-direct.json')
        if tag == 'after':
            with suite.serve(folders[0], root, 7271) as old:
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')

    with suite.serve(folders[i], root, (7270, 7273)[i]) as url, ThreadPoolExecutor(max_workers=1) as pool:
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
    with suite.serve(folders[i], root, (7271, 7272)[i]) as url, sync_playwright() as pw, \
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


def intervals(root, package, tag):
    # Tiller's eastern clock replay is independent. Use the archived Runout
    # visitor here for the earlier Ink Junction and Frostwheel approaches.
    folder = root / (tag + '-typebar')
    folder.mkdir(exist_ok=True)
    project = ElementTree.parse(suite.QA / 'wheeltrack_checks.csproj')
    code = folder / 'Visitor.cs'
    anchor = 'var mode = args[2];'
    probe = 'if (mode == "trace") await TypebarGeometry.Check(Path.Combine(publication, "wwwroot"));'
    driver = typebar_smoke.driver()
    assert driver.count(anchor) == 1
    code.write_text(driver.replace(anchor, anchor + '\n' + probe), encoding='utf8')
    project.find('.//Compile').set('Include', str(code) + ';' + str(suite.QA / 'typebar_geometry.cs'))
    build = folder / 'Visitor.csproj'
    project.write(build, encoding='utf-8')
    suite.invoke('dotnet', 'build', build, '-c', 'Release', '--artifacts-path', folder / 'obj',
                 '-p:GameDir=' + str(package), '-o', folder / 'bin', '--nologo', '-v:q')
    for mode in ('trace', 'rates', 'offsets'):
        suite.invoke('dotnet', folder / 'bin/BotNavigationChecks.dll', package, folder / (mode + '.json'), mode)
    saved = runout_sweep.WORK
    try:
        runout_sweep.WORK = root / 'frostwheel'
        runout_sweep.build(tag, package)
    finally:
        runout_sweep.WORK = saved


def interval_controls(root, hashes, revisions):
    archive = ARCHIVE / 'runout'
    history = json.loads((archive / 'checks/regression.json').read_bytes())
    result = {}
    # The original Typebar records predate the 16 earlier Cyan 6 arrivals.
    # Pin Runout's replacement traces and also replay the original wall probe.
    reports = {}
    for mode, total in [('trace', None), ('rates', 1184), ('offsets', 444)]:
        a, b = [load_visit(root / (tag + '-typebar') / (mode + '.json')) for tag in BOTH]
        assert [a['server'], b['server']] == hashes
        assert [a['mapRevision'], b['mapRevision']] == revisions['melbourne']
        assert dict(a, server=hashes[1]) == b, mode
        reports[mode] = b
        if total is None:
            continue
        trials = b['trials']
        key = 'typebar-' + mode
        assert len(trials) == total and digest(trials) == history['intervals'][key]['sha256']
        assert all(runout_sweep.wide.safe(v) for v in trials)
        result[key] = dict(visits=total, steps=sum(v['tick'] + 1 for v in trials), sha256=digest(trials))
    typebar_smoke.verify(reports['offsets'], 'offsets', 444, reports['trace'])
    c6 = [[t['phase'], t['fixedYaw'], t['elapsedMs']] for t in reports['rates']['trials']
          if t['name'] == 'c6/frontline-deck' and t['schedule'] == 3]
    assert c6 == [[p, f, end] for p, f, _, end in history['intervals']['typebar-rates']['c6']]
    result['typebar-rates']['c6'] = c6

    # Reconstruct the released trials from the archive's original rows and
    # compact replacements. Compare every heading, plan, sample hash and time.
    changes = load_visit(archive / 'sweep/changes.json.gz')
    for mode, total in [('rates', 4736), ('stress', 25344)]:
        reference = load_visit(archive / 'sweep' / f'before-{mode}.json.gz')
        for index, replacement in changes[mode]['rows']:
            reference['trials'][index] = replacement
        for i, tag in enumerate(BOTH):
            actual = load_visit(root / 'frostwheel' / f'{tag}-{mode}.json')
            assert actual == dict(reference, server=hashes[i], mapRevision=revisions['montreal'][i]), (tag, mode)
        rows = reference['trials']
        trials = [r.get('trial', r) for r in rows]
        assert len(rows) == total and all(runout_sweep.wide.safe(v) for v in trials)
        gap = max(runout_sweep.final_gap(v) for v in trials)
        assert gap < 75
        result['runout-' + mode] = dict(visits=len(rows), steps=sum(v['counts']['steps'] for v in trials),
                                        sha256=digest(rows), maxFinalGapMm=gap)
    selected = {f"{r['longMs']}/{r['lastMs']}": r['trial']['elapsedMs'] for r in rows
                if r['trial']['name'] == runout_sweep.A2 and not r['trial']['fixedYaw'] and r['phase'] == 0
                and (r['longMs'], r['lastMs']) in runout_sweep.FOCUS}
    assert selected == {'94/60': 10993, '99/54': 11169}
    result['runout-stress']['amberTwoMs'] = selected
    return result


def masks(read, revisions, history):
    a, b = [read(tag + '-silhouettes') for tag in BOTH]
    assert a == b and revisions == [a['revision']] * 2
    assert a['walks'] == history['walksSha256'] and a['ramp'] == history['rampSha256']
    assert a['chrome'] == history['chrome'] and a['modes'].keys() == history['modeChecks'].keys()
    total = 0
    for mode, groups in history['modeChecks'].items():
        entries = a['modes'][mode]
        for key, section in groups.items():
            rows = entries[key] if key in ('normal', 'zoom') else {
                name: data for name, data in entries['walk'].items() if name.startswith(key + '-')}
            assert len(rows) == section['checks'] and digest(rows) == section['sha256']
            assert all(r['body'] and r['onBody'] for r in rows.values())
            total += len(rows)
    assert total == history['paired'] == 2310
    return dict(paired=total, chrome=a['chrome'], sha256=digest(a))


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
    local['silhouettes'] = masks(read, revisions[WORLD], baseline['quay']['silhouettes'])
    result.update(client=client(folders, urls, baseline, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read), intervals=interval_controls(root, hashes, revisions),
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
    parser.add_argument('--suite', choices=('all', 'native', 'local', 'shots', 'intervals', 'silhouettes', 'browser', 'verify'),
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
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'silhouettes'):
            silhouettes(root, folders, i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7270) as old, suite.serve(folders[1], root, 7273) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
