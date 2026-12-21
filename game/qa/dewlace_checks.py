"""Compare Cobaltshift and Dewlace across all sectors with Rain Gardens controls."""
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import sys
from unittest.mock import patch

import brineglass_checks as art
import sailframe_checks as tools
import goldtrace_checks as view
import tuglight_checks as suite
from tuglight_checks import BOTH, digest, fields, write, sync_playwright


BASELINE = suite.ARCHIVE / 'cobaltshift/checks/regression.json'
WORLD = 'rain-gardens'
SCRIPT = 'assets/worlds/rain-gardens/rill.js'
SCRIPT_HASH = 'c5307899a0beee2118c568ac1700f4d68b5567530a48b482da5ff5631ec83148'
PLATES = {
    'assets/sector-atlas/05-crew-now.webp': 'e7460dee5a073dceee5d0601d17aef0b7efd84993b4d9c1a3a74be8b68136e20',
    'assets/sector-atlas/05-front-now.webp': 'b7707a8d8e2e37dee53a8705aa4b9b04de42a28aa72eda668005eea8effae9b6',
}
GEOMETRY = art.GEOMETRY.replace('harbor', WORLD)
CAMERAS = art.CAMERAS.replace('waterTug', 'rainLeaf').replace('waterPoint', 'seedNursery')


def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(CAMERAS, WORLD)
            for key, name in [('rainLeaf', 'Rain leaf'), ('seedNursery', 'Seed nursery')]:
                pose = scene[key]
                assert pose['name'] == name
                camera = dict(id='observer', y=0, **fields(pose, 'x', 'z', 'yaw'))
                config = dict(camera=camera, targets=[dict(**pose['actor'], crouching=c) for c in (False, True)],
                              targetTeam='cyan', model='fitter', slot=18, low=False)
                masks = page.evaluate(view.DEPTH, config)['samples']
                assert all(v['visible'] > 0 for v in masks)
                colour = page.evaluate(view.RAW, config)
                write(root / (tag + '-' + key + '.json'), dict(config=config, masks=masks, colour=colour,
                      distance=pose['distance'], revision=scene['revision']))


def native_local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    assert (bot.parent / 'PrismYard.Server.dll').read_bytes() == (package / 'PrismYard.Server.dll').read_bytes()
    for name in ('return', 'encounters'):
        tools.invoke('dotnet', bot, '--rain-' + name, package, root / (tag + '-rain-' + name + '.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
        tools.invoke('dotnet', bot, '--rain-room-damage', *folders, root / 'damage.json')


def browser_local(root, package, i):
    out = str(root / (BOTH[i] + '-rain'))
    with tools.serve(package, root, 7257 + i) as url:
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)


def arrivals(root, package, i):
    tools.invoke(sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py', BOTH[i], package,
                 root / 'arrivals', ('Cobaltshift', 'Dewlace')[i], '--world', 'rain')


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and new[SCRIPT] == SCRIPT_HASH
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(PLATES) + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('05-'))
    assert len(served) == 7
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(tools.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(tools.served(url, path)).hexdigest() == files[path]
        tools.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), file = process.argv[1]
            const source = read(file)
            if (!source.equals(z.gunzipSync(read(file + '.gz'))) ||
                !source.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            """, folders[i] / 'wwwroot' / SCRIPT)
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'kiln-arcade' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(564, 1630), (772, 1890)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 208
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def readback(read, key, revisions):
    a, b = [read(tag + '-' + key) for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    assert a['distance'] == b['distance'] and abs(a['distance'] - 2.1) < 1e-6
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), ticks=21, metres=a['distance'])
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first == last and first and occupied and occupied <= empty
        # A blended edge can include both background and actor in one pixel.
        edge = occupied & first
        assert len(edge) == (31 if (key, mode) == ('rainLeaf', 'WebGL') else 0)
        assert all(any(i + j not in first for j in (-481, -480, -479, -1, 1, 479, 480, 481)) for i in edge)
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last),
                            paintPixels=len(empty), occupiedChanges=len(occupied),
                            occluded=len(empty - occupied), overlap=len(edge),
                            edgePixels=[[i % 480, i // 480] for i in sorted(edge)],
                            outside=len(occupied - empty), hashes=hashes)
    return result


def stations(read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    assert digest(before) == recorded['stations']['afterSha256']
    assert before.keys() == after.keys() and len(before) == 24
    revisions, changed = {}, []
    for world, a in before.items():
        b = after[world]
        revisions[world] = [a['revision'], b['revision']]
        assert (a['revision'] != b['revision']) == (world == WORLD)
        assert dict(a, crew=None, revision=None) == dict(b, crew=None, revision=None)
        for rig, choice in zip(b['rigs'], view.RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6 and all(s['visible'] for s in rig['samples'])
        for name in ('crew', 'cover', 'machine'):
            x, y = a[name], b[name]
            assert x['clearance'] > .45 and x['moved'] >= .75 and len(x['hashes']) == 2
            assert dict(x, hashes=None) == dict(y, hashes=None)
            for i, (old, new) in enumerate(zip(x['hashes'], y['hashes'], strict=True)):
                if old != new:
                    changed.append(dict(pose=f'{world}/{name}/{i}', before=old, after=new))
    assert [c['pose'] for c in changed] == ['rain-gardens/crew/0', 'rain-gardens/crew/1']
    extra = {key: readback(read, key, revisions[WORLD]) for key in ('rainLeaf', 'seedNursery')}
    assert fields(extra['rainLeaf']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, **extra)


def local(root, folders, i):
    with ThreadPoolExecutor(max_workers=1) as pool:
        tests = pool.submit(native_local, root, folders, i)
        browser_local(root, folders[i], i)
        arrivals(root, folders[i], i)
        tests.result()


def circuits(read, revisions, hashes):
    def paired(rows, label='revision'):
        a, b = rows
        assert [r.pop(label) for r in rows] == revisions
        assert [r.pop('serverSha256') for r in rows] == hashes
        assert a == b
        return a

    route = paired([read(tag + '-rain-return') for tag in BOTH])
    assert route['world'] == WORLD and route['tickRate'] == 60
    assert len(route['bots']) == 2 and all(len(t['turns']) == 39 for t in route['bots'])
    starts = [m for entry in route['protections'] for m in entry['matrices']]
    assert len(starts) == 4 and all(m['lines'] == m['pulses'] == [0] * 8 for m in starts)
    trips = route['trips']
    assert len(trips) == 4 and all(len(t['routes']) == 28 and len(t['crossings']) == 6 and
        len(t['sight']) == 44 and len(t['gaugeSight']) == 2 and len(t['traySight']) == 2 and
        len(t['rooms']) == 3 and
        not t['replans'] for t in trips)
    returns = [d['returnError'] for seat in route['doorReturns'] for d in seat['doors']]
    assert len(returns) == 160 and max(returns) <= .002

    data = read('damage')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    shots = paired([data[tag] for tag in BOTH], 'mapRevision')
    assert shots['acceptedShots'] == 116412
    fixtures = {f['fixture']: fields(f, 'acceptedShots', 'damagingShots', 'intendedHits', 'interveningHits',
                                    'byShooterAndVictim') for f in shots['fixtures']}
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedIrrigation',
                             'isolatedPair', 'withoutIntervening'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage'])
    return dict(sha256=digest(route), crossings=24, routes=112, rooms=12, sight=176, gaugeSight=8, traySight=8,
                botLegs=78, maxSpawnErrorM=max(t['spawnError'] for t in trips), doors=len(returns),
                maxDoorErrorM=max(returns), directedStarts=256, clearCentres=0, directHits=0,
                shots=shots['acceptedShots'], damagingShots=hits, damageSha256=digest(shots), fixtures=fixtures)


def local_report(read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    timings = read('arrivals/sealed/comparison')
    publications = timings.pop('publications')
    assert [t['mapRevision'] for t in publications] == revisions
    assert [t['serverSha256'] for t in publications] == hashes
    assert timings['samples'] == 38094 and timings['paths'] == 32 and timings['arrivalFirsts']['races'] == 128
    for tag, rev, server, pub in zip(BOTH, revisions, hashes, publications, strict=True):
        assert read('arrivals/sealed/' + tag + '-rain') == dict(timings, **pub)
        play = read(tag + '-rain-encounters')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-rain-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromJournal', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Seed packet cabinet', 'Calendula · one mark',
                                      'Cornflower · two marks', 'Cosmos · three marks']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('hidden-tray', 'rain-gauge'):
            rows = read(tag + '-rain-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 80 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    samples = fields(timings, 'paths', 'samples', 'beforeEntry', 'atEntry', 'afterEntry', 'stoppedDelayTicks')
    return dict(circuits=circuits(read, revisions, hashes), cover=routes, controls=controls, encounters=live,
                movingSight=views, visits=tools.summarise(fixed), pursuits=tools.pursuit(moving),
                arrivals=dict(**samples, sha256=digest(timings)), openings=prior['races']['Rain Gardens'])


def save_result(path, report):
    # Tuglight's aggregate writer names the local record after its original world.
    if path.name == 'regression.json':
        report = report.copy()
        report['rain'] = report.pop('breakwater')
    write(path, report)


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, BASELINE=BASELINE, WORLD=WORLD, explore=actor_capture, breakwater=local, local_report=local_report,
            client=client, geometry_report=geometry_report, stations=stations, write=save_result):
        suite.main()
