"""Paired Giltbarb regression across 24 worlds with Dyer’s Cut jar and firing probes."""
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import math
import sys
from unittest.mock import patch

import bowline_checks as base
from bowline_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls

BASELINE = suite.ARCHIVE / 'slingpost/checks/regression.json'
WORLD = 'marrakesh'
GEOMETRY = base.brineglass_checks.GEOMETRY.replace('harbor', WORLD)
MESH = base.MESH.replace('cape-town', WORLD).replace('frontline-salvage','frontline-screen-0')
CAMERAS = base.CAMERAS.split('  // The panorama')[0] + """
  const {coverView,machineLog,fieldStory}=await import('/frontline-tour.js');
  const crew=crewView(world,view.scene),cloth=coverView(world,view.scene),machine=machineLog(world,view.scene);
  const original=fieldStory(world,crew,cloth,machine).views.find(v=>v.name==='Jar carving');
  const positions={crew,cloth,jars:crew.alternate,carving:original,die:{name:'Machine copy',x:1,z:18.6,yaw:Math.PI}};
  for(const [name,x,z] of [['west',6.96,-16.43],['east',9.34,-16.35]]){
    positions[name]={name,x,z,yaw:Math.atan2(8.233-x,-18.93-z)};
  }
  const result={revision:map.mapRevision};
  for(const [key,pose] of Object.entries(positions)){
    const {name,x,z,yaw}=pose;
    const walker=new SoloCamera(map,pose);
    walker.setKey('KeyW',true);
    const ticks=['carving','die'].includes(key)?12:17;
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
  result.detail={...result.carving,y:original.detailHeight};
  return result;
}"""
ANGLES = ('crew','cloth','jars','carving','die','west','east')
POSES = ANGLES + tuple('low' + key.capitalize() for key in ANGLES) + ('detail',)
RECHECK = ('lowCloth','lowJars','carving','detail','lowCarving','lowDie')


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
            write(root / (tag + '-jar.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in poses:
                pose = scene[key]
                if key in ('crew','cloth','jars','carving'):
                    assert pose['name'] == {'crew':'Heron seal','cloth':'Dyed screens',
                                           'jars':'Hidden jars','carving':'Jar carving'}[key]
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


def encounters(root, folders, i):
    tag, package = BOTH[i], folders[i]
    bot = root / (tag + '-bot/BotNavigationChecks.dll')
    assert (bot.parent / 'PrismYard.Server.dll').read_bytes() == (package / 'PrismYard.Server.dll').read_bytes()
    tools.invoke('dotnet', bot, '--dyer-return', package, root / (tag + '-return.json'))
    tools.invoke('dotnet', bot, '--dyer-encounters', package, root / (tag + '-rooms.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
        tools.invoke('dotnet', bot, '--dyer-room-damage', *folders, root / 'damage.json')


def arrivals(root, folders, i):
    tag = BOTH[i]
    tools.invoke(sys.executable, '-B', tools.QA / 'DyerArrivals/run.py', tag, folders[i],
                 root / 'arrivals', ('Slingpost', 'Giltbarb')[i],
                 '--return-control', root / (tag + '-return.json'))


def walk(root, folders, i):
    out = str(root / BOTH[i])
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)


def readback(root, read, route, zoom, revisions):
    key = f'{route}-{zoom}'
    a, b = [read(f'{tag}-{key}') for tag in BOTH]
    repeats = {}
    if route in RECHECK:
        for tag, sample in zip(BOTH, (a, b), strict=True):
            name = tag + '-' + key
            confirmed = read('rep1/' + name)
            assert confirmed == read('rep2/' + name)
            if sample != confirmed:
                assert route == 'detail' and zoom == 1
                assert dict(sample,colour=None) == dict(confirmed,colour=None)
                repeats[tag] = confirmed['colour']['frames']

    assert [r['revision'] for r in (a, b)] == revisions
    assert a['zoom'] == b['zoom'] == zoom and a['config'] == b['config']
    assert a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 12 if route.lower().endswith(('die','carving','detail')) else 17
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    visible = [m['visible'] for m in b['masks']]
    assert all(visible) and a['config']['camera']['crouching'] == route.startswith('low')
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), visible=visible, ticks=ticks,
                  repeatColour=repeats, metres=a['distance'], zoom=zoom, repeats=2 if route in RECHECK else 0)
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first and first == last
        if route.lower().endswith(('die','cloth','crew')):
            assert not empty and not occupied
        if route == 'detail' and zoom == 2:
            assert empty
        if repeats:
            assert set(repeats) == set(BOTH)
            # A wider pose sequence and the two short runs can render different
            # backgrounds at the synthetic low eye. Compare like-for-like edits.
            checks = [read('rep1/' + tag + '-' + key) for tag in BOTH]
            u0,v0,u1,v1 = [b64decode(t) for row in checks for t in row['colour']['samples'][mode]]
            assert view.changed(u0,u1) == empty and view.changed(v0,v1) == occupied
        outside = occupied - empty
        edge = occupied & first
        coverage, exceptions = {}, []
        if mode == 'WebGL':
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
        if outside:
            assert route == 'detail' and zoom == 2 and outside == {144*480 + 230}
            i, = outside
            assert i in edge and any(i + d in empty for d in (-481,-480,-479,-1,1,479,480,481))
            if mode == 'WebGL':
                assert after[i] == 191
            exceptions.append(dict(x=230,y=144,rgba=[list(t[i*4:i*4+4]) for t in raw]))
        if mode == 'Canvas':
            assert all(any(i+p not in first for p in (-481,-480,-479,-1,1,479,480,481)) for i in edge)
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last), paintPixels=len(empty),
                            occupiedChanges=len(occupied), occluded=len(empty - occupied), overlap=len(edge),
                            edgeAlpha=coverage, outside=len(outside), edgeSamples=exceptions, hashes=hashes)
    return result


def stations(root, read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    assert digest(before) == recorded['stations']['afterSha256']
    assert before.keys() == after.keys() and len(before) == 24
    revisions = {}
    for world, a in before.items():
        b = after[world]
        revisions[world] = [a['revision'], b['revision']]
        assert (a['revision'] != b['revision']) == (world == WORLD)
        assert dict(a, revision=None) == dict(b, revision=None)
        for rig, choice in zip(b['rigs'], view.RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6 and all(s['visible'] for s in rig['samples'])
        for name in ('crew', 'cover', 'machine'):
            pose = a[name]
            assert pose['clearance'] > .45 and pose['moved'] >= .75 and len(pose['hashes']) == 2
    extras = {pose + ('' if zoom == 1 else '2x'): readback(root, read, pose, zoom, revisions[WORLD])
              for pose in POSES for zoom in (1,2)}
    assert extras['detail2x']['pose']['camera']['y'] == -.76
    return dict(**extras, actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144,
                changedStatic=[], colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions)


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','dyer-qa').replace('thread-sign.js','quill.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','quill.js')
                                                .replace('coil-qa','dyer-qa'))]:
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
                    'assets/worlds/marrakesh/quill.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


def recertify(final):
    """The optional first Giltbarb publication isolates the layout recut."""
    original = final.parent / 'giltbarb-live'
    if not original.is_dir() or original == final:
        return None
    def inventory(directory):
        return {p.relative_to(directory).as_posix(): sha256(p.read_bytes()).hexdigest()
                for p in sorted(directory.rglob('*')) if p.is_file()}
    a, b = inventory(original), inventory(final)
    assert a.keys() == b.keys()
    changes = {k:[a[k], b[k]] for k in a if a[k] != b[k]}
    assert set(changes) == {'PrismYard.Server.staticwebassets.endpoints.json', 'wwwroot/yard.css',
                            'wwwroot/yard.css.br', 'wwwroot/yard.css.gz'}
    assert a['PrismYard.Server.dll'] == b['PrismYard.Server.dll']
    return dict(files=len(a),before=digest(a),after=digest(b),delta=changes)


SCRIPTS = {
    'assets/worlds/marrakesh/quill.js': 'd1a10675851b3296af73a9bab7937bc44dda264aa1855a0146412f3fbeaaff20',
    'yard.css': '582d14c96e73a5681ece9ca2ee832b948e2b586569db62a52d84a8d89b66677e',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    assert {k:new[k] for k in SCRIPTS} == SCRIPTS
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and all(old[k] == new[k] for k in atlas)
    assert changes == sorted(k + ext for k in SCRIPTS for ext in ('', '.br', '.gz'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('17-'))
    assert len(served) == len(SCRIPTS)+6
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
                atlas=dict(unchanged=len(atlas), updated=[]))


def fit(mesh):
    edges, gaps, heights = [], [], []
    faces = mesh['faces']
    for face in faces:
        levels = []
        for i in face['indices']:
            x,y,z = mesh['vertices'][i]
            assert z > 0
            h = (y*1.85 - .278) / .871
            radius = .197+(h-.116)*.083/.21 if h<.326 else .28+(h-.326)*.012/.116 if h<.442 else .292
            edges.append(radius*math.sin(math.pi/12)-abs(3.5*x-.833))
            gaps.append(z*.72-radius*math.cos(math.pi/12))
            levels.append(h)
        for bend in (.326,.442):
            assert not (min(levels)<bend-1e-6 and max(levels)>bend+1e-6)
        heights.extend(levels)
    assert min(edges)>0 and min(gaps)>0 and max(gaps)<.003
    return dict(faces=len(faces), vertices=len(set(i for q in faces for i in q['indices'])),
                edgeMarginMm=round(min(edges)*1000,4), minGapMm=round(min(gaps)*1000,4),
                maxGapMm=round(max(gaps)*1000,4), finishes=Counter(q['material'] for q in faces))


def fit(mesh):
    edges, gaps = [], []
    faces = mesh['faces']
    for face in faces:
        levels = []
        for i in face['indices']:
            x,y,z = mesh['vertices'][i]
            assert z > 0
            h = (y*1.85 - .278) / .871
            radius = .197+(h-.116)*.083/.21 if h<.326 else .28+(h-.326)*.012/.116 if h<.442 else .292
            edges.append(radius*math.sin(math.pi/12)-abs(3.5*x-.833))
            gaps.append(z*.72-radius*math.cos(math.pi/12))
            levels.append(h)
        for bend in (.326,.442):
            assert not (min(levels)<bend-1e-6 and max(levels)>bend+1e-6)
    assert min(edges)>0 and min(gaps)>0 and max(gaps)<.003
    return dict(faces=len(faces), vertices=len(set(i for q in faces for i in q['indices'])),
                edgeMarginMm=round(min(edges)*1000,4), minGapMm=round(min(gaps)*1000,4),
                maxGapMm=round(max(gaps)*1000,4), finishes=Counter(q['material'] for q in faces))


def jar(read, revisions):
    rows = [read(tag + '-jar') for tag in BOTH]
    assert [r['revision'] for r in rows] == revisions
    placement = dict(mesh='frontline-screen-0', position=[7.4,0,-19.2], rotationY=0,
                     scale=[3.5,1.85,.72])
    assert all(row['instance'] == placement for row in rows)
    a,b = [row['mesh'] for row in rows]
    # Keep the cloth, jars, reverse token, surface and attachments exactly where they were.
    assert a['faces'][:1304] == b['faces'][:1304] and a['vertices'][:2253] == b['vertices'][:2253]
    reports = {}
    for tag, mesh in zip(BOTH, (a,b), strict=True):
        fixed, changed = mesh['faces'][:1304], mesh['faces'][1304:]
        assert max(i for q in fixed for i in q['indices']) == 2252
        assert min(i for q in changed for i in q['indices']) == 2253
        reports[tag] = fit(dict(mesh, faces=changed))
    assert [r['faces'] for r in reports.values()] == [47,63]
    assert [r['vertices'] for r in reports.values()] == [185,253]
    return dict(placement=placement, retainedFaces=1304, retainedVertices=2253, **reports)


def geometry_report(read, revisions, previous):
    old, new = [read(tag + '-geometry') for tag in BOTH]
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'),b.pop('revision')] == pair
        assert dict(a,details=None) == previous['unchanged'][world]
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a,b = old.pop(WORLD),new.pop(WORLD)
    one,two = a.pop('details'),b.pop('details')
    changed, = [[x,y] for x,y in zip(one,two,strict=True) if x != y]
    assert all(x[0]=='frontline-screen-0' for x in changed)
    assert [(x[1],x[3]) for x in changed] == [(1351,2438),(1367,2506)]
    assert a == dict(b,faces=a['faces'],data=a['data']) and b['faces'] - a['faces'] == 16
    vertices = dict(mesh=[x[3] for x in changed],sector=[sum(x[3] for x in rows) for rows in (one,two)])
    return dict(unchanged=old,changedMesh=[x[:3] for x in changed],vertices=vertices,before=a,after=b,
                totals={k:b[k]+sum(r[k] for r in new.values()) for k in ('meshes','faces','instances')})


def local(root, folders, i):
    encounters(root, folders, i)
    arrivals(root, folders, i)
    walk(root, folders, i)
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('quill_tour_check', url, root / (BOTH[i] + '-quill'))
    if i:
        room_clocks(root, folders)


def circuits(read, revisions, hashes):
    records = []
    for i,tag in enumerate(BOTH):
        data = read(tag + '-return')
        assert data.pop('revision') == revisions[i] and data.pop('serverSha256') == hashes[i]
        records.append(data)
    assert records[0] == records[1] and data['world'] == WORLD and data['tickRate'] == 60
    trips, bots, returns = data['trips'], data['bots'], data['doorReturns']
    assert {(t['team'], t['crouch']) for t in trips} == {
        (team, low) for team in ('cyan','amber') for low in (False,True)}
    assert len(trips)==4 and len(bots)==2 and len(returns)==32
    assert all(len(t['doors'])==9 and len(t['shelterReturns'])==3 and not t['replans'] for t in returns)
    errors = [t['returnError'] for seat in returns for t in seat['doors']+seat['shelterReturns']]
    assert max(errors)<=.002 and all(not t['replans'] and t['spawnError']<=.002 for t in trips)
    rays = [r['hitMetres'] is None for t in trips for r in t['sight']]
    assert len(rays)==128 and sum(rays)==92
    protections = [m for t in data['protections'] for m in t['matrices']]
    assert len(protections)==4 and all(m['opposingSeatsPerStart']==8 and m['lines']==m['pulses']==[0]*8
                                      for m in protections)
    turns = [r for team in bots for r in team['turns']]
    assert len(turns)==86 and all(r['plans']==1 for r in turns)
    return dict(sha256=digest(data), routes=sum(len(v['routes']) for v in trips),
                rooms=sum(len(v['rooms']) for v in trips), crossings=sum(len(v['crossings']) for v in trips),
                doorReturns=288, shelterReturns=96, maxReturnErrorM=max(errors), protectedStarts=256,
                botTurns=len(turns), maxTurnErrorM=max(t['error'] for t in turns),
                clear=sum(rays), blocked=len(rays)-sum(rays))


def combat(read, revisions, hashes):
    data = read('damage')
    assert len(data['aims']) == 109 and data['comparison']['passed']
    assert data['comparison']['newlyDamagingSamples'] == 0
    a,b = [data[tag] for tag in BOTH]
    assert [r['serverSha256'] for r in (a,b)] == hashes
    assert [r['mapRevision'] for r in (a,b)] == revisions
    assert a['damage'] == b['damage'] and a['fixtures'] == b['fixtures']
    assert a['acceptedShots'] == b['acceptedShots'] == 124696
    assert [r['acceptedShots'] for r in b['fixtures']]==[55808,55808,11772,1308]
    return dict(shots=b['acceptedShots'], fixtures=b['fixtures'], newDamage=data['comparison']['newDamage'],
                damagingShots=sum(q['damagingShots'] for q in b['fixtures']), digest=digest(b['damage']))


def paths(read, revisions, hashes):
    record = read('arrivals/sealed/comparison')
    assert len(record['publications']) == 2
    for i, tag in enumerate(BOTH):
        record_i = record['publications'][i]
        assert record_i['mapRevision'] == revisions[i] and record_i['serverSha256'] == hashes[i]
        assert read('arrivals/sealed/' + tag + '-dyer-returns') == read(tag + '-return')
        assert read('arrivals/sealed/' + tag + '-dyer')['equalities'] == record['equalities']
    assert record['routeCount'] == 32 and record['samples'] == 28402
    assert record['arrivalFirsts']['races'] == 128
    shots = record['exposure']['roomShots']
    assert sum(r['accepted'] for r in shots.values()) == 7808
    return dict(**fields(record, 'routeCount','samples','arrivalFirsts','patrolLegs','equalities',
                         'scope'), roomShots=shots, acceptedShots=7808)


def local_report(read, revisions, hashes, prior, folders):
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
                   and r['deviceUsers'] == 3 and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromFirstStop',
                                          'restoredLegacyYerevanCheckpoint', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Market arch','Hanging indigo','Dye vats','Service lane']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('hidden-jars', 'census-lens'):
            rows = read(tag + '-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn'] and r['muted']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            key = 'viewpoint'
            stable = [fields(r, 'width', 'touch', key, 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    tour = read('before-quill/quill')
    assert tour == read('after-quill/quill') and [r['width'] for r in tour] == [1120,320]
    assert all(not v['errors'] and len(v['visits'])==18 and v['touchEmulation']==(v['width']==320) for v in tour)
    controls['story'] = dict(steps=[v['step'] for v in tour[0]['visits']], widths=[1120,320],
                             transcript=digest(tour))
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 128 and len(moving) == 16 and not any(v['contacts'] for v in fixed)
    assert tools.pursuit(moving)['pursuitContacts'] == 1
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, controls=controls, encounters=live, jar=jar(read,revisions),
                clocks=clock_report(read, folders, hashes, revisions),
                arrivals=paths(read, revisions, hashes), movingSight=views,
                circuits=circuits(read, revisions, hashes), combat=combat(read, revisions, hashes), visits=tools.summarise(fixed),
                pursuits=tools.pursuit(moving), openings=prior['races']['Dyer’s Cut'])


def browser(root, folders, i):
    with patch.object(base, 'BASELINE', BASELINE):
        base.browser(root, folders, i)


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
                  assemblies=dict(zip(BOTH, hashes)), dyer=local_report(read, revisions[WORLD], hashes, prior, folders),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['dyer']['visits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
