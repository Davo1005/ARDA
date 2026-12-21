"""Compare the final Potsherd publication and Rivetmark with both Opal Viaduct teams."""
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import sys
from unittest.mock import patch

from PIL import Image, ImageChops

import brineglass_checks
import loomshade_checks as previous
import twinfoil_checks as tour
from potsherd_checks import browser
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls
from waxmark_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH

BASELINE = suite.ARCHIVE / 'potsherd/checks/regression.json'
FINAL = suite.ARCHIVE / 'potsherd/final.json'
CLIENT = '0b78f4ea3e3f67f1d21c735f4c65d70b737997531b32773d0c8ab6090cb0fcee'
WORLD = 'opal-viaduct'
SCRIPTS = {
    'assets/worlds/opal-viaduct/trestle.js': '349335eb043504bce9a43b57b4f1d5b3839f7fd40e8f4130cb8daeee17785b20',
    'yard.css': '7bd8c6cbacbe5fc9cd649be1e17383fb2a4b8d4c706d4ba122f04463bde9fbca',
}
PLATES = {
    'assets/sector-atlas/09-crew-now.webp': '461e90e45f4c8e38c233c9a7b84cddfd4a21dce1330186dc1f9a0608b0e8f26d',
    'assets/sector-atlas/09-front-now.webp': '77299d41e5c4cf4e8b623644f0e680c35a7f94554a5af8b706a5b9efbfa08961',
}
GEOMETRY = brineglass_checks.GEOMETRY.replace('harbor', WORLD)
CAMERAS = brineglass_checks.CAMERAS.replace('crewView,frontlineStops', 'crewView,coverView,frontlineStops').replace("waterPoint:frontlineStops(world,view.scene)[0]",
    "surveyVan:frontlineStops(world,view.scene)[0],nearVan:frontlineStops(world,view.scene)[0],surveyPanels:coverView(world,view.scene)").replace('waterTug', 'brokenSpan').replace(
    'i<21', "i<(id==='brokenSpan'?19:id==='surveyVan'?25:id==='surveyPanels'?41:15)")


def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(CAMERAS, WORLD)
            for key, name in [('brokenSpan', 'Broken span'), ('surveyVan', 'Survey van'), ('nearVan', 'Survey van'),
                              ('surveyPanels', 'Survey panels')]:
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


# Run the existing full-room damage runner with the two surveyed Opal races in both directions.
SCENARIO = """
return OpalRoomDamage.Write(args[0], args[1], args[2]) ? 0 : 1;

internal static class OpalRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Opal = new(
        "opal-viaduct", "mixedOpal", 4,
        "Compare all 128 directed pairs with uniform rosters. For C8/A3 and C8/A8, " +
        "also test nine model combinations and an isolated pair in both directions.",
        (shooter, target) => (shooter, target) is ("c8","a3") or ("a3","c8")
            or ("c8","a8") or ("a8","c8"),
        IsolatePair: true);

    internal static bool Write(string oldPackage, string newPackage, string output) =>
        OccupiedOpeningDamage.Write(oldPackage, newPackage, output, typeof(OpalRoomDamage), nameof(Capture), Opal);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Opal);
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
    project = directory / 'OpalRoomDamage.csproj'
    project.write_text(template.replace('wheeltrack_checks.cs', '*.cs'), encoding='utf8')
    tools.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', directory / 'obj',
                 '-p:GameDir=' + str(folders[1]), '-o', directory / 'run', '-v:q')
    tools.invoke('dotnet', directory / 'run/BotNavigationChecks.dll', *folders, root / 'damage.json')


def explore(root, package, i):
    actor_capture(root, package, i)
    tour.explore(root, package, i)
    previous.flight(root, package, i)


def local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / (tag + '-opal'))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        tools.invoke('dotnet', bot, '--opal-return', package, out + '-return.json')
        tools.invoke('dotnet', bot, '--opal-sight', package, out + '-rays.json')
        tools.invoke('dotnet', bot, '--opal-encounters', package, out + '-rooms.json')
        if i:
            tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with tools.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=2) as pool:
        rooms = pool.submit(encounters)
        arrivals = pool.submit(tools.invoke, sys.executable, '-B', tools.QA / 'OpalArrivals/run.py',
                               tag, package, root / 'arrivals', ('Potsherd', 'Rivetmark')[i])
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        tools.run('waypost_tour_check', url, out + '-tour')
        rooms.result()
        arrivals.result()
    if i:
        damage(root, folders)


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    seal = json.loads(FINAL.read_bytes())
    assert seal['sameServer'] == recorded['assemblies']['after'] and seal['finalClient'] == old['client.js']
    assert seal['checks'] == sha256(BASELINE.read_bytes()).hexdigest()
    assert digest(old) == CLIENT and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(list(PLATES) + [k + ext for k in SCRIPTS for ext in ('', '.br', '.gz')])
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('09-'))
    assert len(served) == 8
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(tools.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(tools.served(url, path)).hexdigest() == files[path]
        tools.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib')
            for (const file of process.argv.slice(1)) {
                const source = read(file)
                if (!source.equals(z.gunzipSync(read(file + '.gz'))) ||
                    !source.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            }
            """, *(folders[i] / 'wwwroot' / path for path in SCRIPTS))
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
        reference = previous['after'] if world == 'reedline-conservatory' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'survey-van' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(210, 876), (306, 1260)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 96
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def readback(read, key, revisions):
    a, b = [read(tag + '-' + key) for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = {'brokenSpan': 19, 'nearVan': 15, 'surveyVan': 25, 'surveyPanels': 41}[key]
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
        # A partially covered boundary pixel can retain some of the background colour.
        boundary = {n for n in edge if any(p not in first for p in (n-480, n+480, n-1, n+1))}
        assert boundary == edge
        assert not edge or (key == 'surveyVan' and mode == 'WebGL' and len(edge) <= 3)
        samples = [dict(x=n % 480, y=n // 480, rgba=[list(row[4*n:4*n+4]) for row in raw])
                   for n in sorted(edge)]
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last),
                            paintPixels=len(empty), occupiedChanges=len(occupied),
                            occluded=len(empty - occupied), overlap=len(edge), boundary=samples,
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
        assert dict(a, crew=None, cover=None, revision=None) == dict(b, crew=None, cover=None, revision=None)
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
    assert [c['pose'] for c in changed] == [
        f'{WORLD}/{name}/{i}' for name in ('crew', 'cover') for i in (0, 1)]
    extra = {key: readback(read, key, revisions[WORLD]) for key in (
        'brokenSpan', 'surveyVan', 'nearVan', 'surveyPanels')}
    assert fields(extra['brokenSpan']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    assert fields(extra['surveyPanels']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['cover'], 'x', 'z', 'yaw')
    assert extra['surveyVan']['pose']['camera'] == extra['nearVan']['pose']['camera']
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, repeat=repeat, **extra)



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
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedOpal', 'isolatedPair'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage']) == 1512
    damage = {'a1>c8': 196, 'a2>c2': 48, 'a6>c5': 176, 'a6>c7': 76, 'c5>a6': 108, 'c6>a5': 152}
    for name, fixture in fixtures.items():
        assert fixture['byShooterAndVictim'] == (damage if name.startswith('uniform') else {})
    return dict(acceptedShots=shots['acceptedShots'], damagingShots=hits, fixtures=fixtures, sha256=digest(shots))


def explore_report(root, read, revisions):
    old, new = (read(tag + '-explore') for tag in BOTH)
    records, changed = [], []
    for a, b in zip(old, new, strict=True):
        assert [a.pop('revision'), b.pop('revision')] == revisions
        first, second = a.pop('records'), b.pop('records')
        assert a == b and len(first) == len(second) == 32
        for i, (before, after) in enumerate(zip(first, second, strict=True)):
            assert dict(before, rgba=None) == dict(after, rgba=None)
            if before['rgba'] == after['rgba']:
                continue
            frames = []
            for tag, row in zip(BOTH, (before, after), strict=True):
                with Image.open(root / (tag + '-explore') / f"{a['width']}-{i}.png") as image:
                    assert sha256(image.convert('RGBA').tobytes()).hexdigest() == row['rgba']
                    frames.append(image.convert('RGB'))
            r, g, b = ImageChops.difference(*frames).split()
            delta = ImageChops.lighter(r, ImageChops.lighter(g, b))
            count = sum(delta.histogram()[1:])
            assert count > 0 and before['step'] == 'van'
            changed.append(dict(width=a['width'], zoom=before['zoom'], pixels=count, bounds=delta.getbbox(),
                                before=before['rgba'], after=after['rgba']))
        for frames in (first, second):
            assert [v['rgba'] for v in frames[12:14]] == [v['rgba'] for v in frames[-2:]]
        records.append(dict(**a, before=digest(first), after=digest(second)))
    assert [(r['width'], r['zoom']) for r in changed] == [(w, z) for w in (360, 1920) for z in (2, 1)]
    return dict(rendererMs=1250, reducedMotion=True, matched=60, changed=changed, poses=64, runs=records)


def flight_report(read):
    a, b = (read(tag + '-flight') for tag in BOTH)
    assert a == b and a['lights'] == 108 and len(a['safe']) == 121
    assert set(a['stages']) == {'launch', 'stall', 'soar', 'safe'}
    assert all(len(v) == 121 for v in a['stages'].values())
    return dict(lights=a['lights'], samples=484, sha256=digest(a))


def local_report(root, read, revisions, hashes, prior):
    with patch.multiple(previous, flight_report=flight_report, explore_report=explore_report):
        result = previous.local_report(root, read, revisions, hashes, prior)
    shots = result['shots'] = shots_report(read, revisions, hashes)
    returns = read('after-opal-return')['doorReturns']
    assert all(len(t['shelterReturns']) == 3 and not t['replans'] for t in returns)
    error = max(v['returnError'] for t in returns for v in t['doors'] + t['shelterReturns'])
    assert error <= .002
    result['circuits'].update(shots=shots['acceptedShots'], damagingShots=shots['damagingShots'],
                              shelterReturns=96, maxDoorErrorM=error)
    return result


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(tools.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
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


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
