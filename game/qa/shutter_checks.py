"""Compare Plimsoll and Shutter across all sectors, with Kestrel controls."""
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

from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls
from waxmark_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH

BASELINE = suite.ARCHIVE / 'plimsoll/checks/regression.json'
WORLD = 'kestrel-cableway'
SCRIPTS = {
    'assets/worlds/kestrel-cableway/lantern.js': 'ea579da31e79abafef19a67f767199420eb3236c3db0a12a9b573eda1d91a4e1',
    'frontline-tour.js': '5f4bbceaceb4e515d524f49894c6aefa7bcc26268ebacc9bb58ad1bfd80f467a',
    'assets/sector-atlas/views.js': 'da726e373dd9df158f8e6f0f8bab71768d81f87838520748d58e31fdf94ad863',
    'yard.css': 'e39592c57737e6e5da32c214a929ecfbb6fb4e5275dc0ce2c8fcfd4b1b45f3df',
}
PLATES = {
    'assets/sector-atlas/13-front-now.webp': 'c29333591c2a3391a49bc0a48122d9a1679f3ac27e71245f1f5c941913405daa',
    'assets/sector-atlas/13-crew-now.webp': 'f8761b136fb2c8c8d55e3d60fea51562f203985e132e8db188be09be2adc75dc',
}
GEOMETRY = brineglass_checks.GEOMETRY.replace('harbor', WORLD)
CAMERAS = """async world => {
  const {crewView,frontlineStops,machineLog}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await (await fetch('/api/arena?world='+world)).json();
  await view.setArena(map);
  const gondola=crewView(world,view.scene),radio=frontlineStops(world,view.scene)[0];
  const front={...gondola,x:-10.1,z:-16.4,yaw:Math.PI/2};
  const rear={...gondola,x:-3.9,z:-16.4,yaw:-Math.PI/2};
  const carrier={name:'Carrier window',x:28.1,z:12.6,yaw:0};
  const window={...carrier,z:14.2,yaw:-Math.PI/2};
  const centreFront={...front,z:-16.18},centreRear={...rear,z:-16.18};
  const poses={centreFront,centreRear,lowCentreFront:centreFront,lowCentreRear:centreRear,flash:machineLog(world,view.scene).alternate,
               gondola,radio,front,rear,lowFront:front,lowRear:rear,lowRadio:radio,lowGondola:gondola,
               carrier,window,watch:gondola.alternate};
  const result={revision:map.mapRevision};
  for(const [id,pose] of Object.entries(poses)){
    const {name,x,z,yaw}=pose;
    const start=id==='window'?{x:24,z:14.2,yaw:Math.PI/2}:pose;
    const walker=new SoloCamera(map,start);
    walker.setKey('KeyW',true);
    const ticks=id==='window'?12:id==='carrier'?16:id==='watch'?20:17;
    for(let i=0;i<ticks;i++)walker.step(1/60);
    const distance=Math.hypot(walker.x-start.x,walker.z-start.z);
    if(Math.abs(distance-.1*ticks)>1e-6)throw Error('blocked '+name+' '+distance);
    result[id]={name,x,y:new SoloCamera(map,pose).y,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
  }
  return result;
}"""
POSES = ('centreFront','centreRear','lowCentreFront','lowCentreRear','flash',
         'gondola','radio','front','rear','lowFront','lowRear','lowRadio','lowGondola','carrier','window','watch')
RECHECK = ('lowGondola','watch','carrier','window','gondola','flash','centreFront','radio')
MESH = GEOMETRY.split('    async function hash')[0] + """
    return {revision:arena.mapRevision, mesh:result.meshes.find(m=>m.id==='frontline-salvage'),
            instance:result.instances.find(v=>v.mesh==='frontline-salvage')};
}"""


def actor_capture(root, package, i, poses=POSES):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            write(root / (tag + '-radio.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in poses:
                pose = scene[key]
                assert pose['name'] == {'radio':'Field radio', 'lowRadio':'Field radio', 'watch':'Rescue watch',
                                         'flash':'Return flash','carrier':'Carrier window', 'window':'Carrier window'}.get(key,'Rescue gondola')
                camera = dict(id='observer', y=pose['y'], crouching=key.startswith('low'), **fields(pose, 'x', 'z', 'yaw'))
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


# Repeat the Kestrel opening with different models and with each focal pair alone.
SCENARIO = """
return RadioDamage.Write(args[0],args[1],args[2]) ? 0 : 1;

internal static class RadioDamage
{
    private static readonly OccupiedOpeningDamage.Scenario Kestrel = new(
        "kestrel-cableway", "mixedKestrel", 18,
        "All 128 directed pairs in uniform rooms, C7/A6 and C1 or C2 versus A1,A3,A5,A7 in both directions.",
        (shooter, target) => (shooter[0] == 'c' ? (shooter,target) : (target,shooter))
            is ("c7","a6") or ("c1" or "c2","a1" or "a3" or "a5" or "a7"),
        IsolatePair: true);

    internal static bool Write(string oldPackage, string newPackage, string output) =>
        OccupiedOpeningDamage.Write(oldPackage, newPackage, output, typeof(RadioDamage), nameof(Capture), Kestrel);

    private static string Capture(string publication) => OccupiedOpeningDamage.Capture(publication, Kestrel);
}
"""


def damage(root, folders):
    with patch.object(previous, 'SCENARIO', SCENARIO):
        previous.damage(root, folders)


def explore(root, package, i):
    actor_capture(root, package, i)
    alpha(root, package, i)
    for repeat in ('rep1', 'rep2'):
        directory = root / repeat
        directory.mkdir(exist_ok=True)
        actor_capture(directory, package, i, RECHECK)


def local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        tools.invoke('dotnet', bot, '--kestrel-return', package, root / (tag + '-return.json'))
        tools.invoke('dotnet', bot, '--kestrel-encounters', package, root / (tag + '-rooms.json'))
        if i:
            tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
            tools.invoke('dotnet', bot, '--kestrel-room-damage', *folders, root / 'damage.json')

    with tools.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=2) as pool:
        rooms = pool.submit(encounters)
        arrivals = pool.submit(tools.invoke, sys.executable, '-B', tools.QA / 'KestrelArrivals/run.py',
                               tag, package, root / 'arrivals', ('Plimsoll', 'Shutter')[i])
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
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('13-'))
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
                story=story(folders), layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'cloudbell-conservatory' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(612, 1368), (684, 1670)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 72
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def radio_report(read, revisions):
    a, b = (read(tag + '-radio') for tag in BOTH)
    assert [a['revision'], b['revision']] == revisions
    assert a['instance'] == b['instance'] == dict(mesh='frontline-salvage', position=[-7,0,-17],
        rotationY=1.5707963267948966, scale=[3.25,1.45,1.15])

    def faces(mesh):
        return Counter((f['material'], tuple(tuple(mesh['vertices'][i]) for i in f['indices']))
                       for f in mesh['faces'])

    original, candidate = faces(a['mesh']), faces(b['mesh'])
    added = candidate - original
    assert not original - candidate and sum(added.values()) == 72
    sides = {-1: Counter(), 1: Counter()}
    for material, points in added.elements():
        xs, ys, ds = zip(*[(round(3.25*x,6), round(1.45*y,6), round(1.15*d,6)) for x,y,d in points])
        assert min(ds) == max(ds) and .491 <= abs(ds[0]) <= .501
        assert min(xs) >= -1.0648 and max(xs) <= -.5752 and min(ys) >= .919 and max(ys) <= 1.261
        side = 1 if ds[0] > 0 else -1
        area = sum(r[0]*q[1]-r[1]*q[0] for r,q in zip(points,points[1:]+points[:1]))
        assert area * side > 0
        # Compare the same pattern as seen from the two opposing walkways.
        face = tuple(sorted((round(-side*(x+.82),6), y, abs(ds[0])) for x,y in zip(xs,ys)))
        sides[side][(material,face)] += 1
    assert sides[-1] == sides[1]
    return dict(placement=a['instance'], retained=sum(original.values()), added=sum(added.values()),
                facesEach=36, centreZ=-16.18, outward=72, changes=digest(sorted(added.elements())))


def readback(root, read, route, zoom, revisions):
    key = f'{route}-{zoom}'
    a, b = [read(f'{tag}-{key}') for tag in BOTH]
    initial = {}
    if route in RECHECK:
        for tag, sample in zip(BOTH, (a, b), strict=True):
            name = tag + '-' + key
            stable = read('rep1/' + name)
            assert stable == read('rep2/' + name)
            assert dict(sample, colour=None) == dict(stable, colour=None)
            if sample != stable:
                assert route in ('lowGondola','watch','carrier','window')
                initial[tag] = sample['colour']['frames']
                sample['colour'] = stable['colour']
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['zoom'] == b['zoom'] == zoom and a['config'] == b['config']
    assert a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = {'window':12, 'carrier':16, 'watch':20}.get(route, 17)
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    visible = [m['visible'] for m in b['masks']]
    assert all(visible) and a['config']['camera']['crouching'] == route.startswith('low')
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), visible=visible, ticks=ticks,
                  metres=a['distance'], zoom=zoom, initial=initial, repeats=2 if route in RECHECK else 0)
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first and first == last
        if route in ('window','carrier','watch','flash'):
            assert not empty and not occupied
        outside = occupied - empty
        edge = occupied & first
        coverage = {}
        if mode == 'WebGL':
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
            assert not outside
        else:
            assert not outside
            assert all(any(i+p not in first for p in (-481,-480,-479,-1,1,479,480,481)) for i in edge)
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last), paintPixels=len(empty),
                            occupiedChanges=len(occupied), occluded=len(empty - occupied), overlap=len(edge),
                            edgeAlpha=coverage, outside=len(outside), hashes=hashes)
    return result


def stations(root, read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    repeat = {}
    if digest(before) != recorded['stations']['afterSha256']:
        # Keep initial colour hashes. Require two fresh captures to match the predecessor.
        confirmed = read('before-repeat-views')
        assert confirmed == read('before-repeat2-views')
        def only_colour(rows):
            return {**rows, 'harbor':{k:(dict(v,hashes=None) if k in ('crew','cover','machine') else v)
                                      for k,v in rows['harbor'].items()}}
        assert only_colour(before) == only_colour(confirmed)
        repeat = dict(initial=digest(before), matched=digest(confirmed),
                      initialBreakwater={k:before['harbor'][k]['hashes'] for k in ('crew','cover','machine')})
        before = confirmed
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
    assert [c['pose'] for c in changed] == [WORLD + '/crew/0']
    extra = {route + ('' if zoom == 1 else '2x'): readback(root, read, route, zoom, revisions[WORLD])
             for route in POSES for zoom in (1, 2)}
    assert fields(extra['gondola']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, repeat=repeat,
                **extra)


def circuits(read, revisions, hashes):
    rows = [read(tag + '-return') for tag in BOTH]
    assert rows == [read('arrivals/sealed/' + tag + '-kestrel-returns') for tag in BOTH]
    assert [r.pop('revision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    a, b = rows
    assert a == b and a['world'] == WORLD and a['tickRate'] == 60
    assert len(a['trips']) == 4 and len(a['bots']) == 2 and all(len(t['turns']) == 25 for t in a['bots'])
    assert len(a['doorReturns']) == 32 and len(a['protections']) == 2
    for t in a['doorReturns']:
        assert len(t['doors']) == 6 and not t['replans']
    error = max(v['returnError'] for t in a['doorReturns'] for v in t['doors'])
    assert error <= .002
    for stance in a['protections']:
        assert len(stance['matrices']) == 2
        for m in stance['matrices']:
            assert m['opposingSeatsPerStart'] == 8 and m['lines'] == m['pulses'] == [0] * 8
    trips = a['trips']
    assert all(len(t['routes']) == 32 and len(t['crossings']) == 8 and len(t['sight']) == 10
               and len(t['views']) == 5 and len(t['horizon']) == 5 and len(t['visits']) == 5
               and not t['replans'] and len(t['rooms']) == 3 for t in trips)
    return dict(sha256=digest(a), crossings=32, routes=128, rooms=12, sight=40, botLegs=50,
                maxSpawnErrorM=max(t['spawnError'] for t in trips), doorReturns=192, viewReturns=20,
                horizonChecks=20, visits=20, maxDoorErrorM=error,
                protectedStarts=256)


def shots_report(read, revisions, hashes):
    data = read('corners')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    rows = [data[tag] for tag in BOTH]
    assert [r.pop('mapRevision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    shots, candidate = rows
    assert shots == candidate and shots['acceptedShots'] == 190096
    fixtures = {f['fixture']: fields(f, 'acceptedShots', 'damagingShots', 'intendedHits', 'interveningHits',
                                    'byShooterAndVictim') for f in shots['fixtures']}
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedKestrel', 'isolatedPair'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage'])
    assert hits == 2016
    for key, fixture in fixtures.items():
        scale = 9 if key == 'mixedKestrel' else 1
        assert fixture['byShooterAndVictim'] == {'a6>c7':120*scale, 'c7>a6':48*scale}
    data = read('damage')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    rows = [data[tag] for tag in BOTH]
    assert [r.pop('mapRevision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    room, other = rows
    assert room == other and room['acceptedShots'] == 55808 and room['damagingShots'] == 168
    assert room['byShooterAndVictim'] == fixtures['uniformFitter']['byShooterAndVictim']
    assert not room['interveningHits'] and not room['originalLeadDamage']
    return dict(acceptedShots=shots['acceptedShots'] + room['acceptedShots'],
                damagingShots=hits + room['damagingShots'], fixtures=fixtures, sha256=digest(shots),
                control=fields(room,'acceptedShots','damagingShots','byShooterAndVictim','originalLeadShots',
                               'originalLeadDamage','legacyAllSeats'), controlSha256=digest(room))


def arrivals(read, revisions, hashes):
    data = read('arrivals/sealed/comparison')
    assert [r['mapRevision'] for r in data['publications']] == revisions
    assert [r['serverSha256'] for r in data['publications']] == hashes
    assert data['samples'] == 18472 and data['routeCount'] == 32
    exposure = data['exposure']
    assert data['arrivalFirsts']['races'] == exposure['withContact'] == 128
    assert data['patrolLegs'] == {'cyan': 25, 'amber': 25}
    focus = [fields(t, 'cyanMark', 'amberMark', 'first', 'cyanToAmber', 'amberToCyan',
                    'cyanMovesAloneThrough60', 'amberMovesAloneThrough60') for t in exposure['cyan7Amber6']]
    assert len(focus) == 2 and all(t['first'] == 7 and t['cyanToAmber'] == t['amberToCyan'] for t in focus)
    return dict(**fields(data, 'samples', 'routeCount', 'arrivalFirsts', 'equalities', 'patrolLegs'),
                exposure=fields(exposure, 'trials', 'withContact', 'medianFirstTick', 'reciprocalWindowCounts'),
                focus=focus, nativeWinners=data['split']['winnersByControl']['native'])


def panels(read, revisions):
    out = {}
    for stop in ('rescue-watch', 'return-flash'):
        groups = [read(tag + '-panels/' + stop) for tag in BOTH]
        settled, frames = [], {}
        for tag, revision, rows in zip(BOTH, revisions, groups, strict=True):
            assert [r['width'] for r in rows] == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == revision and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit']
                       and not r['pageErrors'] for r in rows)
            role = 'Crew' if stop == 'rescue-watch' else 'Machine'
            for row in rows:
                origin = row['restoredMagnified' + role]
                step = row['restoredMoved' + role]
                assert origin['zoom'] and origin['crouch'] and not step['zoom'] and not step['crouch']
                assert (step['x'], step['z']) != (origin['x'], origin['z'])
            settled.append([fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard',
                                   'restoredMagnified' + role) for r in rows])
            images = rows[0]['phoneFrames']
            assert [r['zoom'] for r in images] == [1, 2]
            assert images[0]['size'] == images[1]['size'] and images[0]['size'][0] == 288
            frames[tag] = images[0]['size']
        assert settled[0] == settled[1]
        out[stop] = dict(controls=settled[0], phonePixels=frames)
    return out


def browser(root, folders, i):
    view.browser(root, folders, i)
    if not i:
        initial = json.loads((root / 'before-views.json').read_bytes())
        if digest(initial) != json.loads(BASELINE.read_bytes())['stations']['afterSha256']:
            with tools.serve(folders[i], root, 7296) as url:
                for name in ('before-repeat','before-repeat2'):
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
    const story=world==="kestrel-cableway"?mod.fieldStory(world,crew,cover,machine):null;
    rows[world]={crew,machine,cover,story};
  }
}
process.stdout.write(JSON.stringify(Object.values(output)));
"""


def story(folders):
    rows = json.loads(subprocess.check_output(['node','--input-type=module','-e',TOUR,*folders]))
    assert len(rows[0]) == len(rows[1]) == 24
    a, b = (m[WORLD] for m in rows)
    before, after = (q['crew'].pop('arrivalClue') for q in (a,b))
    assert rows[0] == rows[1] and before != after and len(b['story']['views']) == 29
    wording = []
    for pub, clue in zip(folders, (before, after), strict=True):
        text = clue.split(' · ',1)[1]
        assert text in (pub / 'wwwroot/assets/sector-atlas/views.js').read_text(encoding='utf8')
        wording.append(text)
    return dict(matched=24, views=len(b['story']['views']), shared=digest(rows[0]), clue=wording)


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
            assert steps['stops'] == ['Carrier window', 'Dispatch doorway', 'Valley station model']
            assert [point[1] for point in steps['feet']] == [.24, 0, 0]
            assert steps['scenicDetours'] and steps['scenicDetours'][0]['turnedOnReturn']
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
                panels=panels(read, revisions), radio=radio_report(read, revisions), movingSight=views,
                visits=tools.summarise(fixed), pursuits=tools.pursuit(moving),
                openings=prior['races']['Kestrel Cableway'])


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
                  assemblies=dict(zip(BOTH, hashes)), kestrel=local_report(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['kestrel']['circuits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
