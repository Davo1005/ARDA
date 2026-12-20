"""Compare Latchmark and Foilmark in isolated native games and browsers."""
import argparse
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

import fallboard_sweep as clocks
import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from detent_checks import RIVALS
from inkferry_checks_colour import RAW, DEPTH, OPEN, SWEEP, changed
from filigree_checks import ARCHIVE, browser
from frontline_render_check import write
from keelson_checks import intervals
from moonwake_regression import digest, fields
from sailcloth_checks import BOTH
from springseal_checks import explore
from undertow_regression import salt

BASELINE = ARCHIVE / 'latchmark/checks/regression.json'
REFERENCE = ARCHIVE / 'nightferry/checks/regression.json'
WORLD = 'salt-archive'
ART = 'assets/frontline-art.js'
LOCAL = 'assets/worlds/salt-archive/brinefold.js'
PLATES = {'assets/sector-atlas/06-machine-now.webp':
          '80bbd8666827582654bc4f227e318f706af2a2260ef0d968d51c39d45213f02e'}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert new[ART] == '7f8f35133b14065c78324cd87c43afc4fe8d4e4145bc949e837405910909133e'
    assert new[LOCAL] == '7842b2cadd28d29d2d717b7d48bde9cd54159023bc8bc8d52ccad1294e26070e'
    added = '    if(key==="salt-archive" && i===5)return base.foilmark(custom(key,block,i),block);'
    a, b = [(folder / 'wwwroot' / ART).read_text('utf8').splitlines() for folder in folders]
    assert b.count(added) == 1
    b.remove(added)
    assert a == b
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert set(changes) == set(PLATES) | {k + ext for k in (ART, LOCAL) for ext in ('', '.br', '.gz')}
    served = [ART, LOCAL] + sorted(k for k in atlas if k.split('/')[-1].startswith('06-'))
    assert len(served) == 8
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
        suite.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib')
            for (const file of process.argv.slice(1)) {
                const moduleBytes = read(file)
                if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                    !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            }
            """, folders[i] / 'wwwroot' / ART, folders[i] / 'wwwroot' / LOCAL)
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


# Use the same scene, ground and decoration order as ArenaView.setArena. Ignore only
# the private HTTP origin so that texture paths compare across loopback ports.
GEOMETRY = """async world => {
    const {worldArt, floorMaterialLookup} = await import('/world-renderer.js');
    const {dressSector} = await import('/assets/frontline-art.js');
    const arena = await (await fetch('/api/arena?world=' + world)).json();
    if (arena.world !== world) throw Error('Wrong world');
    const source = await worldArt[world].load();
    const scene = await (source.prepareBackground?.() ?? source);
    const floor = floorMaterialLookup(scene, arena.walkSurfaces);
    const result = dressSector(scene, arena, floor.heightAt);
    if (result === scene) throw Error('No equipment in ' + world);
    async function hash(value) {
        const text = JSON.stringify(value).replaceAll(location.origin, '');
        const data = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
        return Array.from(new Uint8Array(data), n => n.toString(16).padStart(2, '0')).join('');
    }
    const {meshes, instances, materials} = result;
    const details = world === 'salt-archive'
        ? await Promise.all(meshes.map(async m => [m.id, m.faces.length, await hash(m)])) : null;
    return {revision:arena.mapRevision, meshes:meshes.length, instances:instances.length,
            faces:meshes.reduce((n,m) => n + m.faces.length, 0), data:await hash(meshes),
            placements:await hash(instances), materials:await hash(materials), details};
}"""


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


def geometry_report(read, revisions):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair and pair[0] != pair[1]
        if world != WORLD:
            assert a == b, world
    a, b = old.pop(WORLD), new.pop(WORLD)
    changed, = [(x, y) for x, y in zip(a.pop('details'), b.pop('details'), strict=True) if x != y]
    assert changed[0][:2] == ['frontline-screen-5', 676] and changed[1][:2] == ['frontline-screen-5', 728]
    assert a['meshes'] == 29 and a['faces'] == 14307 and b['faces'] == 14359
    assert a == dict(b, faces=a['faces'], data=a['data'])
    return dict(unchanged=old, changedMesh=changed, before=a, after=b,
                totals={k: sum(r[k] for r in old.values()) for k in ('meshes', 'faces', 'instances')})


def interval_controls(root, hashes, revisions, reference):
    # Check the two identifiers before comparing every remaining field. The raw
    # receipts include the identifiers, so retain both for the next publication.
    results = {}
    for mode, total in (('rates', 4736), ('stress', 25344), ('probe', 8640)):
        rows = [clocks.read(root / 'frostwheel' / f'{tag}-{mode}.json') for tag in BOTH]
        receipts = dict(zip(BOTH, map(clocks.receipt, rows)))
        assert receipts['before'] == reference[mode]['sha256']['after']
        assert [r.pop('server') for r in rows] == hashes
        assert [r.pop('mapRevision') for r in rows] == revisions['montreal']
        assert rows[0] == rows[1]
        assert reference[mode]['identical'] == total and not reference[mode]['contacts']
        results[mode] = dict(reference[mode], sha256=receipts)
    return results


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
                          targetTeam='amber', model='fitter', slot=18, low=True)
            assert page.evaluate(DEPTH, config)['samples'] == row['rigs'][0]['samples']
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
        assert paint == changed(b, d) and paint and not target & paint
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
        assert a['revision'] == previous['revisions'][world][1] and a['revision'] != b['revision']
        assert a['actor'] == b['actor'] and a['rigs'] == b['rigs']
        for rig, choice in zip(b['rigs'], RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6 and all(s['visible'] for s in rig['samples'])
        if world != WORLD:
            assert a == dict(b, revision=a['revision']), world
        else:
            for name in ('crew', 'cover'):
                assert a[name] == b[name]
            assert a['machine'] == dict(b['machine'], hashes=a['machine']['hashes'])
            x, y = a['machine']['hashes'], b['machine']['hashes']
            assert len(x) == len(y) == 2 and x[0] != y[0] and x[1] == y[1]
            assert a['color'] == dict(b['color'], frames=a['color']['frames'])
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, matchedStatic=143,
                changedStatic=[WORLD + '/machine/0'], colourPerRenderer=48, readback=actor_readback(read),
                beforeSha256=digest(old), afterSha256=digest(new), revisions=revisions)


def presentation(root, read, folders, prior):
    audio = {tag: read(tag + '-audio') for tag in BOTH}
    for v in audio.values():
        assert v['defaults'] == dict(bed=False, steps=False) and v['persisted'] and v['mutedMixStops']
        assert v['stepsOnlyHasNoBedSources'] and not v['hiddenOnNavigation']['sources'] and not v['pageErrors']
        assert v['turnWithoutFootsteps'] and v['waitingRoom']['roomAfterClosingExplore'] == 'silent'
    paths = read('paths')
    assert len(paths) == 286 and sum(p['matchingFrames'] for p in paths) == 196788
    assert (root / 'before-exit.txt').read_bytes() == (root / 'after-exit.txt').read_bytes()
    a, b = [(root / (tag + '-walks.txt')).read_bytes() for tag in BOTH]
    assert a == b and '22 walks, 76 stops, 9002 matching camera frames' in a.decode('utf-8-sig')
    assert suite.modules(*folders) == prior['walkModulesSha256']
    assert read('before-direct') == read('after-direct') and len(read('before-direct')) == 24
    fixed = read('static')['sectors']
    lights = read('lighting')['worlds']
    assert len(lights) == len(fixed) == 24 and not any(r['differences'] for r in fixed)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0
               for r in lights for h in r['headings'])
    return dict(audio=audio, guidedWalks=22, stops=76, guidedFrames=9002, storyExits=24,
                directedPaths=len(paths), pairedFrames=196788, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed),
                lightingHeadings=sum(len(r['headings']) for r in lights))


def archive_local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / ('archive-' + tag))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--salt-return', package, out + '-return.json')
        suite.invoke('dotnet', bot, '--salt-encounters', package, out + '-rooms.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
            suite.invoke('dotnet', bot, '--salt-room-damage', *folders, root / 'damage.json')

    with suite.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('brinefold_tour_check', url, out + '-tour')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        rooms.result()


def survey(root, package, i):
    out = root / ('archive-' + BOTH[i] + '-survey')
    with suite.serve(package, root, 7266 + i) as url:
        suite.run('drawell_survey', out, '--url', url)


def circuits(read, revisions, hashes, expected):
    rows = [read('archive-' + tag + '-return') for tag in BOTH]
    assert [row.pop('revision') for row in rows] == revisions
    assert [row.pop('serverSha256') for row in rows] == hashes
    a, b = rows
    assert a == b and b['world'] == WORLD and b['tickRate'] == 60
    checks = fields(b, 'mapSha256', 'archiveSha256', 'protections', 'doorReturns', 'views', 'trips', 'bots')
    assert digest(checks) == expected['visitsSha256']
    assert len(b['trips']) == 4 and len(b['doorReturns']) == 32
    for trip in b['trips']:
        assert {r['id'] for r in trip['rooms']} == {'sample-hall', 'imprint-hall', 'core-gallery'}
        assert len(trip['closedShoulders']) == 7 and len(trip['sight']) == 52 and not trip['replans']
    returns = dict(doors=sum(len(r['doors']) for r in b['doorReturns']),
                   shelters=sum(len(r['shelterReturns']) for r in b['doorReturns']),
                   patrolLegs={r['team']: len(r['turns']) for r in b['bots']},
                   circuits=[fields(r, 'team', 'crouch', 'totalTicks', 'totalMetres', 'spawnError')
                             for r in b['trips']], visitsSha256=digest(checks))
    assert returns == fields(expected, *returns)
    return dict(**returns, routes=sum(len(r['routes']) for r in b['trips']),
                crossings=sum(len(r['crossings']) for r in b['trips']), sight=208, closedShoulders=28)


def rooms(read, revisions, hashes, expected):
    live, replay = {}, read('damage')
    assert replay['comparison']['passed']
    assert replay['before']['damage'] == replay['after']['damage']
    assert replay['before']['fixtures'] == replay['after']['fixtures']
    assert digest(replay['after']['damage']) == expected['damageSha256']
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        shots, play = replay[tag], read('archive-' + tag + '-rooms')
        assert shots['serverSha256'] == play['serverSha256'] == server and shots['mapRevision'] == rev
        assert shots['acceptedShots'] == 124696
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
    fixtures = [fields(r, 'fixture', 'acceptedShots', 'damagingShots', 'interveningHits')
                for r in replay['after']['fixtures']]
    assert fixtures == expected['shots']
    return live, fixtures


def archive_checks(root, read, revisions, hashes, prior):
    expected = json.loads(REFERENCE.read_bytes())['salt']
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, shots = rooms(read, revisions, hashes, expected)
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 80 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    before, after = [explore(root, 'archive-' + tag, rev) for tag, rev in zip(BOTH, revisions, strict=True)]
    assert before[0] == after[0] == expected['controls']
    assert before[1] == after[1] == expected['postcards']['after']
    return dict(circuits=circuits(read, revisions, hashes, expected['routes']), cover=routes,
                controls=after[0], postcards=after[1], encounters=live, shots=shots,
                damageSha256=expected['damageSha256'], movingSight=views, visits=suite.summarise(fixed),
                pursuits=suite.pursuit(moving), openings=prior['races']['Salt Archive'])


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
                  assemblies=dict(zip(BOTH, hashes)), archive=archive_checks(root, read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions)
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['archive']['shots'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'survey', 'geometry', 'actor', 'browser', 'salt', 'intervals', 'verify'))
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
            archive_local(root, folders, i)
        if args.suite in ('all', 'survey'):
            survey(root, folders[i], i)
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
