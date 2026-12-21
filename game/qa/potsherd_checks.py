"""Confirm all 24 worlds and both Reedline Conservatory stories with the clay labels."""
import json
import sys
from base64 import b64decode
from hashlib import sha256
from unittest.mock import patch

import moonwake_tour_check as moonwake
import waxmark_checks as art
from foilmark_checks import clocks
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls
from waxmark_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH

BASELINE = suite.ARCHIVE / 'waxmark/checks/regression.json'
FIT = suite.ARCHIVE / 'waxmark/fit/verification.json'
SERVER = '6f115d666307825d15dd0c3b768e4ee80e138f19cf6d50c77d8b3eba87507b60'
CLIENT = 'a8f3d4e39f6e704e5bea74d45bc4253c7c352ad898b1e50e4e4c97117ea347de'
WORLD = 'reedline-conservatory'
SCRIPT = 'assets/worlds/reedline-conservatory/power.js'
SCRIPT_HASH = '1c5c7278b6aae8e25b278a7ac28f505589dd70e685967c7b4e640d0868f60d17'
PLATES = {'assets/sector-atlas/08-crew-now.webp': 'd0550dbd61092caa8851dd0d9377e2870125584c267f165844ed7e56786ed6a5'}
GEOMETRY = art.GEOMETRY.replace('tideglass-works', WORLD)
CAMERAS = art.art.CAMERAS.replace('waterTug', 'reedCuttings').replace(
    'waterPoint:frontlineStops(world,view.scene)[0]', 'nurseryLamp:crewView(world,view.scene).alternate').replace(
    'i<21', "i<(id==='reedCuttings'?15:31)")


def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(CAMERAS, WORLD)
            for key, name in [('reedCuttings', 'Reed cuttings'), ('nurseryLamp', 'Nursery lamp')]:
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


def survey(root, package, i):
    out = root / (BOTH[i] + '-survey')
    out.mkdir(exist_ok=True)
    with tools.serve(package, root, 7276 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome') as browser:
            rows = [moonwake.run(browser, url, out, width, software, motion)
                    for width in (320, 1120) for software, motion in ((False, False), (True, False), (False, True))]
            write(out / 'survey.json', rows)


def explore(root, package, i):
    actor_capture(root, package, i)
    survey(root, package, i)


def local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    assert (bot.parent / 'PrismYard.Server.dll').read_bytes() == (package / 'PrismYard.Server.dll').read_bytes()
    for name in ('return', 'encounters'):
        tools.invoke('dotnet', bot, '--reedline-' + name, package, root / (tag + '-reedline-' + name + '.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
        tools.invoke('dotnet', bot, '--reedline-room-damage', *folders, root / 'damage.json')
    tools.invoke(sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py', tag, package,
                 root / 'arrivals', ('Waxmark', 'Potsherd')[i], '--world', 'reedline')
    out = str(root / tag)
    with tools.serve(package, root, 7257 + i) as url:
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('wildleaf_tour_check', url, out + '-tour')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == CLIENT and old.keys() == new.keys()
    assert old['yard.css'] == json.loads(FIT.read_bytes())['css']
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and new[SCRIPT] == SCRIPT_HASH
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(PLATES) + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('08-'))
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
        reference = previous['after'] if world == 'tideglass-works' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'reed-bed' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(122, 568), (170, 844)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 48
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def readback(read, key, revisions):
    a, b = [read(tag + '-' + key) for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 15 if key == 'reedCuttings' else 31
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), ticks=ticks, metres=a['distance'])
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first == last and first and occupied and occupied <= empty
        edge = occupied & first
        assert not edge
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last),
                            paintPixels=len(empty), occupiedChanges=len(occupied),
                            occluded=len(empty - occupied), overlap=len(edge),
                            outside=len(occupied - empty), hashes=hashes)
    return result


def stations(read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    assert digest(before) == recorded['stations']['afterSha256']
    assert before.keys() == after.keys() and len(before) == 24
    repeat = {}
    if after['harbor'] != before['harbor']:
        # Keep the first sample and require two further complete captures to match.
        retry = read('repeat-views')
        assert retry == read('repeat2-views') and retry['harbor'] == before['harbor']
        assert all(after[w] == row for w, row in retry.items() if w != 'harbor')
        frames = ('crew', 'cover', 'machine')
        assert all(dict(after['harbor'][k], hashes=None) == dict(retry['harbor'][k], hashes=None) for k in frames)
        assert {k:v for k,v in after['harbor'].items() if k not in frames} == {
            k:v for k,v in retry['harbor'].items() if k not in frames}
        repeat = dict(initial=digest(after), first=digest(retry), second=digest(read('repeat2-views')),
                      initialHarbor={k: after['harbor'][k]['hashes'] for k in frames})
        after = retry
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
    assert [c['pose'] for c in changed] == ['reedline-conservatory/crew/0', 'reedline-conservatory/crew/1']
    extra = {key: readback(read, key, revisions[WORLD]) for key in ('reedCuttings', 'nurseryLamp')}
    assert fields(extra['reedCuttings']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, repeat=repeat, **extra)



def circuits(read, revisions, hashes):
    rows = [read(tag + '-reedline-return') for tag in BOTH]
    assert [r.pop('revision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    a, b = rows
    assert a == b and a['world'] == WORLD and a['tickRate'] == 60
    assert len(a['trips']) == 4 and len(a['bots']) == 2 and all(len(t['turns']) == 53 for t in a['bots'])
    assert len(a['views']) == 4 and all(len(t['views']) == 2 and len(t['sight']) == 20 for t in a['views'])
    assert len(a['doorReturns']) == 32 and len(a['contacts']) == 4 and len(a['protections']) == 2
    for t in a['doorReturns']:
        assert len(t['doors']) == 9 and len(t['shelterReturns']) == 3 and not t['replans']
    error = max(v['returnError'] for t in a['doorReturns'] for v in t['doors'] + t['shelterReturns'])
    assert error <= .002
    for stance in a['protections']:
        assert len(stance['matrices']) == 2
        for m in stance['matrices']:
            assert m['opposingSeatsPerStart'] == 8 and m['lines'] == m['pulses'] == [0] * 8
    assert all(r['firstSight'] == r['cyanHit'] == r['amberHit'] for r in a['contacts'])
    trips = a['trips']
    assert all(len(t['routes']) == 42 and len(t['crossings']) == 6 and len(t['sight']) == 36
               and not t['replans'] and len(t['rooms']) == 5 for t in trips)
    return dict(sha256=digest(a), crossings=24, routes=168, rooms=20, sight=144, botLegs=106,
                maxSpawnErrorM=max(t['spawnError'] for t in trips), doorReturns=288, viewReturns=8,
                shelterReturns=96, panelSight=80, maxDoorErrorM=error,
                openingContacts=a['contacts'], protectedStarts=256)


def shots_report(read, revisions, hashes):
    data = read('damage')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    rows = [data[tag] for tag in BOTH]
    assert [r.pop('mapRevision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    shots, candidate = rows
    assert shots == candidate and shots['acceptedShots'] == 129056
    fixtures = {f['fixture']: fields(f, 'acceptedShots', 'damagingShots', 'intendedHits', 'interveningHits',
                                    'byShooterAndVictim') for f in shots['fixtures']}
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedGarden', 'isolatedPair'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage']) == 704
    damage = {'a7>c8': 96, 'a8>c8': 80, 'c1>a7': 52, 'c8>a8': 124}
    for name, fixture in fixtures.items():
        assert fixture['byShooterAndVictim'] == (damage if name.startswith('uniform') else {})
    return dict(acceptedShots=shots['acceptedShots'], damagingShots=hits, fixtures=fixtures, sha256=digest(shots))


def arrivals(read, revisions, hashes):
    data = read('arrivals/sealed/comparison')
    assert [r['mapRevision'] for r in data['publications']] == revisions
    assert [r['serverSha256'] for r in data['publications']] == hashes
    assert data['samples'] == 34968 and data['paths'] == 32 and data['tickRate'] == 60
    assert data['arrivalFirsts']['races'] == data['beforeEntry'] == 128
    assert data['patrolLegs'] == {'cyan': 53, 'amber': 53}
    return fields(data, 'samples', 'paths', 'tickRate', 'arrivalFirsts', 'fingerprints',
                  'splitWindows', 'oneTickOpenings', 'oneTickWindows', 'beforeEntry', 'patrolLegs')


def stories(read):
    bloom, moth = [], []
    for a, b in zip(*[read(tag + '-tour/wildleaf') for tag in BOTH], strict=True):
        assert not a['errors'] and not b['errors'] and a['width'] == b['width']
        rows = [[fields(v, 'step', 'camera', 'text', 'sceneHeight') for v in r['visits']] for r in [a, b]]
        assert rows[0] == rows[1] and len(rows[0]) == 44
        bloom.append(dict(width=a['width'], touch=a['touchEmulation'], visits=len(rows[0]), sha256=digest(rows[0])))
    for a, b in zip(*[read(tag + '-survey/survey') for tag in BOTH], strict=True):
        assert a['visits'] == b['visits'] and len(a['visits']) == 26 and not a['errors'] and not b['errors']
        assert a['photos'].keys() == b['photos'].keys()
        r = fields(a, 'mode', 'motion', 'width')
        assert r == fields(b, *r)
        if 'postcard' in a:
            x, y = a['postcard'], b['postcard']
            assert x['exactFrame'] and dict(x, sha256=None) == dict(y, sha256=None)
            r['postcards'] = [x['sha256'], y['sha256']]
        moth.append(dict(**r, visits=len(a['visits']), sha256=digest(a['visits']),
                         photos=[digest(t['photos']) for t in (a, b)]))
    assert [r['width'] for r in bloom] == [320, 1120]
    assert len(moth) == 6 and sum('postcards' in r for r in moth) == 3
    return dict(saveABloom=bloom, guideMoth=moth)


def local_report(read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-reedline-encounters')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromFirstStop', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Hide shutters', 'Garden gate', 'Unfinished mat']
            steps = fields(steps, 'input', 'stops', 'finishClue')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('nursery-lamp', 'broken-feed'):
            rows = read(tag + '-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 112 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    traces = circuits(read, revisions, hashes)
    shots = shots_report(read, revisions, hashes)
    traces.update(shots=shots['acceptedShots'], damagingShots=shots['damagingShots'])
    return dict(circuits=traces, shots=shots, cover=routes, controls=controls, encounters=live,
                arrivals=arrivals(read, revisions, hashes),
                explore=stories(read), movingSight=views,
                visits=tools.summarise(fixed), pursuits=tools.pursuit(moving),
                openings=prior['races']['Reedline Conservatory'])


def fitted_intervals(root, recorded):
    # The fitted release changed the embedded web manifest. Check that replacing
    # only its server identity recovers each archived Waxmark schedule.
    baseline = {}
    for mode, saved in recorded['intervals'].items():
        data = clocks.read(root / 'frostwheel' / f'before-{mode}.json')
        assert data['server'] == SERVER
        original = dict(data, server=recorded['assemblies']['after'])
        assert clocks.receipt(original) == saved['sha256']['after']
        baseline[mode] = dict(saved, sha256={'after': clocks.receipt(data)})
    return baseline


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(tools.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == SERVER
    poses = stations(read, recorded)
    revisions = poses['revisions']
    result, _ = tools.gameplay(read, root, hashes, revisions, prior)
    for key, value in result.items():
        if key == 'quay':
            assert all(part == recorded[key][k] for k, part in value.items())
        else:
            assert value == recorded[key], key
    result.update(stations=poses, **presentation(root, read, folders, prior))
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), reedline=local_report(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, fitted_intervals(root, recorded))
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['reedline']['circuits'])


def browser(root, folders, i):
    view.browser(root, folders, i)
    if i:
        def harbor(tag):
            return json.loads((root / (tag + '-views.json')).read_bytes())['harbor']
        if harbor('before') != harbor('after'):
            with tools.serve(folders[i], root, 7296) as url:
                for name in ('repeat', 'repeat2'):
                    tools.run('detent_checks', 'capture', url, root / (name + '-views.json'))


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
