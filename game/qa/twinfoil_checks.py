"""Compare Twinfoil with Sealwake on isolated publications."""
import argparse
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image, ImageChops
from playwright.sync_api import expect, sync_playwright

import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from kitewire_tour_check import STAGES, STOPS
from filigree_checks import ARCHIVE
from foilmark_checks import GEOMETRY as ASSEMBLER, interval_controls, presentation
from frontline_render_check import write
from goldspoke_checks import stations as check_stations
from goldtrace_checks import browser
from keelson_checks import intervals
from moonwake_regression import digest, fields
from platform_tour_check import OBSERVE
from sailcloth_checks import BOTH
from undertow_regression import salt
from tuglight_checks import STAMP

BASELINE = ARCHIVE / 'sealwake/checks/regression.json'
WORLD = 'opal-viaduct'


SCRIPTS = {
    'assets/worlds/opal-viaduct/waypost.js': '029378311a23d88a2f55568271b4b8e927e86f6bb4a3a792ead43cda77c00615',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert changes == sorted(k + suffix for k in SCRIPTS for suffix in ('', '.gz', '.br'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('09-'))
    assert len(served) == 7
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


# Reuse the Foilmark browser scene assembler. Keep per-mesh details on the map under study.
GEOMETRY = ASSEMBLER.replace("'salt-archive'", "'opal-viaduct'")


def geometry(root, package, i):
    rows = {}
    keys = json.loads((package / 'wwwroot/assets/frontlines.json').read_bytes())
    with suite.serve(package, root, 7268 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            for world in keys:
                rows[world] = page.evaluate(GEOMETRY, world)
    assert len(rows) == 24
    write(root / (BOTH[i] + '-geometry.json'), rows)


def geometry_report(read, revisions, recorded):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = recorded['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None), world
        if world != WORLD:
            assert a == b, world
            a.pop('details')
    a, b = old.pop(WORLD), new.pop(WORLD)
    changed, = [(x, y) for x, y in zip(a.pop('details'), b.pop('details'), strict=True) if x != y]
    assert changed[0][:2] == ['waypost-cues', 425] and changed[1][:2] == ['waypost-cues', 429]
    assert a['meshes'] == 34 and a['faces'] == 17687 and b['faces'] == 17691
    assert a == dict(b, faces=a['faces'], data=a['data'])
    return dict(unchanged=old, changedMesh=changed, before=a, after=b,
                totals={k: sum(r[k] for r in old.values()) for k in ('meshes', 'faces', 'instances')})


def tour(browser, url, width, height, out):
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
                                   'window.tugView=this; window.kite=p.kite??null; window.arena ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key', WORLD, timeout=18000)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='opal-viaduct' && window.visit?.zoom===false")
    origin, revision = page.evaluate('[visit, arena.mapRevision]')
    clue = page.locator('#inspect-arrival-text')
    route = {'van': (-9.916, -16.105, 'broken rail'), 'gate': (4.37, -19.84, 'flies over'),
             'ticket': (.65, 0, 'holes'), 'pair': (.9, -10.08, 'Two punches'),
             'path': (-.65, 5.5, 'gold arrow'), 'car': (14.45, 22, 'passengers take')}
    controls = [('Find the kite', 'van', 0), ('Gate', 'gate', 1), ('Kite', 'ticket', 1), ('Two', 'pair', 1),
                ('Under', 'path', 0), ('Car', 'car', 0), ('Fly signal', 'bench', 2), ('Teal', 'teal', 0),
                ('Gold', 'gold', 1), ('Vane', 'vane', 0), ('Fly', 'launch', 0), ('Left', 'stall', 0),
                ('Right', 'soar', 1), ('Moon', 'hint', 0), ('Star', 'safe', 1), ('Again', 'bench', 0)]
    for action, step, choice in controls:
        x, z, text = route[step] if step in route else STOPS[step][:3]
        control = ('inspect-story', 'inspect-story-other', 'inspect-thread')[choice]
        expect(page.locator('#' + control)).to_have_text(action)
        press(control)
        expect(clue).to_contain_text(text)
        page.wait_for_function("""([x,z,flight])=>visit.zoom && Math.hypot(visit.x-x,visit.z-z)<1e-5
                                && (window.kite?.stage??null)===flight""", arg=[x, z, STAGES.get(step)])
        page.evaluate('document.fonts.ready.then(()=>true)')
        for zoom in (2, 1):
            page.wait_for_timeout(260)
            camera, kite = page.evaluate('[visit, window.kite]')
            assert (kite['stage'] if kite else None) == STAGES.get(step)
            assert not kite or kite['still']
            view = page.evaluate(STAMP)
            data = page.evaluate("window.tugView.canvas.toDataURL('image/png').split(',')[1]")
            (out / f"{width}-{len(records)}.png").write_bytes(b64decode(data))
            assert camera == page.evaluate('visit') and camera['zoom'] == (zoom == 2)
            records.append(dict(action=action, step=step, zoom=zoom, camera=camera, **view))
            press('inspect-magnify')
            page.wait_for_function('z=>visit.zoom===z', arg=zoom == 1)
        print(width, action, records[-1]['rgba'][:8], flush=True)
    press('inspect-frontline')
    expect(page.locator('#inspect-story')).to_have_text('Find the kite')
    page.wait_for_function('p=>Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, touch=touch, origin=origin, revision=revision, records=records)


def explore(root, folder, i):
    with suite.serve(folder, root, 7276 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            out = root / (BOTH[i] + '-explore')
            out.mkdir(exist_ok=True)
            rows = [tour(chrome, url, w, h, out) for w, h in [(360, 740), (1920, 1200)]]
            write(root / (BOTH[i] + '-explore.json'), rows)


def stations(read, recorded):
    nav = {tag: {r['world']: r for r in read(tag + '-nav')['results']} for tag in BOTH}
    result = check_stations(read, nav, {WORLD})
    assert result['beforeSha256'] == recorded['stations']['afterSha256']
    return result


def opal(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / (tag + '-opal'))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--opal-return', package, out + '-return.json')
        suite.invoke('dotnet', bot, '--opal-sight', package, out + '-rays.json')
        suite.invoke('dotnet', bot, '--opal-encounters', package, out + '-rooms.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with suite.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        suite.run('waypost_tour_check', url, out + '-tour')
        rooms.result()
    suite.invoke(sys.executable, '-B', suite.QA / 'OpalArrivals' / 'run.py', tag, package,
                 root / 'arrivals', ('Sealwake', 'Twinfoil')[i])


def shoulders(delta, row):
    # The two close-ups face opposite ends of post 30, square to the recessed foil.
    camera = row['camera']
    assert camera['x'] == .9 and not camera['crouch'] and row['step'] in ('pair', 'gold')
    width, height = delta.size
    depth = abs(camera['z'] + 6) - .4925 * .8 - 3 * .0014
    scale = min(.77 * width, height * 1.25) * row['zoom'] / depth
    cx, cy = width / 2, height / 2 - scale * (1.447 - 1.33 - camera['y'])
    low, high = .078 * scale, .1765 * scale
    bands = [0, 0]
    left, top, right, bottom = delta.getbbox()
    for y in range(top, bottom):
        for x in range(left, right):
            if not delta.getpixel((x, y)):
                continue
            # A pixel covers half a pixel each side of its centre.
            assert abs(x + .5 - cx) <= .062 * scale + .5
            assert low - .5 <= abs(y + .5 - cy) <= high + .5
            bands[int(y + .5 > cy)] += 1
    assert min(bands) > 0
    return bands


def explore_report(root, read, revisions):
    old, new = (read(tag + '-explore') for tag in BOTH)
    records, changed = [], []
    for a, b in zip(old, new, strict=True):
        assert [a.pop('revision'), b.pop('revision')] == revisions
        first, second = a.pop('records'), b.pop('records')
        assert a == b and len(first) == len(second) == 32
        snapshots = []
        for i, (before, after) in enumerate(zip(first, second, strict=True)):
            rgba = [before.pop('rgba'), after.pop('rgba')]
            assert before == after
            row = dict(**before, rgba=rgba[0])
            if rgba[0] != rgba[1]:
                file = f"{a['width']}-{i}.png"
                frames = []
                for tag, sha in zip(BOTH, rgba, strict=True):
                    with Image.open(root / (tag + '-explore') / file) as image:
                        pixels = image.convert('RGBA')
                        assert sha256(pixels.tobytes()).hexdigest() == sha
                        frames.append(pixels.convert('RGB'))
                red, green, blue = ImageChops.difference(*frames).split()
                delta = ImageChops.lighter(red, ImageChops.lighter(green, blue))
                count = sum(delta.histogram()[1:])
                assert count > 0
                bands = shoulders(delta, before)
                assert sum(bands) == count
                row.update(rgba=rgba, changedPixels=count, bounds=delta.getbbox(), upperLower=bands)
                changed.append([a['width'], before['step'], before['zoom'], count])
            snapshots.append(row)
        assert [r['rgba'] for r in snapshots[12:14]] == [r['rgba'] for r in snapshots[-2:]]
        records.append(dict(**a, frames=snapshots))
    assert [r['width'] for r in records] == [360, 1920]
    assert [r[:3] for r in changed] == [
        [w, k, z] for w in (360, 1920) for k in ('pair', 'gold') for z in (2, 1)]
    return dict(rendererMs=1250, reducedMotion=True, matched=64 - len(changed), changed=changed, poses=64, runs=records)


def circuits(read, revisions, hashes):
    def both(name):
        rows = [read(tag + '-opal-' + name) for tag in BOTH]
        assert [r.pop('revision') for r in rows] == revisions
        assert [r.pop('serverSha256') for r in rows] == hashes
        a, b = rows
        assert a == b and a['world'] == WORLD and a['tickRate'] == 60
        return a

    a, rays = both('return'), both('rays')
    assert len(rays['motion']) == len(rays['shelters']) == 8
    assert len(a['trips']) == 4 and len(a['bots']) == 2 and all(len(t['turns']) == 45 for t in a['bots'])
    assert len(a['views']) == 4 and all(len(t['stops']) == 2 for t in a['views'])
    assert len(a['doorReturns']) == 32 and all(len(t['doors']) == 6 for t in a['doorReturns'])
    assert len(a['protections']) == 2
    for stance in a['protections']:
        assert len(stance['matrices']) == 2
        for matrix in stance['matrices']:
            assert matrix['opposingSeatsPerStart'] == 8 and matrix['lines'] == matrix['pulses'] == [0] * 8
    trips = a['trips']
    assert all(len(t['routes']) == 28 and len(t['crossings']) == 6 and len(t['sight']) == 58
               and not t['replans'] and len(t['rooms']) == 3 for t in trips)
    return dict(sha256=digest(a), crossings=24, routes=112, rooms=12, sight=232, botLegs=90,
                maxSpawnErrorM=max(t['spawnError'] for t in trips), doorReturns=192, viewReturns=8,
                protectedStarts=256, shelterWalks=8, motionPairs=8, sightSha256=digest(rays))


def arrivals(read, revisions, hashes):
    summary = read('arrivals/sealed/comparison')
    assert [p['serverSha256'] for p in summary['publications']] == hashes
    assert [p['mapRevision'] for p in summary['publications']] == revisions
    assert summary['routeCount'] == 32 and summary['samples'] == 31640
    for tag in BOTH:
        run = read('arrivals/sealed/' + tag + '-opal')
        assert run['tickRate'] == 60 and run['equalities'] == summary['equalities']
    exposure, timing = summary['exposure'], summary['timing']
    assert exposure['trials'] == exposure['withContact'] == 128
    shots = exposure['roomShots']
    assert sum(s['accepted'] for s in shots.values()) == 3904
    assert all(s['accepted'] == s['miss'] + s['intendedHit'] for s in shots.values())
    assert timing['elapsedGapSeconds'] == 13 / 60 and timing['centralWalks']['cyan']['arrivalTicks'] == 953.5
    return dict(**fields(summary, 'routeCount', 'samples', 'equalities'), tickRate=60,
                contacts=exposure['trials'], exposureSha256=digest(exposure), shots=shots,
                timing=fields(timing, 'centralWalks', 'elapsedGapSeconds', 'approachGapSeconds', 'climbGapSeconds'))


def local_report(root, read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-opal-rooms')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        tour = read(tag + '-opal-tour/waypost')
        assert [row['width'] for row in tour] == [320, 1120]
        assert all(not row['errors'] and len(row['visits']) == 40 for row in tour)
        # A full turn can leave a one-ulp yaw difference at the van.
        for row in tour:
            for visit in row['visits']:
                camera = visit['camera']
                camera['yaw'] = round(camera['yaw'], 12)
        assert controls.setdefault('waypost', digest(tour)) == digest(tour)
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-opal-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromJournal', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Kite chart', 'Hall post', 'Kite ticket', 'Broken rail']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('footpath-chart', 'stranded-car'):
            rows = read(tag + '-opal-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 144 and len(moving) == 16 and not any(v['contacts'] for v in fixed)
    assert [(v['team'], v['slot'], v['contacts']) for v in moving if v['contacts']] == [
        ('cyan', 7, 1), ('amber', 1, 1)]
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(circuits=circuits(read, revisions, hashes), cover=routes, controls=controls, encounters=live,
                arrivals=arrivals(read, revisions, hashes),
                explore=explore_report(root, read, revisions), movingSight=views,
                visits=suite.summarise(fixed), pursuits=suite.pursuit(moving),
                openings=prior['races']['Opal Viaduct'])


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
                  assemblies=dict(zip(BOTH, hashes)), opal=local_report(root, read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['opal']['circuits'])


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
            opal(root, folders, i)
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
