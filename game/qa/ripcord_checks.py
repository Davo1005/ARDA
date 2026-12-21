"""Compare Hemline and Ripcord across all sectors, with Saffron and Cinder controls."""
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import sys
from unittest.mock import patch

import brineglass_checks
import hemline_checks as library
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls
from waxmark_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH

BASELINE = suite.ARCHIVE / 'hemline/checks/regression.json'
WORLD = 'saffron-tideworks'
SCRIPTS = {
    'assets/worlds/saffron-tideworks/vane.js': '481e35be121ea03f149500fa469d9f0d4f259f5a559e91e2352fe58b39f6d038',
    'client.js': '4cc1cffa7ff12fafd49baf11c43ca96375707a5531794b98076e7160086c6893',
    'frontline-tour.js': '9f15932ade5e7e8576419e87bac417f04bf7a4a99fa2fb7e74f48df1fd8023e9',
    'yard.css': '53550e6ffdf3a10665533fde8da7e8e8f4dfe5f8ec93cebc6bc72062ffe0b07c',
}
PLATES = {
    'assets/sector-atlas/11-crew-now.webp': '97776d6d86b8d739f81145032a70d354a6a4eb1fe7fe4730d8baf3194c09d96e',
    'assets/sector-atlas/11-front-now.webp': '1cf81adfcf3f777c8d26feb26ba070537b6304a1deaf931abd84b889bd2715be',
}
GEOMETRY = brineglass_checks.GEOMETRY.replace('harbor', WORLD)
CAMERAS = """async world => {
  const {crewView,frontlineStops}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await (await fetch('/api/arena?world='+world)).json();
  await view.setArena(map);
  const clinic=crewView(world,view.scene);
  const south={...clinic,x:.15,yaw:0},north={...clinic,x:.15,z:-13.803,yaw:Math.PI};
  const poses={clinic,aid:frontlineStops(world,view.scene)[0],south,north,latch:clinic.alternate,southGap:south,northGap:north};
  const result={revision:map.mapRevision};
  for (const [id,pose] of Object.entries(poses)) {
    const {name,x,z,yaw}=pose;
    const start=id.endsWith('Gap')?{...(id==='northGap'?south:north),x:1.2}:pose;
    const walker=new SoloCamera(map,start);
    walker.setKey('KeyW',true);
    const ticks=id==='latch'?37:id==='aid'?25:17;
    for(let i=0;i<ticks;i++)walker.step(1/60);
    const distance=Math.hypot(walker.x-start.x,walker.z-start.z);
    if(Math.abs(distance-.1*ticks)>1e-6)throw Error('blocked '+name+' '+distance);
    result[id]={name,x,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
  }
  return result;
}"""
POSES = ('clinic', 'aid', 'south', 'north', 'latch', 'southGap', 'northGap')
MESH = GEOMETRY.split('    async function hash')[0] + """
    return {revision:arena.mapRevision, mesh:result.meshes.find(m=>m.id==='saffron-case'),
            instance:result.instances.find(v=>v.mesh==='saffron-case')};
}"""


def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            write(root / (tag + '-case.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in POSES:
                pose = scene[key]
                assert pose['name'] == {'latch': 'Open latch', 'aid': 'Aid station'}.get(key, 'Clinic case')
                camera = dict(id='observer', y=0, **fields(pose, 'x', 'z', 'yaw'))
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
            for key in ('aid','north','latch'):
                for zoom in (1, 2):
                    saved = json.loads((root / f'{tag}-{key}-{zoom}.json').read_bytes())
                    page.evaluate('z=>{view.exploreMagnified=z===2; view.depot.stillReady=false; '
                                  'view.depot.lastView=null;view.movement.reset()}', zoom)
                    masks = page.evaluate(ALPHA.replace('337.5,', f'{337.5*zoom},'), saved['config'])['samples']
                    coverage = b64decode(masks[0].pop('coverage'))
                    assert masks == saved['masks'] and sha256(coverage).hexdigest() == masks[0]['visibleHash']
                    (root / f'{tag}-{key}-{zoom}.alpha').write_bytes(coverage)


# Run the existing full-room damage runner with the focal seats and two brief Saffron openings in both directions.
SCENARIO = """
return ClinicRoomDamage.Write(args[0], args[1], args[2]) ? 0 : 1;

internal static class ClinicRoomDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Saffron = new(
        "saffron-tideworks", "mixedSaffron", 6,
        "Compare all 128 directed pairs with uniform rosters. For C7/A6, C5/A3 and C7/A3, " +
        "also test nine model combinations and an isolated pair in both directions.",
        (shooter, target) => (shooter, target) is ("c7","a3") or ("a3","c7")
            or ("c7","a6") or ("a6","c7") or ("c5","a3") or ("a3","c5"),
        IsolatePair: true);

    internal static bool Write(string oldPackage, string newPackage, string output) =>
        OccupiedOpeningDamage.Write(oldPackage, newPackage, output, typeof(ClinicRoomDamage), nameof(Capture), Saffron);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Saffron);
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
    project = directory / 'ClinicRoomDamage.csproj'
    project.write_text(template.replace('wheeltrack_checks.cs', '*.cs'), encoding='utf8')
    tools.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', directory / 'obj',
                 '-p:GameDir=' + str(folders[1]), '-o', directory / 'run', '-v:q')
    tools.invoke('dotnet', directory / 'run/BotNavigationChecks.dll', *folders, root / 'corners.json')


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
        tools.invoke('dotnet', bot, '--saffron-return', package, root / (tag + '-return.json'))
        tools.invoke('dotnet', bot, '--saffron-encounters', package, root / (tag + '-rooms.json'))
        if i:
            tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
            tools.invoke('dotnet', bot, '--saffron-room-damage', *folders, root / 'damage.json')

    with tools.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=2) as pool:
        rooms = pool.submit(encounters)
        arrivals = pool.submit(tools.invoke, sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py',
                               tag, package, root / 'arrivals', ('Hemline', 'Ripcord')[i], '--world', 'saffron')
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
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('11-'))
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
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'cinder-library' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'saffron-case' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(72, 288), (116, 464)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 44
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def case_report(read, revisions):
    a, b = (read(tag + '-case') for tag in BOTH)
    assert [a['revision'], b['revision']] == revisions
    assert a['instance'] == b['instance'] == dict(mesh='saffron-case', position=[0,0,-17],
        rotationY=0, scale=[3.5,1.65,1.4])

    def faces(mesh):
        return Counter((f['material'], tuple(tuple(mesh['vertices'][i]) for i in f['indices']))
                       for f in mesh['faces'])

    original, candidate = faces(a['mesh']), faces(b['mesh'])
    added = candidate - original
    assert not original - candidate and sum(added.values()) == 44
    gaps = [(.683,.695), (.799,.811)]
    sides = []
    for _, points in added.elements():
        heights = [p[1] for p in points]
        assert all(max(heights) <= y or min(heights) >= z for y, z in gaps)
        sides.append(1 if points[0][2] > 0 else -1)
    assert sides.count(1) == sides.count(-1) == 22
    return dict(placement=a['instance'], facesEach=22, gaps=gaps,
                retained=sum(original.values()), added=len(sides), changes=digest(sorted(added.elements())))


def readback(root, read, route, zoom, revisions):
    key = f'{route}-{zoom}'
    a, b = [read(f'{tag}-{key}') for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['zoom'] == b['zoom'] == zoom and a['config'] == b['config']
    assert a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = {'aid':25, 'latch':37}.get(route, 17)
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    visible = [m['visible'] for m in b['masks']]
    if route.endswith('Gap'):
        assert all(visible[:3]) and not any(visible[3:])
    else:
        assert all(visible)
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
        assert first and first == last and occupied <= empty and empty
        edge = occupied & first
        coverage = {}
        if mode == 'WebGL' and route in ('aid', 'north', 'latch'):
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
        elif mode == 'Canvas':
            assert all(any(i+p not in first for p in (-481,-480,-479,-1,1,479,480,481)) for i in edge)
        else:
            assert not edge
        if route.endswith('Gap'):
            assert empty == occupied and not edge
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last), paintPixels=len(empty),
                            occupiedChanges=len(occupied), occluded=len(empty - occupied), overlap=len(edge),
                            edgeAlpha=coverage, outside=len(occupied - empty), hashes=hashes)
    return result


def manual_cinder(read, recorded):
    samples = {}
    for pose in ('stamp','centre','step','passing','along'):
        for zoom in (1,2):
            a, b = (read(f'{tag}-{pose}-{zoom}') for tag in BOTH)
            key = pose + ('' if zoom == 1 else '2x')
            reference = recorded['stations'][key]
            assert a == b and a['config'] == reference['pose'] and digest(a['masks']) == reference['maskSha256']
            for mode, hashes in b['colour']['frames'].items():
                assert hashes == reference[mode]['hashes'][2:]
            samples[key] = digest(a)
    return dict(matched=len(samples), sha256=digest(samples))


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
    assert fields(extra['clinic']['pose']['camera'], 'x', 'z', 'yaw') == fields(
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
    assert len(a['views']) == 4 and all(len(t['views']) == 2 and len(t['sight']) == 22 for t in a['views'])
    assert len(a['doorReturns']) == 32 and len(a['contacts']) == 4 and len(a['protections']) == 2
    for t in a['doorReturns']:
        assert len(t['doors']) == 4 and len(t['shelterReturns']) == 3 and not t['replans']
    error = max(v['returnError'] for t in a['doorReturns'] for v in t['doors'] + t['shelterReturns'])
    assert error <= .002
    for stance in a['protections']:
        assert len(stance['matrices']) == 2
        for m in stance['matrices']:
            assert m['opposingSeatsPerStart'] == 8 and m['lines'] == m['pulses'] == [0] * 8
    assert all(r['firstSight'] == r['cyanHit'] == r['amberHit'] for r in a['contacts'])
    trips = a['trips']
    assert all(len(t['routes']) == 22 and len(t['crossings']) == 8 and len(t['sight']) == 50
               and not t['replans'] and len(t['rooms']) == 4 for t in trips)
    return dict(sha256=digest(a), crossings=32, routes=88, rooms=16, sight=200, botLegs=82,
                maxSpawnErrorM=max(t['spawnError'] for t in trips), doorReturns=128, viewReturns=8,
                shelterReturns=96, panelSight=88, maxDoorErrorM=error,
                openingContacts=a['contacts'], protectedStarts=256)


def shots_report(read, revisions, hashes):
    data = read('corners')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    rows = [data[tag] for tag in BOTH]
    assert [r.pop('mapRevision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    shots, candidate = rows
    assert shots == candidate and shots['acceptedShots'] == 137776
    fixtures = {f['fixture']: fields(f, 'acceptedShots', 'damagingShots', 'intendedHits', 'interveningHits',
                                    'byShooterAndVictim') for f in shots['fixtures']}
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedSaffron', 'isolatedPair'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage']) == 2504
    data = read('damage')
    assert data['comparison']['passed'] and data['world'] == WORLD
    rows = [data[tag] for tag in BOTH]
    assert [r.pop('revision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    pair, target = rows
    assert pair == target and pair['acceptedShots'] == 26184 and pair['damagingShots'] == 336
    assert not any(pair['centreHitsByDirection'].values()) and not pair['interceptions']
    return dict(acceptedShots=shots['acceptedShots']+pair['acceptedShots'], damagingShots=hits+pair['damagingShots'],
                fixtures=fixtures, sha256=digest(shots), pairSha256=digest(pair),
                pair=fields(pair,'focalShots','sweepShots','acceptedShots','damagingShots','uniformSweep'))


def arrivals(read, revisions, hashes):
    data = read('arrivals/sealed/comparison')
    assert [r['mapRevision'] for r in data['publications']] == revisions
    assert [r['serverSha256'] for r in data['publications']] == hashes
    assert data['samples'] == 30438 and data['paths'] == 32 and data['tickRate'] == 60
    assert data['arrivalFirsts']['races'] == data['beforeEntry'] == 128
    assert data['patrolLegs'] == {'cyan': 41, 'amber': 41}
    return fields(data, 'samples', 'paths', 'tickRate', 'arrivalFirsts', 'fingerprints',
                  'splitWindows', 'oneTickOpenings', 'oneTickWindows', 'beforeEntry', 'patrolLegs')


def panels(read, revisions):
    out = {}
    for stop in ('open-latch', 'missing-vane'):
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
            assert steps['stops'] == ['Pan bridge', 'Grading screens', 'Salt trays', 'Tide gauge']
            steps = fields(steps, 'input', 'stops', 'finishClue')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 96 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    traces = circuits(read, revisions, hashes)
    shots = shots_report(read, revisions, hashes)
    traces.update(shots=shots['acceptedShots'], damagingShots=shots['damagingShots'])
    return dict(circuits=traces, shots=shots, cover=routes, controls=controls, encounters=live,
                arrivals=arrivals(read, revisions, hashes),
                panels=panels(read, revisions), case=case_report(read, revisions), movingSight=views,
                visits=tools.summarise(fixed), pursuits=tools.pursuit(moving),
                openings=prior['races']['Saffron Tideworks'])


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
                  assemblies=dict(zip(BOTH, hashes)), saffron=local_report(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['saffron']['circuits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
