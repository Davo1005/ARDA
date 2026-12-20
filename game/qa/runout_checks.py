"""Check the published Runout server against Tiller and its recorded gameplay."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree

import sailframe_checks as suite
import typebar_smoke
import starboard_checks as starboard
import tiller_clocks
from caprail_checks import sensitive_routes
from fanlight_checks import paired
from freewheel_checks import WORLD as MARKET, frostwheel
from frontline_render_check import write
from moonwake_regression import digest
from sailcloth_checks import BOTH, WORLD
from typebar_trace import load_visit

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'tiller/checks/regression.json'


def intervals(root, package, tag):
    # Use Typebar's native visitor unchanged. Its original timing assertions
    # do not allow the earlier C6 arrivals checked in ink_controls below.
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
    tiller_clocks.capture(root / (tag + '-tiller'), package)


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

    with ThreadPoolExecutor(max_workers=1) as pool, suite.serve(package, root, (7257, 7258)[i]) as url:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', MARKET, '--channel', 'chrome',
                  '--evidence', root / (tag + '-market'))
        suite.run('spokeline_tour_check', url, root / (tag + '-medics'))
        if tag == 'after':
            with suite.serve(folders[0], root, 7257) as old:
                suite.run('frostwheel_trail_check', old, url, root / 'trail.json')
        rooms.result()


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


def ink_controls(read, hashes, revisions):
    tapes = [read(tag + '-typebar/trace') for tag in BOTH]
    assert tapes[1] == dict(tapes[0], server=hashes[1])
    result = {}
    for mode, total in [('rates', 1184), ('offsets', 444)]:
        old, new = [read(tag + '-typebar/' + mode) for tag in BOTH]
        for i, record in enumerate((old, new)):
            for data in (tapes[i], record):
                assert data['server'] == hashes[i] and data['mapRevision'] == revisions['melbourne'][i]
        recorded = load_visit(ARCHIVE / 'typebar/traces' / ('after-' + mode + '.json.gz'))
        assert old == dict(recorded, server=hashes[0], mapRevision=revisions['melbourne'][0])
        assert new == dict(old, server=hashes[1], trials=new['trials'])
        assert len(old['trials']) == total
        typebar_smoke.verify(old, mode, total, tapes[0])
        rows = new['trials']
        report = result['typebar-' + mode] = dict(visits=total, steps=sum(r['tick'] + 1 for r in rows),
                                                   sha256=digest(rows))
        if mode == 'offsets':
            assert rows == old['trials']
            continue
        faster = []
        for a, b in zip(old['trials'], rows, strict=True):
            if a == b:
                continue
            assert a['name'] == 'c6/frontline-deck' and a['schedule'] == 3 and a['offsetMm'] == a['hz'] == 0
            assert 0 <= b['miss'] < a['miss'] < .075
            assert b == dict(a, tick=a['tick'] - 4, elapsedMs=a['elapsedMs'] - 212, trajectory=b['trajectory'],
                             counts=dict(a['counts'], steps=a['counts']['steps'] - 4), miss=b['miss'])
            faster.append([a['phase'], a['fixedYaw'], a['elapsedMs'], b['elapsedMs']])
        assert len(faster) == 16 and {(r[0], r[1]) for r in faster} == {
            (phase, fixed) for phase in range(8) for fixed in (False, True)}
        assert report['sha256'] == '721fb4061d69db3381942148a798406fbae2d46796e2048cfb14b9df15c81eec'
        report.update(earlier=16, identical=total - 16, savedMs=212, c6=faster,
                      columns=['phase', 'fixedYaw', 'beforeMs', 'afterMs'])
    return result


def interval_controls(read, hashes, revisions):
    result = ink_controls(read, hashes, revisions)
    before, after = [read(tag + '-tiller/raw') for tag in BOTH]
    assert before == load_visit(ARCHIVE / 'tiller/traces/clocks-after.json.gz')
    summary = tiller_clocks.compare(before, after)
    assert summary['servers'] == hashes and revisions[WORLD] == [summary['revision']] * 2
    assert not summary['later'] and summary['visits'] == 25600
    # Tiller clocks can now settle sooner at the last waypoint. Preserve
    # each assigned path, arrival, wall history and longest pause.
    changed = {}
    equal = 0
    gains = []
    for a, b in zip(before['trials'], after['trials'], strict=True):
        assert dict(a, tick=b['tick'], ms=b['ms'], miss=b['miss']) == b
        assert b['tick'] <= a['tick'] and b['miss'] < .8
        if a == b:
            continue
        entry = changed.setdefault(a['id'], dict(earlier=0, distanceOnly=0))
        if a['ms'] == b['ms']:
            assert a['tick'] == b['tick']
            equal += 1
            entry['distanceOnly'] += 1
        else:
            assert a['tick'] > b['tick']
            gains.append(a['ms'] - b['ms'])
            entry['earlier'] += 1
    assert summary['earlier'] == len(gains) == 688 and equal == 368
    assert digest(after['trials']) == '9e2a32b2f6ba15eb4d27c0c01b09cb901cc97668c18b7d6fcdefe5ab0f82f604'
    summary.update(identical=summary['equal'] - equal, distanceOnly=equal, changedBySeat=changed,
                   savedMs=[min(gains), max(gains)], sha256=digest(after['trials']),
                   maxMissM=max(v['miss'] for v in after['trials']))
    result['tiller'] = summary
    return result


def market_controls(read, hashes, revisions, prior):
    def market_read(name):
        # The two guide and encounter suites write to separate locations.
        return read(name.replace('-walk/', '-market/').replace('-rooms', '-market-rooms'))

    ice = json.loads((ARCHIVE / 'icebound/checks/regression.json').read_bytes())
    rev = revisions[MARKET]
    result = frostwheel(market_read, hashes, rev[0], ice)
    for key, field, source, count, summarise in [
        ('visits', 'motion', 'visits', 112, suite.summarise), ('chase', 'chase', 'runs', 16, suite.pursuit)
    ]:
        rows = [v for v in read('after-' + field)[source] if v['world'] == MARKET]
        assert len(rows) == count
        result[key] = summarise(rows)
        second = [v for v in rows if v['slot'] == 1 and v.get('target') in (None, 'opposing-spawn')]
        assert len(second) == 2
        result[key]['seatTwo'] = second
    result['openings'] = prior['races']['Frostwheel']
    result['cover'] = next(w for w in read('after-routes')['worlds'] if w['world'] == MARKET)
    sight = result['moving'] = read('market-sight')
    assert [sight['priorRevision'], sight['revision']] == rev
    assert sight['samples'] == 92160 and sight['serverSha256'] == hashes[1]
    assert not any(sight[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert sight['unchangedVisible'] == sum(prior['movingSight']['byLane'][MARKET + '/' + side]['visible']
                                            for side in ('AB', 'BA'))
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
    result.update(frostwheel=market_controls(read, hashes, revisions, prior),
                  client=client(folders, urls, baseline, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read), intervals=interval_controls(read, hashes, revisions),
                  walkProgress=progress['total'])
    assert result['sensitiveRoutes'] == baseline['sensitiveRoutes']
    assert result['intervals']['typebar-offsets'] == baseline['intervals']['typebar-offsets']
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
    parser.add_argument('--suite', choices=('all', 'native', 'local', 'market', 'shots', 'intervals', 'browser', 'verify'),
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
        if args.suite in ('all', 'market'):
            market(root, folders, i)
        if args.suite in ('all', 'browser'):
            starboard.browser(root, folders, i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
