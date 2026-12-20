"""Verify Goldtrace against the Foilmark publication with isolated game servers."""
import argparse
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

import sailframe_checks as suite
from caprail_checks import sensitive_routes
from detent_checks import RIVALS
from fairlead_regression import salt_report
from filigree_checks import ARCHIVE
from foilmark_checks import GEOMETRY as ASSEMBLER, interval_controls, presentation
from frontline_render_check import write
from inkferry_checks_colour import RAW, DEPTH, OPEN, SWEEP, changed
from keelson_checks import intervals
from moonwake_regression import digest, fields
from sailcloth_checks import BOTH
from undertow_regression import salt

BASELINE = ARCHIVE / 'foilmark/checks/regression.json'
REFERENCE = ARCHIVE / 'sunletter/after-parallax-returns.json'
WORLD = 'observatory'
SCRIPT = 'assets/worlds/observatory/sunletter.js'
PLATES = {
    'assets/sector-atlas/02-front-now.webp': '757ad563ba4d1df1cf7fb64ac190eb5b01cd01a052259d65f699c1f8de9e08c3',
    'assets/sector-atlas/02-machine-now.webp': 'c31403d8566d105286adeb06d87273ac4d88a383c10e0e379bda512c1a77af95',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert new[SCRIPT] == '2382f7ee98b7bfaaa34c85d906ef01176c44c368b1acae0ae1075f302fee1197'
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(PLATES) + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('02-'))
    assert len(served) == 7
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
        suite.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), file = process.argv[1]
            const moduleBytes = read(file)
            if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            """, folders[i] / 'wwwroot' / SCRIPT)
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


# Reuse the Foilmark browser scene assembler. Keep per-mesh details on the map under study.
GEOMETRY = ASSEMBLER.replace("'salt-archive'", "'observatory'")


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
        reference = recorded['after'] if world == 'salt-archive' else recorded['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None), world
        if world != WORLD:
            assert a == b, world
    a, b = old.pop(WORLD), new.pop(WORLD)
    changed, = [(x, y) for x, y in zip(a.pop('details'), b.pop('details'), strict=True) if x != y]
    assert changed[0][:2] == ['frontline-screen-2', 602] and changed[1][:2] == ['frontline-screen-2', 640]
    assert a['meshes'] == 23 and a['faces'] == 9115 and b['faces'] == 9153
    assert a == dict(b, faces=a['faces'], data=a['data'])
    return dict(unchanged=old, changedMesh=changed, before=a, after=b,
                totals={k: sum(r[k] for r in old.values()) for k in ('meshes', 'faces', 'instances')})


def actor_capture(root, package, i):
    tag = BOTH[i]
    row = json.loads((root / (tag + '-views.json')).read_bytes())[WORLD]
    with suite.serve(package, root, 7276 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
            page = browser.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            replay = page.evaluate(SWEEP, WORLD)
            assert all(replay[k] == row[k] for k in ('actor', 'machine', 'revision'))
            config = dict(camera=dict(id='observer', y=0, **fields(row['machine'], 'x', 'z', 'yaw')),
                          targets=[dict(**row['actor'], crouching=c) for c in (False, True)],
                          targetTeam='cyan', model='fitter', slot=18, low=False)
            assert page.evaluate(DEPTH, config)['samples'] == row['rigs'][1]['samples']
            data = page.evaluate(RAW, config)
            samples = data.pop('samples')
            assert data == row['color']
            write(root / (tag + '-actor.json'), samples)


def actor_readback(read):
    samples = [read(tag + '-actor') for tag in BOTH]
    result = {}
    for mode in ('WebGL', 'Canvas'):
        a, b, c, d = [b64decode(s) for row in samples for s in row[mode]]
        assert all(len(v) == 4 * 480 * 270 for v in (a, b, c, d))
        hashes = [read(tag + '-views')[WORLD]['color']['frames'][mode] for tag in BOTH]
        assert [sha256(x).hexdigest() for x in (a, b, c, d)] == hashes[0] + hashes[1]
        target, paint = changed(a, b), changed(a, c)
        assert target == changed(c, d) and target
        assert paint == changed(b, d) and not target & paint
        result[mode] = dict(targetPixels=len(target), paintPixels=len(paint), overlap=0, hashes=hashes)
    return result


def stations(read, recorded):
    old, new = [read(tag + '-views') for tag in BOTH]
    previous = recorded['stations']
    assert digest(old) == previous['afterSha256']
    assert old.keys() == new.keys() == previous['revisions'].keys()
    revisions = {}
    for world in old:
        a, b = old[world], new[world]
        revisions[world] = [a['revision'], b['revision']]
        assert a['revision'] == previous['revisions'][world][1]
        assert (a['revision'] != b['revision']) == (world == WORLD)
        assert a['actor'] == b['actor'] and a['rigs'] == b['rigs']
        for rig, choice in zip(b['rigs'], RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6 and all(s['visible'] for s in rig['samples'])
        if world != WORLD:
            assert a == dict(b, revision=a['revision']), world
        else:
            assert a['crew'] == b['crew']
            for name in ('machine', 'cover'):
                assert a[name] == dict(b[name], hashes=a[name]['hashes'])
                x, y = a[name]['hashes'], b[name]['hashes']
                assert len(x) == len(y) == 2 and x[0] != y[0] and x[1] != y[1]
            assert a['color'] == dict(b['color'], frames=a['color']['frames'])
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, matchedStatic=140,
                changedStatic=[f'{WORLD}/{k}/{i}' for k in ('machine', 'cover') for i in range(2)],
                colourPerRenderer=48, readback=actor_readback(read),
                beforeSha256=digest(old), afterSha256=digest(new), revisions=revisions)


def browser(root, folders, i):
    out = str(root / BOTH[i])
    with suite.serve(folders[i], root, (7256, 7259)[i]) as url:
        suite.run('frontline_audio_check', url, '--output', out + '-audio.json', '--waiting-room')
        suite.run('detent_checks', 'capture', url, out + '-views.json')
        suite.run('bellflower_departures', url, ARCHIVE / 'wickglass', out + '-direct.json')
        if i:
            with suite.serve(folders[0], root, 7271) as old:
                suite.run('frontline_static_check', url, old, root / 'static.json')
            suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')


def parallax(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / (tag + '-parallax'))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--parallax-return', package, out + '-return.json')
        suite.invoke('dotnet', bot, '--parallax-encounters', package, out + '-rooms.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with suite.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        rooms.result()


def circuits(read, revisions, hashes):
    rows = [read(tag + '-parallax-return') for tag in BOTH]
    assert [row.pop('revision') for row in rows] == revisions
    assert [row.pop('serverSha256') for row in rows] == hashes
    expected = json.loads(REFERENCE.read_bytes())
    a, b = rows
    assert a == b == fields(expected, *a)
    assert a['world'] == WORLD and a['tickRate'] == 60 and len(a['trips']) == 4
    assert len(a['doorReturns']) == 32 and all(len(t['doors']) == 4 for t in a['doorReturns'])
    assert len(a['bots']) == 2 and all(len(t['turns']) == 31 for t in a['bots'])
    trips = a['trips']
    assert all(len(t['routes']) == 12 and len(t['crossings']) == 6 and len(t['sight']) == 10
               and not t['replans'] and len(t['rooms']) == 1 for t in trips)
    return dict(sha256=digest(a), doors=128, crossings=24, routes=48, rooms=4, sight=40,
                botLegs=62, maxSpawnErrorM=max(t['spawnError'] for t in trips))


def local_report(read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-parallax-rooms')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for stop in ('mirror-lane', 'star-dial'):
            rows = read(tag + '-parallax-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 48 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(circuits=circuits(read, revisions, hashes), cover=routes, controls=controls, encounters=live,
                movingSight=views, visits=suite.summarise(fixed), pursuits=suite.pursuit(moving),
                openings=prior['races']['Parallax'])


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
                  assemblies=dict(zip(BOTH, hashes)), parallax=local_report(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['parallax']['circuits'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'geometry', 'actor', 'browser', 'salt', 'intervals', 'verify'))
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
            parallax(root, folders, i)
        if args.suite in ('all', 'geometry'):
            geometry(root, folders[i], i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
        if args.suite in ('all', 'actor'):
            actor_capture(root, folders[i], i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
