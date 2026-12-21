"""Compare Copperband and Waxmark across all sectors with Tideglass Works controls."""
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import sys
from unittest.mock import patch

import brineglass_checks as art
import sailframe_checks as tools
import goldtrace_checks as view
import sealwake_checks as suite
from sealwake_checks import local_report as paired_report
from sealwake_checks import BOTH, digest, fields, write, sync_playwright


BASELINE = suite.ARCHIVE / 'copperband/checks/regression.json'
WORLD = 'tideglass-works'
SCRIPT = 'assets/worlds/tideglass-works/flask.js'
SCRIPT_HASH = '19165c58deed56aa3b721390023e22dc0d3f624b4edfd4b6f520cf4e215c3dcb'
PLATES = {
    'assets/sector-atlas/07-crew-now.webp': '22b9e7a3c06f044b0342c284495318fd634d64b85a0e529136c08c3797a83dd9',
    'assets/sector-atlas/07-front-now.webp': '7db57f2b7785c516bf4b7821efcbfe5de977a581fdb904bb88133d2beafcda20',
}
GEOMETRY = art.GEOMETRY.replace('harbor', WORLD)
CAMERAS = art.CAMERAS.replace('waterTug', 'halfGate').replace(
    'i<21', "i<(id==='halfGate'?18:14)")


def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(CAMERAS, WORLD)
            for key, name in [('halfGate', 'Half gate'), ('waterPoint', 'Water point')]:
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
        tools.invoke('dotnet', bot, '--tideglass-' + name, package, root / (tag + '-tideglass-' + name + '.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')


def browser_local(root, package, i):
    out = str(root / (BOTH[i] + '-tideglass'))
    with tools.serve(package, root, 7257 + i) as url:
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)


def arrivals(root, package, i):
    tools.invoke(sys.executable, '-B', tools.QA / 'TideglassArrivals/run.py', BOTH[i], package,
                 root / 'arrivals', ('Copperband', 'Waxmark')[i])


def tour(root, package, i):
    with tools.serve(package, root, 7276 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
            rows = [suite.tour(browser, url, w, h, True) for w, h in [(360, 740), (1920, 1200)]]
            write(root / (BOTH[i] + '-explore.json'), rows)


# Run the existing full-room damage runner with the two median Tideglass races in both directions.
SCENARIO = """
return TideglassRoomDamage.Write(args[0], args[1], args[2]) ? 0 : 1;

internal static class TideglassRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Tideglass = new(
        "tideglass-works", "mixedTideglass", 4,
        "Compare all 128 directed pairs with uniform rosters. For C4/A6 and C6/A4, " +
        "also test nine model combinations and an isolated pair in both directions.",
        (shooter, target) => (shooter, target) is ("c4","a6") or ("a6","c4")
            or ("c6","a4") or ("a4","c6"),
        IsolatePair: true);

    internal static bool Write(string oldPackage, string newPackage, string output) =>
        OccupiedOpeningDamage.Write(oldPackage, newPackage, output, typeof(TideglassRoomDamage), nameof(Capture), Tideglass);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Tideglass);
}
"""


def damage(root, folders):
    directory = root / 'occupied'
    directory.mkdir(exist_ok=True)
    template = (tools.QA / 'wheeltrack_checks.csproj').read_text(encoding='utf8')
    files = ('RoomDamageReplay.cs', 'OccupiedOpeningDamage.cs')
    for name in files:
        (directory / name).write_bytes((tools.QA / 'BotNavigationChecks' / name).read_bytes())
    (directory / 'Scenario.cs').write_text(SCENARIO, encoding='utf8')
    project = directory / 'TideglassRoomDamage.csproj'
    project.write_text(template.replace('wheeltrack_checks.cs', '*.cs'), encoding='utf8')
    tools.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', directory / 'obj',
                 '-p:GameDir=' + str(folders[1]), '-o', directory / 'run', '-v:q')
    tools.invoke('dotnet', directory / 'run/BotNavigationChecks.dll', *folders, root / 'damage.json')


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and new[SCRIPT] == SCRIPT_HASH
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(PLATES) + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('07-'))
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
        reference = previous['after'] if world == 'salt-archive' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'tideglass-pump' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(178, 804), (232, 1020)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 54
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def readback(read, key, revisions):
    a, b = [read(tag + '-' + key) for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 18 if key == 'halfGate' else 14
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
    assert [c['pose'] for c in changed] == ['tideglass-works/crew/0', 'tideglass-works/crew/1']
    extra = {key: readback(read, key, revisions[WORLD]) for key in ('halfGate', 'waterPoint')}
    assert fields(extra['halfGate']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, **extra)


def local(root, folders, i):
    with ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(native_local, root, folders, i)
        browser_local(root, folders[i], i)
        arrivals(root, folders[i], i)
        if i:
            damage(root, folders)
        rooms.result()


def explore(root, package, i):
    actor_capture(root, package, i)
    tour(root, package, i)


def explore_report(read, revisions):
    before, after = [read(tag + '-explore') for tag in BOTH]
    paths = []
    for a, b in zip(before, after, strict=True):
        assert [a.pop('revision'), b.pop('revision')] == revisions
        first, second = a.pop('records'), b.pop('records')
        assert a == b and len(first) == 30
        edited = []
        for x, y in zip(first, second, strict=True):
            assert dict(x, rgba=None) == dict(y, rgba=None)
            assert x['checked'] == (x['stage'] == 'safe')
            assert (x['rgba'] != y['rgba']) == (x['action'] in ('Send water', 'Find loop'))
            if x['rgba'] != y['rgba']:
                edited.append(fields(x, 'name', 'action', 'stage', 'zoom'))
        for zoom in (1, 2):
            def frames(stage):
                return [x['rgba'] for x in second if x['stage'] == stage and x['zoom'] == zoom]

            load, tow, safe = frames('load'), frames('tow'), frames('safe')
            assert list(map(len, (load, tow, safe))) == [3, 2, 1]
            assert len(set(load)) == len(set(tow)) == 1 and len(set(load + tow + safe)) == 3
        assert len(edited) == 4
        paths.append(dict(**a, changed=edited, beforeSha256=digest(first), afterSha256=digest(second)))
    assert [r['width'] for r in paths] == [360, 1920]
    return dict(rendererMs=1250, reducedMotion=True, matched=52, changed=8, poses=60, runs=paths)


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
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedTideglass', 'isolatedPair'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage']) == 424
    patterns = {}
    for hit in shots['damage']:
        pose = hit['pose']
        assert pose['target'] == hit['victim'] and hit['fixture'].startswith('uniform')
        key = pose['shooter'] + '>' + pose['target']
        offsets = {kind: [data['aims'][i]['metres'] for i in hit['aimIndices']
                          if data['aims'][i]['sweep'] == kind] for kind in ('legacy', 'chord')}
        assert patterns.setdefault(key, offsets) == offsets
    assert set(patterns) == {'c2>a6', 'c7>a6'} and len(shots['damage']) == 16
    return dict(acceptedShots=shots['acceptedShots'], damagingShots=hits, fixtures=fixtures,
                offsets=patterns, sha256=digest(shots))


def local_report(read, revisions, hashes, prior):
    def local_data(name):
        return read(name.replace('-tideglass-rooms', '-tideglass-encounters'))

    result = paired_report(local_data, revisions, hashes, prior)
    result['shots'] = shots_report(read, revisions, hashes)
    native = read('after-tideglass-return')
    errors = [d['returnError'] for seat in native['doorReturns'] for d in seat['doors']]
    assert len(errors) == 96 and max(errors) <= .002
    result['circuits'].update(shots=result['shots']['acceptedShots'],
                              damagingShots=result['shots']['damagingShots'], maxDoorErrorM=max(errors))
    return result


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, BASELINE=BASELINE, explore=explore, explore_report=explore_report, tideglass=local,
            local_report=local_report, client=client, geometry_report=geometry_report, stations=stations):
        suite.main()
