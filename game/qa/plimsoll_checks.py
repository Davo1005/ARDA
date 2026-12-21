"""Compare Ripcord and Plimsoll across all sectors, with Cloudbell and Cinder controls."""
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import subprocess
import sys
from unittest.mock import patch

import brineglass_checks
import ripcord_checks as previous
import hemline_checks as library
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls
from waxmark_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH

BASELINE = suite.ARCHIVE / 'ripcord/checks/regression.json'
WORLD = 'cloudbell-conservatory'
SCRIPTS = {
    'assets/worlds/cloudbell-conservatory/vent.js': '5f6fa62b3db2c5eae4576893e8f1b4117d57a9cd3460f3769dc33e18b7516121',
    'yard.css': '55745db2e2ef92f758101a9c358df1b643abcae996d925e9fdd1c3e8b919ca1a',
    'frontline-tour.js': 'd1333330e85430b09e380914dddcc3f4d93c53c377788f42c7780d6a0196ddf0',
    'client.js': 'be876138c6de424c6eb6811d395c985f396c6e768d6f61acfa0fbd13efd2eacb',
}
PLATES = {
    'assets/sector-atlas/12-front-now.webp': '9c47953e2aeb69c45f56b783745eba344a24da319a5f0abe5dbef10e264bf01f',
    'assets/sector-atlas/12-crew-now.webp': '591143b8029de4d4a2c1fb3c1725a71c6f58c6a181c0ebc410fbbc9cc6dbdb06',
}
GEOMETRY = brineglass_checks.GEOMETRY.replace('harbor', WORLD)
CAMERAS = """async world => {
  const {crewView,frontlineStops}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await (await fetch('/api/arena?world='+world)).json();
  await view.setArena(map);
  const dome=crewView(world,view.scene);
  const front={...dome,x:-22.3,z:-7.184,yaw:Math.PI/2};
  const rear={...dome,x:-16.7,z:-7.184,yaw:-Math.PI/2};
  const poses={dome,water:frontlineStops(world,view.scene)[2],signal:frontlineStops(world,view.scene)[0],front,rear,
    lowFront:front,lowRear:rear,gauges:dome.alternate,lowGauges:dome.alternate,lowDome:dome};
  const result={revision:map.mapRevision};
  for(const [id,pose] of Object.entries(poses)){
    const {name,x,z,yaw}=pose;
    const walker=new SoloCamera(map,pose);
    walker.setKey('KeyW',true);
    const ticks=id==='water'?18:id==='signal'?13:15;
    for(let i=0;i<ticks;i++)walker.step(1/60);
    const distance=Math.hypot(walker.x-x,walker.z-z);
    if(Math.abs(distance-.1*ticks)>1e-6)throw Error('blocked '+name+' '+distance);
    result[id]={name,x,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
  }
  return result;
}"""
POSES = ('dome','water','signal','front','rear','lowFront','lowRear','gauges','lowGauges','lowDome')
MESH = GEOMETRY.split('    async function hash')[0] + """
    return {revision:arena.mapRevision, mesh:result.meshes.find(m=>m.id==='frontline-salvage'),
            instance:result.instances.find(v=>v.mesh==='frontline-salvage')};
}"""


def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            write(root / (tag + '-tanks.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in POSES:
                pose = scene[key]
                assert pose['name'] == {'gauges':'Twin gauges','lowGauges':'Twin gauges', 'water':'Water point','signal':'Signal relay'}.get(key,'Glass dome')
                camera = dict(id='observer', y=0, crouching=key.startswith('low'), **fields(pose, 'x', 'z', 'yaw'))
                config = dict(camera=camera, targets=[dict(**pose['actor'], crouching=c) for c in (False, True)],
                              targetTeam='cyan', model='fitter', slot=18, low=False)
                for zoom in (1, 2):
                    page.evaluate('z=>{view.exploreMagnified=z===2; view.depot.stillReady=false; '
                                  'view.depot.lastView=null;view.movement.reset()}', zoom)
                    masks = page.evaluate(view.DEPTH.replace('337.5,', f'{337.5*zoom},'), config)['samples']
                    raw = view.RAW.replace("if(hashes[0]===hashes[1])throw Error('No actor contribution '+mode);", "")
                    colour = page.evaluate(raw, config)
                    write(root / f'{tag}-{key}-{zoom}.json', dict(config=config, masks=masks, colour=colour,
                          zoom=zoom, distance=pose['distance'], revision=scene['revision']))


# Preserve the actual WebGL coverage for partially sampled silhouette pixels.
ALPHA = view.DEPTH.replace(
    'const digest=await crypto.subtle.digest',
    """if(!clearDepth && tier===1 && !crouching){
       let bytes='';
       for(let i=0;i<alpha.length;i+=4096)bytes+=String.fromCharCode(...alpha.slice(i,i+4096));
       sample.coverage=btoa(bytes);
    }
    const digest=await crypto.subtle.digest""")


def alpha(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            page.evaluate(CAMERAS, WORLD)
            for key in POSES:
                for zoom in (1, 2):
                    saved = json.loads((root / f'{tag}-{key}-{zoom}.json').read_bytes())
                    page.evaluate('z=>{view.exploreMagnified=z===2; view.depot.stillReady=false; '
                                  'view.depot.lastView=null;view.movement.reset()}', zoom)
                    masks = page.evaluate(ALPHA.replace('337.5,', f'{337.5*zoom},'), saved['config'])['samples']
                    coverage = b64decode(masks[0].pop('coverage'))
                    assert masks == saved['masks'] and sha256(coverage).hexdigest() == masks[0]['visibleHash']
                    (root / f'{tag}-{key}-{zoom}.alpha').write_bytes(coverage)



# Reuse the common full-room shooter with both directions for six archived opening races and the two damage pairs.
SCENARIO = """
return DomeRoomDamage.Write(args[0],args[1],args[2]) ? 0 : 1;

internal static class DomeRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Cloudbell = new(
        "cloudbell-conservatory", "mixedCloudbell", 16,
        "All 128 directed pairs in uniform rooms, eight contact pairs with nine model combinations " +
        "and as isolated pairs in both directions.",
        (shooter, target) => (shooter[0] == 'c' ? (shooter,target) : (target,shooter))
            is ("c6","a6") or ("c6","a4") or ("c6","a7") or ("c7","a6") or ("c1","a1") or ("c2","a4")
            or ("c2","a2") or ("c8","a1"),
        IsolatePair: true);

    internal static bool Write(string oldPackage, string newPackage, string output) =>
        OccupiedOpeningDamage.Write(oldPackage, newPackage, output, typeof(DomeRoomDamage), nameof(Capture), Cloudbell);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Cloudbell);
}
"""


def damage(root, folders):
    with patch.object(previous, 'SCENARIO', SCENARIO):
        previous.damage(root, folders)


def explore(root, package, i):
    actor_capture(root, package, i)
    alpha(root, package, i)
    library.actor_capture(root, package, i)


def local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        tools.invoke('dotnet', bot, '--cloudbell-return', package, root / (tag + '-return.json'))
        tools.invoke('dotnet', bot, '--cloudbell-encounters', package, root / (tag + '-rooms.json'))
        if i:
            tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with tools.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=2) as pool:
        rooms = pool.submit(encounters)
        arrivals = pool.submit(tools.invoke, sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py',
                               tag, package, root / 'arrivals', ('Ripcord', 'Plimsoll')[i], '--world', 'cloudbell')
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome',
                  '--evidence', root / (tag + '-walk'))
        tools.run('ferry_banks_check', url, root / (tag + '-panels'), '--world', WORLD)
        rooms.result()
        arrivals.result()
    if i:
        damage(root, folders)


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(list(PLATES) + [k + ext for k in SCRIPTS for ext in ('', '.br', '.gz')])
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('12-'))
    assert len(served) == 10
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
                story=story(folders), preview=recertify(folders[1]), layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'saffron-tideworks' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(504, 1068), (534, 1188)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 30
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def tanks_report(read, revisions):
    a, b = (read(tag + '-tanks') for tag in BOTH)
    assert [a['revision'], b['revision']] == revisions
    assert a['instance'] == b['instance'] == dict(mesh='frontline-salvage', position=[-19.5,0,-6.5],
        rotationY=1.5707963267948966, scale=[3,2.05,1.2])

    def faces(mesh):
        return Counter((f['material'], tuple(tuple(mesh['vertices'][i]) for i in f['indices']))
                       for f in mesh['faces'])

    original, candidate = faces(a['mesh']), faces(b['mesh'])
    added = candidate - original
    assert not original - candidate and sum(added.values()) == 30
    levels = {0.168:1.493, 0.684:1.383, 1.182:1.579}
    floats = {}
    for material, points in added.elements():
        assert len(points) == 4
        xs, ys, ds = zip(*[(round(3*x,5),round(2.05*y,5),round(1.2*d,5)) for x,y,d in points])
        assert min(ds) == max(ds)
        centre = round((min(xs) + max(xs))/2, 4)
        level = levels[centre]
        key = (centre, 'front' if ds[0] < 0 else 'rear')
        assert max(ys) < 1.604 and max(abs(x-centre) for x in xs) <= .06601
        floats.setdefault(key, []).append((material,round(min(ys)-level,5),round(max(ys)-level,5),abs(ds[0])))
    expected = sorted([('vtGlass',-.043,.009,.482), ('vtDial',-.036,.006,.484), ('vtPeak',-.029,.003,.486),
                       ('vtDial',-.0245,.0045,.488), ('vtCool',-.0495,-.0445,.482)])
    assert len(floats)==6 and all(sorted(f) == expected for f in floats.values())
    limit = 1.604 - max(levels.values()) - .009
    return dict(placement=a['instance'], levels=list(levels.items()), floats=len(floats), facesEach=len(expected),
                minLimitGapMm=round(1000*limit,2), retained=sum(original.values()), added=sum(added.values()),
                changes=digest(sorted(added.elements())))


def readback(root, read, route, zoom, revisions):
    key = f'{route}-{zoom}'
    a, b = [read(f'{tag}-{key}') for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['zoom'] == b['zoom'] == zoom and a['config'] == b['config']
    assert a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = {'water':18, 'signal':13}.get(route, 15)
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    visible = [m['visible'] for m in b['masks']]
    assert all(visible) and a['config']['camera']['crouching'] == route.startswith('low')
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), visible=visible, ticks=ticks,
                  metres=a['distance'], zoom=zoom)
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first and first == last
        outside = occupied - empty
        residue = []
        edge = occupied & first
        coverage = {}
        if mode == 'WebGL':
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
            # A half-covered sample can move by one green unit after resolves.
            if outside:
                assert route == 'lowFront' and zoom == 1 and outside == {54 * 480 + 169}
                i, = outside
                assert after[i] == 128 and x[4*i:4*i+4] == u[4*i:4*i+4]
                rgb = [list(q[4*i:4*i+4]) for q in (y, v)]
                assert rgb == [[20,41,54,255], [20,42,54,255]]
                residue.append(dict(x=i%480, y=i//480, alpha=after[i], rgba=rgb))
        else:
            assert not outside
            assert all(any(i+p not in first for p in (-481,-480,-479,-1,1,479,480,481)) for i in edge)
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last), paintPixels=len(empty),
                            occupiedChanges=len(occupied), occluded=len(empty - occupied), overlap=len(edge),
                            edgeAlpha=coverage, outside=len(outside), residue=residue, hashes=hashes)
    return result


def manual_cinder(read, recorded):
    hemline = json.loads(previous.BASELINE.read_bytes())
    current = previous.manual_cinder(read, hemline)
    assert current == recorded['stations']['manualCinder']
    return current


def stations(root, read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    assert digest(before) == recorded['stations']['afterSha256']
    assert before.keys() == after.keys() and len(before) == 24
    repeat = {}
    if after['observatory'] != before['observatory']:
        # Keep the first sample and require two further complete captures to match.
        retry = read('repeat-views')
        assert retry == read('repeat2-views') and retry['observatory'] == before['observatory']
        assert all(after[w] == row for w, row in retry.items() if w != 'observatory')
        frames = ('crew', 'cover', 'machine')
        assert all(dict(after['observatory'][k], hashes=None) == dict(retry['observatory'][k], hashes=None) for k in frames)
        assert {k:v for k,v in after['observatory'].items() if k not in frames} == {
            k:v for k,v in retry['observatory'].items() if k not in frames}
        repeat = dict(initial=digest(after), first=digest(retry), second=digest(read('repeat2-views')),
                      initialParallax={k: after['observatory'][k]['hashes'] for k in frames})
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
    assert [c['pose'] for c in changed] == [WORLD + '/crew/0', WORLD + '/crew/1']
    extra = {route + ('' if zoom == 1 else '2x'): readback(root, read, route, zoom, revisions[WORLD])
             for route in POSES for zoom in (1, 2)}
    assert fields(extra['dome']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, repeat=repeat,
                manualCinder=manual_cinder(read, recorded), **extra)


def circuits(read, revisions, hashes):
    rows = [read(tag + '-return') for tag in BOTH]
    assert [r.pop('revision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    a, b = rows
    assert a == b and a['world'] == WORLD and a['tickRate'] == 60
    assert len(a['trips']) == 4 and len(a['bots']) == 2 and all(len(t['turns']) == 41 for t in a['bots'])
    assert len(a['doorReturns']) == 32 and len(a['protections']) == 2
    for t in a['doorReturns']:
        assert len(t['doors']) == 4 and len(t['shelterReturns']) == 3 and not t['replans']
    error = max(v['returnError'] for t in a['doorReturns'] for v in t['doors'] + t['shelterReturns'])
    assert error <= .002
    for stance in a['protections']:
        assert len(stance['matrices']) == 2
        for m in stance['matrices']:
            assert m['opposingSeatsPerStart'] == 8 and m['lines'] == m['pulses'] == [0] * 8
    trips = a['trips']
    assert all(len(t['routes']) == 32 and len(t['crossings']) == 6 and len(t['sight']) == 34
               and len(t['views']) == 5 and len(t['detailSight']) == 4 and len(t['fernBends']) == 2
               and not t['replans'] and len(t['rooms']) == 3 for t in trips)
    return dict(sha256=digest(a), crossings=24, routes=128, rooms=12, sight=136, botLegs=82,
                maxSpawnErrorM=max(t['spawnError'] for t in trips), doorReturns=128, viewReturns=20,
                shelterReturns=96, panelSight=16, maxDoorErrorM=error,
                fernBends=8, protectedStarts=256)


def shots_report(read, revisions, hashes):
    data = read('corners')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    rows = [data[tag] for tag in BOTH]
    assert [r.pop('mapRevision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    shots, candidate = rows
    assert shots == candidate and shots['acceptedShots'] == 181376
    fixtures = {f['fixture']: fields(f, 'acceptedShots', 'damagingShots', 'intendedHits', 'interveningHits',
                                    'byShooterAndVictim') for f in shots['fixtures']}
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedCloudbell', 'isolatedPair'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage'])
    assert hits == 3024
    for key, fixture in fixtures.items():
        scale = 9 if key == 'mixedCloudbell' else 1
        assert fixture['byShooterAndVictim'] == {'a2>c2':4*scale, 'c2>a2':176*scale, 'c8>a1':72*scale}
    return dict(acceptedShots=shots['acceptedShots'], damagingShots=hits, fixtures=fixtures, sha256=digest(shots))


def arrivals(read, revisions, hashes):
    data = read('arrivals/sealed/comparison')
    assert [r['mapRevision'] for r in data['publications']] == revisions
    assert [r['serverSha256'] for r in data['publications']] == hashes
    assert data['samples'] == 45044 and data['paths'] == 32 and data['tickRate'] == 60
    assert data['arrivalFirsts']['races'] == 128
    assert data['patrolLegs'] == {'cyan': 41, 'amber': 41}
    return fields(data, 'samples', 'paths', 'tickRate', 'arrivalFirsts', 'fingerprints',
                  'splitWindows', 'oneTickOpenings', 'oneTickWindows', 'beforeEntry', 'atEntry', 'afterEntry', 'patrolLegs')


def panels(read, revisions):
    out = {}
    for stop in ('roof-vent', 'twin-gauges'):
        groups = [read(tag + '-panels/' + stop) for tag in BOTH]
        settled, frames = [], {}
        for tag, revision, rows in zip(BOTH, revisions, groups, strict=True):
            assert [r['width'] for r in rows] == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == revision and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and r['muted']
                       and not r['pageErrors'] for r in rows)
            settled.append([fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows])
            images = rows[0]['phoneFrames']
            assert [r['zoom'] for r in images] == [1, 2]
            assert images[0]['size'] == images[1]['size'] and images[0]['size'][0] == 288
            frames[tag] = images[0]['size']
        assert settled[0] == settled[1]
        out[stop] = dict(controls=settled[0], phonePixels=frames)
    return out


def browser(root, folders, i):
    view.browser(root, folders, i)
    if i:
        def check(tag):
            return json.loads((root / (tag + '-views.json')).read_bytes())['observatory']
        if check('before') != check('after'):
            with tools.serve(folders[i], root, 7296) as url:
                for name in ('repeat','repeat2'):
                    tools.run('detent_checks', 'capture', url, root / (name + '-views.json'))


TOUR = """
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {resolve} from "node:path";
const output={};
for(const path of process.argv.slice(1)){
  const mod=await import(pathToFileURL(resolve(path,"wwwroot/frontline-tour.js")));
  const layouts=JSON.parse(readFileSync(resolve(path,"wwwroot/assets/frontlines.json")));
  const rows=output[path]={};
  for(const [world,frontline] of Object.entries(layouts)){
    const scene={frontline};
    const crew=mod.crewView(world,scene),cover=mod.coverView(world,scene),machine=mod.machineLog(world,scene);
    const story=world==="cloudbell-conservatory"?mod.fieldStory(world,crew,cover,machine):null;
    rows[world]={crew,machine,cover,story};
  }
}
process.stdout.write(JSON.stringify(Object.values(output)));
"""


def story(folders):
    rows = json.loads(subprocess.check_output(['node','--input-type=module','-e',TOUR,*folders]))
    assert len(rows[0]) == len(rows[1]) == 24
    a, b = (m[WORLD] for m in rows)
    shift = b['crew'].pop('detailHeight')
    assert shift == .22 and b['crew']['name'] == 'Glass dome'
    views = b['story']['views']
    assert len(views) == 12 and views[9]['name'] == 'Glass dome'
    assert views[9].pop('detailHeight') == shift
    assert b['story']['choices'][8][0] == dict(label='Two', step=9)
    assert rows[0] == rows[1]
    return dict(crewShift=shift, retryShift=shift, retryIndex=9, views=len(views), common=digest(rows[0]))


def recertify(final):
    """If the first preview is present, prove the server and art were carried over."""
    pilot = final.parent / 'plimsoll-live'
    if not pilot.is_dir() or pilot == final:
        return None

    def package(folder):
        return {p.relative_to(folder).as_posix(): sha256(p.read_bytes()).hexdigest()
                for p in sorted(folder.rglob('*')) if p.is_file()}

    a, b = package(pilot), package(final)
    assert a.keys() == b.keys()
    delta = {path:[digest, b[path]] for path,digest in a.items() if b[path] != digest}
    assert set(delta) == {'PrismYard.Server.staticwebassets.endpoints.json',
                          'wwwroot/frontline-tour.js', 'wwwroot/frontline-tour.js.gz', 'wwwroot/frontline-tour.js.br'}
    first, last = [(p / 'wwwroot/frontline-tour.js').read_bytes() for p in (pilot, final)]
    assert first.replace(b'stop.lowPanel=false', b'stop.detailHeight=.22') == last
    return dict(files=len(a), before=digest(a), after=digest(b), delta=delta)


def local_report(read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-rooms')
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
            assert steps['stops'] == ['Copper cups', 'Trough overflow', 'Propagation bench']
            steps = fields(steps, 'input', 'stops', 'finishClue')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 80 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    traces = circuits(read, revisions, hashes)
    shots = shots_report(read, revisions, hashes)
    traces.update(shots=shots['acceptedShots'], damagingShots=shots['damagingShots'])
    return dict(circuits=traces, shots=shots, cover=routes, controls=controls, encounters=live,
                arrivals=arrivals(read, revisions, hashes),
                panels=panels(read, revisions), tanks=tanks_report(read, revisions), movingSight=views,
                visits=tools.summarise(fixed), pursuits=tools.pursuit(moving),
                openings=prior['races']['Cloudbell Conservatory'])


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(tools.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    poses = stations(root, read, recorded)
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
                  assemblies=dict(zip(BOTH, hashes)), cloudbell=local_report(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['cloudbell']['circuits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
