"""Compare the Brineglass and Cobaltshift releases on isolated servers."""
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import sys
from unittest.mock import patch

import brineglass_checks as previous
import goldtrace_checks as view
import sailframe_checks as tools
import tuglight_checks as suite
from brineglass_checks import BOTH, digest, fields, write, sync_playwright

BASELINE = suite.ARCHIVE / 'brineglass/checks/regression.json'
WORLD = 'kiln-arcade'
SCRIPT = 'assets/worlds/kiln-arcade/foundry.js'
SCRIPT_HASH = 'd345730a685faa816bdf92978a667c4350ab17c7a15324073c814da0a9130c17'
PLATES = {
    'assets/sector-atlas/04-crew-now.webp': '14e5f9e6536016bfdbdfdf208c320204582d943c423ffac4dfec2db7245d3bf0',
}
GEOMETRY = previous.GEOMETRY.replace('harbor', WORLD)
CAMERAS = previous.CAMERAS.replace('waterTug', 'furnaces').replace('waterPoint', 'aidStation').replace(
    'frontlineStops(world,view.scene)[0]', 'frontlineStops(world,view.scene)[2]').replace(
    'i<21', "i<(id==='furnaces'?15:21)")



def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(CAMERAS, WORLD)
            for key, name in [('furnaces', 'Night furnaces'), ('aidStation', 'Aid station')]:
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
        tools.invoke('dotnet', bot, '--kiln-' + name, package, root / (tag + '-kiln-' + name + '.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')


def browser_local(root, package, i):
    out = str(root / (BOTH[i] + '-kiln'))
    with tools.serve(package, root, 7257 + i) as url:
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)


def arrivals(root, package, i):
    tools.invoke(sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py', BOTH[i], package,
                 root / 'arrivals', ('Brineglass', 'Cobaltshift')[i], '--world', 'kiln')


# Run the existing full-room damage runner with the three Kiln opening pairs in both directions.
SCENARIO = """
return KilnRoomDamage.Write(args[0], args[1], args[2]) ? 0 : 1;

internal static class KilnRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Kiln = new(
        "kiln-arcade", "mixedKiln", 6,
        "Compare all 128 directed pairs with uniform rosters. For C4/A3, C7/A7 and C8/A5, " +
        "also test nine model combinations and an isolated pair in both directions.",
        (shooter, target) => (shooter, target) is ("c4","a3") or ("a3","c4")
            or ("c7","a7") or ("a7","c7") or ("c8","a5") or ("a5","c8"),
        IsolatePair: true);

    internal static bool Write(string oldPackage, string newPackage, string output) =>
        OccupiedOpeningDamage.Write(oldPackage, newPackage, output, typeof(KilnRoomDamage), nameof(Capture), Kiln);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Kiln);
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
    project = directory / 'KilnRoomDamage.csproj'
    project.write_text(template.replace('wheeltrack_checks.cs', '*.cs'), encoding='utf8')
    tools.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', directory / 'obj',
                 '-p:GameDir=' + str(folders[1]), '-o', directory / 'run', '-v:q')
    tools.invoke('dotnet', directory / 'run/BotNavigationChecks.dll', *folders, root / 'damage.json')


def client(folders, urls, recorded, prior, revisions):
    story = 'frontline-tour.js'
    scenes = [SCRIPT, story]
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and new[SCRIPT] == SCRIPT_HASH
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(list(PLATES) + [k + e for k in scenes for e in ('', '.br', '.gz')])
    assert new[story] == 'a14a6a929b09bb24c3d8cc8de5649587ef4a028bd68a352ed09c11b93823edeb'
    before, after = [(folder / 'wwwroot' / story).read_text(encoding='utf8') for folder in folders]
    start = 'const start=stop(crew,"The AI held a splint'
    assert before.count(start) == 1 and after == before.replace(start, start.replace('crew', '{...crew,detailHeight:.31}'))
    served = scenes + sorted(k for k in atlas if k.split('/')[-1].startswith('04-'))
    assert len(served) == 8
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(tools.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(tools.served(url, path)).hexdigest() == files[path]
        tools.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), files = process.argv.slice(1)
            for(const file of files){
                const source = read(file)
                if (!source.equals(z.gunzipSync(read(file + '.gz'))) ||
                    !source.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            }
            """, *(folders[i] / 'wwwroot' / file for file in scenes))
    return dict(files=len(new), detailHeightM=.31, before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'harbor' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(428, 786), (446, 882)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 18
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def readback(read, key, revisions):
    a, b = [read(tag + '-' + key) for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 15 if key == 'furnaces' else 21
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
        # A blended edge can include both background and actor in one pixel.
        edge = occupied & first
        assert all(any(i + j not in first for j in (-481, -480, -479, -1, 1, 479, 480, 481)) for i in edge)
        assert len(edge) == (16 if (key, mode) == ('furnaces', 'WebGL') else 0)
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
    assert [c['pose'] for c in changed] == ['kiln-arcade/crew/0']
    extra = {key: readback(read, key, revisions[WORLD]) for key in ('furnaces', 'aidStation')}
    assert fields(extra['furnaces']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=143,
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, **extra)


def local(root, folders, i):
    with ThreadPoolExecutor(max_workers=1) as pool:
        tests = pool.submit(native_local, root, folders, i)
        browser_local(root, folders[i], i)
        arrivals(root, folders[i], i)
        if i:
            damage(root, folders)
        tests.result()


def circuits(read, revisions, hashes):
    def paired(rows, label='revision'):
        a, b = rows
        assert [r.pop(label) for r in rows] == revisions
        assert [r.pop('serverSha256') for r in rows] == hashes
        assert a == b
        return a

    route = paired([read(tag + '-kiln-return') for tag in BOTH])
    assert route['world'] == WORLD and route['tickRate'] == 60
    assert len(route['bots']) == 2 and all(len(t['turns']) == 41 for t in route['bots'])
    starts = route['protections']
    assert len(starts) == 2 and all(len(t['directed']) == 128 and not t['directPairs'] and
                                    not t['pulsePairs'] for t in starts)
    trips = route['trips']
    assert len(trips) == 4 and all(len(t['routes']) == 34 and len(t['crossings']) == 6 and
        len(t['sight']) == 8 and len(t['signalSight']) == 2 and len(t['rooms']) == 4 and
        not t['replans'] for t in trips)
    returns = [d['returnError'] for seat in route['doorReturns'] for d in seat['doors']]
    assert len(returns) == 160 and max(returns) <= .002

    data = read('damage')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    shots = paired([data[tag] for tag in BOTH], 'mapRevision')
    assert shots['acceptedShots'] == 137776
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == 760 and not any(f['interveningHits'] for f in shots['fixtures'])
    patterns = {}
    for hit in shots['damage']:
        pose = hit['pose']
        assert pose['target'] == hit['victim']
        key = pose['shooter'] + '>' + pose['target']
        offsets = {kind: [data['aims'][i]['metres'] for i in hit['aimIndices']
                          if data['aims'][i]['sweep'] == kind] for kind in ('legacy', 'chord')}
        assert patterns.setdefault(key, offsets) == offsets
    assert set(patterns) == {'a1>c8', 'a5>c6', 'a6>c7', 'a7>c6', 'a8>c8'}
    assert all(sum(map(len, row.values())) for row in patterns.values())
    assert len(shots['damage']) == 8 * len(patterns)
    return dict(sha256=digest(route), crossings=24, routes=136, rooms=16, sight=32, signalSight=8,
                botLegs=82, maxSpawnErrorM=max(t['spawnError'] for t in trips), doors=len(returns),
                maxDoorErrorM=max(returns), directedStarts=256, clearCentres=0, directHits=0,
                shots=shots['acceptedShots'], damagingShots=hits, damageSha256=digest(shots), openingPairs=patterns)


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
    assert timings['samples'] == 39569 and timings['paths'] == 32 and timings['arrivalFirsts']['races'] == 128
    for tag, rev, server, pub in zip(BOTH, revisions, hashes, publications, strict=True):
        assert read('arrivals/sealed/' + tag + '-kiln') == dict(timings, **pub)
        play = read(tag + '-kiln-encounters')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-kiln-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromJournal', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Stamped greenware', 'Fired glaze samples', 'Left mosaic workboard']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('shift-signal', 'trolley-splint'):
            rows = read(tag + '-kiln-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 96 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    samples = fields(timings, 'paths', 'samples', 'beforeEntry', 'atEntry', 'afterEntry', 'stoppedDelayTicks')
    return dict(circuits=circuits(read, revisions, hashes), cover=routes, controls=controls, encounters=live,
                movingSight=views, visits=tools.summarise(fixed), pursuits=tools.pursuit(moving),
                arrivals=dict(**samples, sha256=digest(timings)), openings=prior['races']['Kiln Arcade'])


def save_result(path, report):
    # Tuglight's aggregate writer names the local record after its original world.
    if path.name == 'regression.json':
        report = report.copy()
        report['kiln'] = report.pop('breakwater')
    write(path, report)


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, BASELINE=BASELINE, WORLD=WORLD, explore=actor_capture, breakwater=local, local_report=local_report,
            client=client, geometry_report=geometry_report, stations=stations, write=save_result):
        suite.main()
