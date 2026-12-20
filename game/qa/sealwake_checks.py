"""Compare Sealwake with Tuglight on isolated publications."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from ferryman_tour_check import STOPS
from filigree_checks import ARCHIVE
from foilmark_checks import interval_controls, presentation
from frontline_render_check import write
from goldspoke_checks import stations as check_stations
from goldtrace_checks import browser, geometry
from keelson_checks import intervals
from moonwake_regression import digest, fields
from platform_tour_check import OBSERVE
from sailcloth_checks import BOTH
from undertow_regression import salt
from tuglight_checks import STAMP

BASELINE = ARCHIVE / 'tuglight/checks/regression.json'
WORLD = 'tideglass-works'


SCRIPTS = {
    'assets/worlds/tideglass-works/water-run.js': '3016174db1745450a19fe50c1b80c68750704f7f95f93f4c6ed67caf775de8ff',
    'client.js': 'fd2ba21abf698f7b224373ffb9a744bf98a4bafc1624bf317472fc6e3e99ee57',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert changes == sorted(k + suffix for k in SCRIPTS for suffix in ('', '.gz', '.br'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('07-'))
    assert len(served) == 8
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
        suite.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), files = process.argv.slice(1)
            for(const file of files){
                const moduleBytes = read(file)
                if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                    !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            }
            """, *(folders[i] / 'wwwroot' / path for path in SCRIPTS))
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas), updated=[]))


def geometry_report(read, revisions, recorded):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        assert a == b, world
        a.pop('details')
    geometry = dict(unchanged=old, totals={k: sum(r[k] for r in old.values()) for k in ('meshes', 'faces', 'instances')})
    assert geometry == recorded
    return geometry


def tour(browser, url, width, height, candidate):
    touch = width == 360
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch,
                            reduced_motion='reduce', device_scale_factor=1)
    page.set_default_timeout(18000)
    errors, records = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url + '/?world=' + WORLD, wait_until='domcontentloaded')

    def press(name):
        control = page.locator('#'+name)
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press('Enter')

    press('arda-intro-skip')
    # Pin only the renderer sample while navigation and real input retain their normal clocks.
    observer = OBSERVE.replace('const frame = draw.call', 'args[2]=1250; const frame = draw.call')
    page.evaluate(observer.replace('window.arena =',
                                   'window.tugView=this; window.travel=p.flaskTravel; '
                                   'window.checked=!!p.checkedSeal; window.arena ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key', WORLD, timeout=18000)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='tideglass-works' && window.visit?.zoom===false")
    origin, revision = page.evaluate('[visit, arena.mapRevision]')
    clue, badge = page.locator('#inspect-arrival-text'), page.locator('#inspect-ferry')
    controls = [('Send water', 'pump', False), ('Find loop', 'cord', False), ('Read gauge', 'wheel', False),
                ('Track rope', 'clamp', False), ('Drive arm', 'jam', True), ('Try again', 'clamp', False),
                ('Tow line', 'gate', False), ('Mint bars', 'blocked', True), ('Both gates', 'gate', False),
                ('Three drops', 'ready', False), ('Send pair', 'sail', False), ('Check seals', 'safe', False),
                ('Replay', 'ready', False), ('Send pair', 'sail', False), ('Rewind', 'ready', True)]
    for action, step, other in controls:
        name, x, z, text, stage = STOPS[step]
        control = 'inspect-story-other' if other else 'inspect-story'
        expect(page.locator('#' + control)).to_have_text(action)
        press(control)
        expect(clue).to_contain_text(name + ' · ')
        expect(clue).to_contain_text(text)
        expect(badge).to_have_attribute('data-stage', stage)
        assert badge.locator('.ferry-pair').is_visible() == (stage in ('load', 'tow', 'safe'))
        page.wait_for_function('([x,z])=>visit.zoom && Math.hypot(visit.x-x,visit.z-z)<1e-5', arg=[x,z])
        page.evaluate('document.fonts.ready.then(()=>true)')
        for zoom in (2, 1):
            page.wait_for_timeout(260)
            camera, travel, checked = page.evaluate('[visit, window.travel, window.checked]')
            assert travel == {'load': 0, 'tow': 1, 'safe': 1}.get(stage)
            assert checked == (candidate and stage == 'safe')
            view = page.evaluate(STAMP)
            assert camera == page.evaluate('visit') and camera['zoom'] == (zoom == 2)
            records.append(dict(action=action, name=name, stage=stage, zoom=zoom, camera=camera, travel=travel, checked=checked, **view))
            press('inspect-magnify')
            page.wait_for_function('z=>visit.zoom===z', arg=zoom == 1)
        print(width, action, records[-1]['rgba'][:8], flush=True)
    press('inspect-frontline')
    expect(badge).to_be_hidden()
    expect(page.locator('#inspect-story')).to_have_text('Send water')
    page.wait_for_function('p=>Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, touch=touch, origin=origin, revision=revision, records=records)


def explore(root, folder, i):
    with suite.serve(folder, root, 7276 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            rows = [tour(chrome, url, w, h, bool(i)) for w, h in [(360, 740), (1920, 1200)]]
            write(root / (BOTH[i] + '-explore.json'), rows)


def stations(read, recorded):
    nav = {tag: {r['world']: r for r in read(tag + '-nav')['results']} for tag in BOTH}
    result = check_stations(read, nav, {WORLD})
    assert result['beforeSha256'] == recorded['stations']['afterSha256']
    return result


def tideglass(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / (tag + '-tideglass'))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--tideglass-return', package, out + '-return.json')
        suite.invoke('dotnet', bot, '--tideglass-encounters', package, out + '-rooms.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with suite.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        rooms.result()
    suite.invoke(sys.executable, '-B', suite.QA / 'TideglassArrivals' / 'run.py', tag, package,
                 root / 'arrivals', ('Tuglight', 'Sealwake')[i])


def explore_report(read, revisions):
    old, new = (read(tag + '-explore') for tag in BOTH)
    records = []
    for a, b in zip(old, new, strict=True):
        assert [a.pop('revision'), b.pop('revision')] == revisions
        first, second = a.pop('records'), b.pop('records')
        assert a == b and len(first) == len(second) == 30
        reference = json.loads((ARCHIVE / 'tuglight/ferry' / ('320.json' if a['touch'] else '1120.json')).read_bytes())
        snapshots = []
        for before, after in zip(first, second, strict=True):
            rgba = [before.pop('rgba'), after.pop('rgba')]
            flags = [before.pop('checked'), after.pop('checked')]
            assert before == after
            safe = before['stage'] == 'safe'
            assert flags == [False, safe] and (rgba[0] != rgba[1]) == safe
            if before['stage'] in ('load', 'tow', 'safe') and before['zoom'] == 2:
                ref = reference[{'load': 'ready', 'tow': 'arrived', 'safe': 'safe'}[before['stage']]]
                assert before['camera'] == ref['pose'] and before['travel'] == ref['progress']
            snapshots.append(dict(**before, checked=flags[1], rgba=rgba if safe else rgba[0]))
        assert [r['zoom'] for r in snapshots if r['stage'] == 'safe'] == [2, 1]
        for zoom in (1, 2):
            def frames(stage):
                return [r['rgba'] for r in snapshots if r['stage'] == stage and r['zoom'] == zoom]

            # Replay and Rewind restore the load frame. Docking alone still leaves the middle seal dark.
            load, tow = frames('load'), frames('tow')
            assert len(load) == 3 and len(tow) == 2 and len(set(load)) == len(set(tow)) == 1
            assert load[0] != tow[0] and frames('safe')[0][0] == tow[0]
        records.append(dict(**a, frames=snapshots))
    assert [r['width'] for r in records] == [360, 1920]
    return dict(rendererMs=1250, reducedMotion=True, matched=56, delivery=4, poses=60, runs=records)


def circuits(read, revisions, hashes):
    rows = [read(tag + '-tideglass-return') for tag in BOTH]
    assert [r.pop('revision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    a, b = rows
    assert a == b and a['world'] == WORLD and a['tickRate'] == 60
    assert len(a['trips']) == 4 and len(a['bots']) == 2 and all(len(t['turns']) == 41 for t in a['bots'])
    assert len(a['views']) == 4 and all(len(t['views']) == 2 for t in a['views'])
    assert len(a['doorReturns']) == 32 and all(len(t['doors']) == 3 for t in a['doorReturns'])
    assert len(a['contacts']) == 4 and len(a['protections']) == 2
    for stance in a['protections']:
        assert len(stance['matrices']) == 2
        for matrix in stance['matrices']:
            assert matrix['opposingSeatsPerStart'] == 8 and matrix['lines'] == matrix['pulses'] == [0] * 8
    trips = a['trips']
    assert all(len(t['routes']) == 22 and len(t['crossings']) == 8 and len(t['sight']) == 34
               and not t['replans'] and len(t['rooms']) == 3 for t in trips)
    return dict(sha256=digest(a), crossings=32, routes=88, rooms=12, sight=136, botLegs=82,
                maxSpawnErrorM=max(t['spawnError'] for t in trips), doorReturns=96, viewReturns=8,
                openingContacts=a['contacts'], protectedStarts=256)


def arrivals(read, revisions, hashes):
    summary = read('arrivals/sealed/comparison')
    assert [p['serverSha256'] for p in summary['publications']] == hashes
    assert [p['mapRevision'] for p in summary['publications']] == revisions
    assert summary['routeCount'] == 32 and summary['samples'] == 27054 and summary['tickRate'] == 60
    assert summary['exposure']['trials'] == summary['exposure']['withContact'] == 128
    timing = summary['timing']
    assert timing['elapsedGapSeconds'] == 1.625 and timing['centralWalks']['cyan']['arrivalTicks'] == 916
    return dict(**fields(summary, 'routeCount', 'samples', 'tickRate', 'equalities'),
                contacts=summary['exposure']['trials'], exposureSha256=digest(summary['exposure']),
                timing=fields(timing, 'centralWalks', 'elapsedGapSeconds', 'approachGapSeconds', 'climbGapSeconds'))


def local_report(read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-tideglass-rooms')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-tideglass-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromJournal', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Sea-green float · 60 cm', 'Amber float · 110 cm', 'Timber crossing', 'Float Hall']
            assert steps['resumedDeckFloorMetres'] == .24 and steps['startedFromJournal']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('sealed-flasks', 'half-raised-gate'):
            rows = read(tag + '-tideglass-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 80 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(circuits=circuits(read, revisions, hashes), cover=routes, controls=controls, encounters=live,
                arrivals=arrivals(read, revisions, hashes),
                explore=explore_report(read, revisions), movingSight=views,
                visits=suite.summarise(fixed), pursuits=suite.pursuit(moving),
                openings=prior['races']['Tideglass Works'])


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    poses = stations(read, recorded)
    revisions = poses['revisions']
    result, _ = suite.gameplay(read, root, hashes, revisions, prior)
    for key, value in result.items():
        if key == 'quay':
            assert all(part == recorded[key][k] for k, part in value.items())
        else:
            assert value == recorded[key], key
    result.update(stations=poses, **presentation(root, read, folders, prior))
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), tideglass=local_report(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['tideglass']['circuits'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'geometry', 'explore', 'browser', 'salt', 'intervals', 'verify'))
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
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            tideglass(root, folders, i)
        if args.suite in ('all', 'geometry'):
            geometry(root, folders[i], i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
        if args.suite in ('all', 'explore'):
            explore(root, folders[i], i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
