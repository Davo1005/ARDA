"""Paired Quillmark regression across 24 worlds with Coalclay van and firing probes."""
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import math
import sys
from unittest.mock import patch

import bowline_checks as base
import reedwax_checks as clay
from bowline_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls

BASELINE = suite.ARCHIVE / 'bowline/checks/regression.json'
WORLD = 'gyumri'
GEOMETRY = base.brineglass_checks.GEOMETRY.replace('harbor', WORLD)
MESH = base.MESH.replace('cape-town', WORLD)
CAMERAS = base.CAMERAS.split('  const crew=')[0].replace('Spindle Quay', 'Coalclay') + """
  const crew=crewView(world,view.scene), yard=crew.alternate;
  const reverse={name:'Reverse approach',x:-19.83,z:-21.64,yaw:-Math.PI/2};
  const positions={crew,reverse,yard};
  for(const [name,x,z] of [['west',-25.05,-20.65],['east',-18.90,-20.95],
                 ['return',-19.925,-24.75],['gate',-24.58,-24.25]]){
    positions[name]={name,x,z,yaw:Math.atan2(-22-x,-21.509-z)};
  }
  const result={revision:map.mapRevision};
  for(const [key,pose] of Object.entries(positions)){
    const {name,x,z,yaw}=pose;
    const walker=new SoloCamera(map,pose);
    walker.setKey('KeyW',true);
    const ticks=['reverse','yard'].includes(key)?10:17;
    for(let i=0;i<ticks;i++)walker.step(1/60);
    const distance=Math.hypot(walker.x-x,walker.z-z);
    if(Math.abs(distance-.1*ticks)>1e-6)throw Error('blocked '+name+' '+distance);
    for(const p of [pose,walker]){
      const clearance=Math.min(map.halfSize-Math.abs(p.x),map.halfSize-Math.abs(p.z),
        ...map.blocks.map(b=>Math.hypot(Math.max(0,Math.abs(p.x-b.x)-b.w/2),Math.max(0,Math.abs(p.z-b.z)-b.d/2))));
      if(clearance<=.45)throw Error('obstructed approach '+key+' '+clearance);
    }
    const shot={name,x,y:new SoloCamera(map,pose).y,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
    result[key]=result['low'+key[0].toUpperCase()+key.slice(1)]=shot;
  }
  return result;
}"""
ANGLES = ('crew','reverse','yard','west','east','return','gate')
POSES = ANGLES + tuple('low' + key.capitalize() for key in ANGLES)
RECHECK = ('crew','lowCrew','reverse','lowReverse','yard','lowWest')


def explore(root, package, i):
    with patch.multiple(base, WORLD=WORLD, CAMERAS=CAMERAS, MESH=MESH, POSES=POSES):
        actor_capture(root, package, i, POSES)
        base.alpha(root, package, i)
        for repeat in ('rep1', 'rep2'):
            directory = root / repeat
            directory.mkdir(exist_ok=True)
            actor_capture(directory, package, i, RECHECK)


def actor_capture(root, package, i, poses=POSES):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            write(root / (tag + '-sacks.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in poses:
                pose = scene[key]
                if key in ('crew','reverse','yard'):
                    assert pose['name'] == {'crew':'Mended jar','reverse':'Reverse approach','yard':'Drying yard'}[key]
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


def shots(root, package, tag):
    # Keep the scenario identical to the occupied Spindle Quay fixture, switching the arena.
    dest = root / (tag + '-shots-bin')
    fixture = root / (tag + '-shots-fixture')
    fixture.mkdir(exist_ok=True)
    source = (tools.QA / 'starboard_checks.cs').read_text(encoding='utf8')
    assert source.count('"cape-town"') == 1
    (fixture / 'opening.cs').write_text(source.replace('"cape-town"', '"gyumri"').replace(
        'mixedQuay', 'mixedCoalclay'), encoding='utf8')
    project = (tools.QA / 'starboard_checks.csproj').read_text(encoding='utf8')
    project = project.replace('starboard_checks.cs"', 'opening.cs"').replace(
        'Include="BotNavigationChecks/', 'Include="$(QaRoot)/BotNavigationChecks/')
    path = fixture / 'opening.csproj'
    path.write_text(project,encoding='utf8')
    tools.invoke('dotnet', 'build', path, '-c', 'Release', '--artifacts-path', str(dest) + '-obj',
                 '-p:GameDir=' + str(package), '-p:QaRoot=' + str(tools.QA), '-o', dest, '-v:q')
    tools.invoke('dotnet', dest / 'BotNavigationChecks.dll', package, root / (tag + '-shots.json'))


def local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / (tag + '-coalclay'))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        tools.invoke('dotnet', bot, '--coalclay-turn', package, out + '-turn.json')
        tools.invoke('dotnet', bot, '--coalclay-encounters', package, out + '-rooms.json')
        if i:
            tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with tools.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=3) as pool:
        rooms = pool.submit(encounters)
        deck = pool.submit(tools.invoke, sys.executable, '-B', tools.QA / 'CoalclayArrivals/run.py',
                           tag, package, root / 'arrivals', ('Bowline', 'Quillmark')[i])
        damage = pool.submit(shots, root, package, tag)
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        for task in rooms, deck, damage:
            task.result()
    if i:
        room_clocks(root, folders)


SCRIPTS = {
    'assets/worlds/gyumri/rekindle.js':'7a02c9a15cd7b2ae2f07d9dd541d87dafd15a02fb33ee77bb055ae741d1de15a',
    'yard.css':'bf8c29281fe1724687046a6c1052769606d4ec29a1d98a87c1794c27ab78cc11',
}
PLATES = {
    'assets/sector-atlas/15-crew-now.webp':'3d0a3370acab72cb2607021bb3bf3dbf99f4c85f5b8cb6b413f4f4c95be7b425',
    'assets/sector-atlas/15-front-now.webp':'164c86029f52e68639e78c35a6bdc4dc0d006ce6ecb5af613f5b6af22d145ec3',
}


def client(folders, urls, recorded, prior, revisions):
    # Hold the labels and camera metadata constant across both publications.
    for name in ('frontline-tour.js', 'client.js'):
        assert len({(p / 'wwwroot' / name).read_bytes() for p in folders}) == 1
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(list(PLATES) + [k + ext for k in SCRIPTS for ext in ('', '.br', '.gz')])
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('15-'))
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
    return dict(preview=recertify(folders[1]), files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'cape-town' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(1232, 3098)] * 2
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] == a['faces']
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def stamps(read, revisions):
    rows = [read(tag + '-sacks') for tag in BOTH]
    assert [r['revision'] for r in rows] == revisions
    placement = dict(mesh='frontline-salvage', position=[-22, 0, -23], rotationY=math.pi/2,
                     scale=[3.5, 1.65, 1.2])
    assert all(row['instance'] == placement for row in rows)
    a, b = [row['mesh'] for row in rows]
    assert a['faces'] == b['faces'] and len(a['faces']) == 1232
    pairs = list(zip(a['vertices'], b['vertices'], strict=True))
    assert len(pairs) == 3098
    moved = {i for i,(u,v) in enumerate(pairs) if u != v}
    faces = [i for i,q in enumerate(a['faces']) if moved.intersection(q['indices'])]
    assert faces == list(range(418,448)) and len(moved) == 164
    for side, group in [(-1, faces[:15]), (1, faces[15:])]:
        materials = Counter(a['faces'][k]['material'] for k in group)
        assert materials == dict(rkPatina=6,rkFeather=4,rkNick=3,rkEye=1,rkCut=1)
        for k in group:
            for index in a['faces'][k]['indices']:
                (x,y,z), (u,v,w) = pairs[index]
                assert index in moved and .451 < side*z < .453 and z == w
                assert abs(u - (-.426 + (x+.269)*.104/.163)) < 1e-12
                assert abs(v - (.356 + (y-.411)*.16/.235)) < 1e-12
    return dict(placement=placement, moved=len(faces), retained=len(a['faces']) - len(faces),
                verticesMoved=len(moved), sameDepth=True, sameMaterials=True, perSide=materials,
                stampSha256=digest([pairs[i] for i in sorted(moved)]))


def readback(root, read, route, zoom, revisions):
    key = f'{route}-{zoom}'
    a, b = [read(f'{tag}-{key}') for tag in BOTH]
    if route in RECHECK:
        for tag, sample in zip(BOTH, (a, b), strict=True):
            name = tag + '-' + key
            assert sample == read('rep1/' + name) == read('rep2/' + name)
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['zoom'] == b['zoom'] == zoom and a['config'] == b['config']
    assert a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 10 if route.lower().endswith(('yard','reverse')) else 17
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    visible = [m['visible'] for m in b['masks']]
    assert all(visible) and a['config']['camera']['crouching'] == route.startswith('low')
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), visible=visible, ticks=ticks,
                  metres=a['distance'], zoom=zoom, repeats=2 if route in RECHECK else 0)
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first and first == last
        painted = not (route.lower().endswith('yard') or (route == 'reverse' and zoom == 2))
        assert bool(empty) == painted
        outside = occupied - empty
        edge = occupied & first
        coverage, exceptions = {}, []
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
                            edgeAlpha=coverage, outside=len(outside), edgeSamples=exceptions, hashes=hashes)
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
    assert [c['pose'] for c in changed] == [WORLD + '/crew/0', WORLD + '/crew/1']
    extra = {route + ('' if zoom == 1 else '2x'): readback(root, read, route, zoom, revisions[WORLD])
             for route in POSES for zoom in (1, 2)}
    assert fields(extra['crew']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(preview=preview_frames(root), actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, repeat=repeat,
                **extra)


def opening_shots(read, revisions, hashes):
    samples = 128 * 4 * 109
    counts = dict(uniformWayfinder=samples, uniformFitter=samples, mixedCoalclay=samples * 9, isolatedPair=samples)
    a, b = [read(tag + '-shots') for tag in BOTH]
    assert [r['ServerSha256'] for r in (a, b)] == hashes
    assert [r['MapRevision'] for r in (a, b)] == revisions
    assert a['Shots'] == b['Shots'] == counts and a['Hits'] == b['Hits'] == []
    return dict(directions=128, stances=4, aimSamples=109, byFixture=counts,
                acceptedShots=sum(counts.values()), damagingShots=len(a['Hits']),
                limits='Stationary starts at sampled angles. Bystanders stand at their original seats.')


def local_report(read, revisions, hashes, prior, folders):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-coalclay-rooms')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] == 3 and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-coalclay-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromFirstStop',
                                          'restoredLegacyYerevanCheckpoint', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Carriage arch', 'Potter’s wheel', 'Apricot courtyard']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('cold-kilns', 'drying-yard'):
            rows = read(tag + '-coalclay-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn'] and r['muted']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            key = 'deck' if stop == 'cold-kilns' else 'viewpoint'
            stable = [fields(r, 'width', 'touch', key, 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 80 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, controls=controls, encounters=live, stamp=stamps(read,revisions),
                clocks=clock_report(read, folders, hashes, revisions),
                arrivals=clay.arrivals(read, revisions, hashes), movingSight=views,
                shots=opening_shots(read, revisions, hashes), visits=tools.summarise(fixed),
                pursuits=tools.pursuit(moving), openings=prior['races']['Coalclay'])


def browser(root, folders, i):
    with patch.object(base, 'BASELINE', BASELINE):
        base.browser(root, folders, i)


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('thread-sign.js','rekindle.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','rekindle.js')
                                                .replace('coil-qa','coalclay-qa'))]:
        directory = root / 'clock' / mode
        directory.mkdir(parents=True,exist_ok=True)
        source = directory / 'rooms.cs'
        source.write_text(native, encoding='utf8', newline='\n')
        intervals = directory / 'steps.json'
        intervals.write_text(json.dumps([[35],[40],[45],[50],[55],[37,38],gun.STEPS[-3],gun.STEPS[-1]]),
                             encoding='utf8')
        def replay(label):
            binary = gun.build(directory / label, publications[label], [source])
            for web, package in publications.items():
                out = directory / (label + '-' + web + '.json')
                tools.invoke('dotnet',binary,package,intervals,out)
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(replay,labels))


def clock_report(read, folders, hashes, revisions):
    result = {}
    for mode in ('gun-game','classic'):
        prefix = 'clock/' + mode + '/'
        steps = read(prefix+'steps')
        assert len(steps) == 8
        runs = []
        for i, tag in enumerate(BOTH):
            for j, web in enumerate(BOTH):
                row = read(prefix + tag + '-' + web)
                assert row.pop('server') == hashes[i] and row.pop('mapRevision') == revisions[j]
                assert row.pop('sign') == sha256((folders[j] / 'wwwroot' /
                    'assets/worlds/gyumri/rekindle.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


def recertify(final):
    """Compare the final package with the first preview when available."""
    pilot = final.parent / 'quillmark-live'
    if not pilot.is_dir() or pilot == final:
        return None

    def package(folder):
        return {p.relative_to(folder).as_posix(): sha256(p.read_bytes()).hexdigest()
                for p in sorted(folder.rglob('*')) if p.is_file()}

    a, b = package(pilot), package(final)
    assert a.keys() == b.keys()
    delta = {path:[before, b[path]] for path,before in a.items() if b[path] != before}
    assert set(delta) == {'PrismYard.Server.staticwebassets.endpoints.json', 'wwwroot/yard.css',
                          'wwwroot/yard.css.gz', 'wwwroot/yard.css.br'}
    return dict(files=len(a), before=digest(a), after=digest(b), delta=delta)


def preview_frames(root):
    """Check optional replays of the first Quillmark browser capture."""
    previous = root / 'preview'
    if not previous.is_dir():
        return None
    frames = [f'after-{pose}-{zoom}{ext}' for pose in POSES for zoom in (1,2) for ext in ('.json','.alpha')]
    repeats = [f'{rep}/after-{pose}-{zoom}.json' for rep in ('rep1','rep2') for pose in RECHECK for zoom in (1,2)]
    shared = ['after-geometry.json','after-sacks.json','after-views.json','static.json','lighting.json']
    for name in frames + repeats + shared:
        assert (root / name).read_bytes() == (previous / name).read_bytes(), name
    # Preserve the first readback if this build needed a fresh capture.
    transient = None
    path = root / 'test-return'
    low = 'after-lowReturn-2.json'
    if (path / low).exists():
        initial, final = (json.loads((d / low).read_bytes()) for d in (path, root))
        assert dict(initial, colour=None) == dict(final, colour=None)
        for version in ('current','preview'):
            for i in ('1','2'):
                assert (path / version / i / low).read_bytes() == (root / low).read_bytes()
        transient = dict(pose='lowReturn', zoom=2, first=initial['colour']['frames'],
                         matched=final['colour']['frames'], freshRepeatsPerBuild=2)
    return dict(firstReadback=transient, manualFrames=len(frames)//2, coverage=len(frames)//2,
                repeats=len(repeats), checkedFiles=len(frames+repeats+shared))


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
                  assemblies=dict(zip(BOTH, hashes)), coalclay=local_report(read, revisions[WORLD], hashes, prior, folders),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['coalclay']['visits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
