"""Paired Presswell regression across 24 worlds with Ink Junction press and firing probes."""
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

BASELINE = suite.ARCHIVE / 'giltbarb/checks/regression.json'
WORLD = 'melbourne'
GEOMETRY = base.brineglass_checks.GEOMETRY.replace('harbor', WORLD)
SALVAGE = base.MESH.replace('cape-town', WORLD)
MESH = """async world => {
  const {worldScene:scene}=await import('/assets/worlds/'+world+'/scene.js');
  const {viewFaces,imprintDuration,imprintSites}=scene;
  if (!viewFaces||viewFaces(null,null,{player:{}})?.length) throw Error("unexpected press");
  const choices=['choose','mint','red','ready'];
  const run=choices.map(stage=>({stage,elapsed:0}));
  for(const elapsed of [0,650,1300,1370,1950,2460,2700,3200,3650,3900,imprintDuration])
     run.push({stage:'print',elapsed});
  run.push({stage:'print',still:true},{stage:'proof'});
  const samples=[];
  for(const imprint of run){
    const player={imprint};
    if(viewFaces(null,null,{active:true,player})?.length) throw Error('active imprint');
    const faces=viewFaces(null,null,{active:false,player});
    if(!faces.length || faces.some(f=>f.points.length<3 ||
       !f.points.flat().every(Number.isFinite)))throw Error('missing press');
    const encoded=new TextEncoder().encode(JSON.stringify(faces));
    const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',encoded)),
                         b=>b.toString(16).padStart(2,'0')).join('');
    samples.push({...imprint,faces:faces.length,hash});
  }
  return {samples,imprintSites,imprintDuration};
}"""
CAMERAS = base.CAMERAS.split('  // The panorama')[0] + """
  const {coverView,machineLog,fieldStory}=await import('/frontline-tour.js');
  const crew=crewView(world,view.scene),wall=coverView(world,view.scene),machine=machineLog(world,view.scene);
  const stops=fieldStory(world,crew,wall,machine).views;
  const at=name=>stops.find(v=>v.name===name);
  const positions={crew,wall,van:frontlineStops(world,view.scene)[2],lane:crew.alternate,air:machine.alternate,
                   mark:at('Printer’s mark'),north:at('North face'),south:at('South face')};
  for (const [name,z,yaw] of [['front',-18.12,0],['back',-11.88,Math.PI]]){
    positions[name]={name,x:-6.308,z,yaw};
    positions[name+'Ink']={name,x:-5.755,z,yaw};
  }
  const result={revision:map.mapRevision};
  for(const [key,pose] of Object.entries(positions)){
    const {name,x,z,yaw}=pose;
    const walker=new SoloCamera(map,pose);
    walker.setKey('KeyW',true);
    const ticks=['lane','air'].includes(key)?9:17;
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
  result.detail={...result.mark,y:positions.mark.detailHeight};
  return result;
}"""
ANGLES = ('crew','wall','van','lane','air','mark','north','south','front','back','frontInk','backInk')
POSES = ANGLES + tuple('low' + key[0].upper()+key[1:] for key in ANGLES) + ('detail',)


def explore(root, package, i):
    with patch.multiple(base, WORLD=WORLD, CAMERAS=CAMERAS, MESH=MESH, POSES=POSES):
        actor_capture(root, package, i, POSES)
        base.alpha(root, package, i)


def actor_capture(root, package, i, poses=POSES):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            write(root / (tag + '-imprint.json'), page.evaluate(MESH, WORLD))
            write(root / (tag + '-salvage.json'), page.evaluate(SALVAGE, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in poses:
                pose = scene[key]
                if key in ('crew','van','mark'):
                    assert pose['name'] == {'crew':'Last edition','van':'Press van','mark':'Printer’s mark'}[key]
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
    tools.invoke('dotnet', bot, '--ink-return', package, root / (tag + '-return.json'))
    tools.invoke('dotnet', bot, '--ink-encounters', package, root / (tag + '-rooms.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
        tools.invoke('dotnet', bot, '--ink-room-damage', *folders, root / 'damage.json')


def recorded_race(root):
    """Account for the already shipped 8 mm distance change at Amber seat 5."""
    from InkArrivals import run as driver
    saved = driver.base.read(driver.base.ARCHIVE / 'lampline/signal-races.json')
    old, = [row for row in saved['candidate']['sectors'] if row['name'] == 'Ink Junction']
    latest = json.loads((root / 'before-signal.json').read_bytes())
    fresh, = [row for row in latest['baseline']['sectors'] if row['name'] == 'Ink Junction']
    seat = old['sides'][1]['seats'][4]
    assert seat['slot'] == 5 and seat['markADeckMetres'] == seat['markBDeckMetres'] == 19.492
    seat.update(markADeckMetres=19.5, markBDeckMetres=19.5)
    assert all(fresh[k] == old[k] for k in ('name','summary','sides','legs'))
    return fresh


def arrivals(root, folders, i):
    # Use the complete current opening survey for the signed path distances.
    from InkArrivals import run as driver
    out, tag = root / 'arrivals', BOTH[i]
    out.mkdir(exist_ok=True)
    binary = out / ('bin-' + tag)
    tools.invoke('dotnet', 'build', driver.HERE / 'Ink.csproj', '-c', 'Release', '--artifacts-path',
                 out / ('compiler-' + tag), '-o', binary, '-p:GameDir=' + str(folders[i]), '-v:q')
    label = ('Giltbarb','Presswell')[i]
    tools.invoke('dotnet', binary / 'BotNavigationChecks.dll', folders[i], out / 'sealed' / tag, label)



def certify(root, tag, revision, server):
    from InkArrivals import run as driver
    out = root / 'arrivals'
    def read(suffix):
        return driver.base.read(out / 'sealed' / (tag + '-ink-' + suffix))
    chart, opening, focus, returns = map(read, ('tracks.json.gz','openings.json','contact.json','returns.json'))
    assert chart['mapRevision'] == opening['mapRevision'] == focus['mapRevision'] == returns['revision'] == revision
    assert chart['serverSha256'] == server and chart['tickRate'] == 60 and chart['world'] == WORLD
    assert returns == driver.base.read(root / (tag + '-return.json'))
    assert returns['trips'] == driver.base.read(driver.base.ARCHIVE / 'carbonleaf/ink-return.json')['trips']
    race = recorded_race(root)
    assert dict(race, mapRevision=revision) == opening['race']
    poses, offsets = {}, {}
    replay = driver.base.read(out / (tag + '-xyz.json'))
    for path in chart['paths']:
        name = path['name']
        rows = [dict(zip(chart['fields'],r,strict=True)) for r in path['samples']]
        assert [r[1:4] for r in path['samples']] == replay[name]
        seat = next(t for t in race['sides'] if t['team'] == path['team'])['seats'][path['slot']-1]
        key = 'mark' + path['mark'] + 'Deck'
        assert len(rows)-1 == path['arrivalTick'] == seat[key+'Ticks']
        assert abs(path['metresToDeck'] - seat[key+'Metres']) <= .00050001
        assert path['plans'] == 1 and path['maxFlatError'] == path['maxTerrainError'] == 0
        assert path['maxBudgetError'] < 1e-12
        assert rows[-1]['surface'] == 'deck' and rows[-2]['surface'].endswith('-ramp')
        for last, step in zip(rows, rows[1:]):
            assert step['grounded'] and abs(step['y'] - step['groundY']) < 1e-7
            assert not step['wallEvent'] and not step['replan']
            magnitude = math.hypot(step['forward'], step['strafe'])
            distance = step['targetDistanceM']
            if name.startswith('a5-') and 86 <= step['tick'] <= 101:
                # The turn target lies 1 cm east of the grid centre.
                assert step['targetX'] == 6 and abs(step['targetZ']-13.2) < 1e-12
                distance = math.hypot(last['x']-6.01,last['z']-step['targetZ'])
                assert abs(last['x'] + distance * math.sin(step['yawRad']) - 6.01)<1e-12
                offsets.setdefault(name,[]).append(step['tick'])
            assert abs(magnitude - min(1,max(.15,distance/.95))) < 1e-12, (name,step['tick'])
        poses[name] = rows
    assert len(poses) == len(replay) == 32 and all(len(v)==16 for v in offsets.values())
    patrols = {}
    for side in opening['patrols']:
        legs = side['legs']
        assert len(legs)==10 and legs[-1]['name']=='Original spawn'
        assert all(not q['contacts'] and q['errorMetres'] < .45 for q in legs)
        patrols[side['team']] = dict(legs=len(legs),ticks=sum(q['ticks'] for q in legs),
                                     maxError=max(q['errorMetres'] for q in legs))
    exposure = driver.certify_sight(opening, focus, poses)
    assert sum(r['accepted'] for r in exposure['roomShots'].values())==488
    return dict(routeCount=len(poses), samples=sum(map(len,poses.values())), positions=digest(chart['paths']),
                pairings=digest(opening['contacts']), focused=digest(focus['assignments']),
                patrols=patrols, patrolHash=digest(opening['patrols']), ledgeTicks=offsets,
                arrivalFirsts=race['summary'], roomShots=exposure['roomShots'],acceptedShots=488,
                withContact=exposure['withContact'], medianFirstTick=exposure['medianFirstTick'])


def walk(root, folders, i):
    out = str(root / BOTH[i])
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)


def readback(root, read, route, zoom, revisions):
    key = f'{route}-{zoom}'
    a, b = [read(f'{tag}-{key}') for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['zoom'] == b['zoom'] == zoom and a['config'] == b['config']
    assert a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 9 if route.lower().endswith(('lane','air')) else 17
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
        affected = ('crew','lane','van','front','back','frontink','backink')
        assert bool(empty) == route.lower().endswith(affected)
        outside = occupied - empty
        edge = occupied & first
        coverage, exceptions = {}, []
        if mode == 'WebGL':
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
        if outside:
            assert route == 'lowBack' and mode == 'WebGL' and zoom == 1 and outside == {46*480 + 218}
            i, = outside
            assert i in edge and any(i + d in empty for d in (-481,-480,-479,-1,1,479,480,481))
            if mode == 'WebGL':
                assert after[i] == 128
            exceptions.append(dict(x=218,y=46,rgba=[list(t[i*4:i*4+4]) for t in raw]))
        if mode == 'Canvas':
            interior = {i for i in edge if all(i+p in first for p in (-481,-480,-479,-1,1,479,480,481))}
            if interior:
                assert route == 'lowVan' and zoom == 1 and interior == {480*149+262,480*150+262}
                for i in sorted(interior):
                    assert i in empty and any(i+dx+480*dy not in first
                        for dx in range(-3,4) for dy in range(-3,4))
                    exceptions.append(dict(x=i%480,y=i//480,rgba=[list(t[i*4:i*4+4]) for t in raw]))
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last), paintPixels=len(empty),
                            occupiedChanges=len(occupied), occluded=len(empty - occupied), overlap=len(edge),
                            edgeAlpha=coverage, outside=len(outside), edgeSamples=exceptions, hashes=hashes)
    return result


def stations(root, read, recorded):
    with patch.multiple(base, WORLD=WORLD, POSES=POSES, readback=readback):
        return base.stations(root, read, recorded)


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','ink-qa').replace('thread-sign.js','imprint.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','imprint.js')
                                                .replace('coil-qa','ink-qa'))]:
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
                    'assets/worlds/melbourne/imprint.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


PLATE = 'assets/sector-atlas/18-crew-now.webp'
SCRIPTS = {
    'assets/worlds/melbourne/hand-press.js': '1c915d60a829949c4dbdd01505b1342bb64a482c58ffb00ccdb554be2acb7b23',
    'yard.css': '8758d9500a3ef4f54471c7572c3f22719b1c9ee566a4cb85fcddbe4d218f4d50',
    'client.js': 'abe2405a04e82fe97ae074b6f317b425c984787d362ff3b776bdb32df6e62e74',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    assert {k:new[k] for k in SCRIPTS} == SCRIPTS
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and [k for k in atlas if old[k] != new[k]] == [PLATE]
    assert new[PLATE] == '772dd2c70c9c305430e5d932dcdd49e382749b31031687c0af8c4b8fd97af799'
    assert changes == sorted([PLATE]+[k + ext for k in SCRIPTS for ext in ('', '.br', '.gz')])
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('18-'))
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
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=143, updated=[PLATE]))


def press(read, revisions):
    a, b = [read(tag + '-salvage') for tag in BOTH]
    assert [row['revision'] for row in (a,b)] == revisions
    assert a['instance'] == b['instance'] == dict(mesh='frontline-salvage',position=[-5.5,0,-15],
                                                   rotationY=0,scale=[2.75,1.85,1.2])
    def faces(mesh):
        return Counter((f['material'],tuple(tuple(mesh['vertices'][i]) for i in f['indices']))
                       for f in mesh['faces'])
    old, new = faces(a['mesh']), faces(b['mesh'])
    added = new - old
    assert sum((old & new).values()) == 596 and sum(added.values()) == 186
    sides = Counter()
    for (_, points), n in added.items():
        assert all(max(abs(x),abs(z))<.5 and 0<y<1 for x,y,z in points)
        assert all(z*points[0][2]>0 for x,y,z in points)
        sides['positive' if points[0][2]>0 else 'negative'] += n
    depth = max(abs(p[2])*1.2 for f in added for p in f[1])
    assert sides == {'positive':93,'negative':93} and abs(depth-.577)<1e-9
    return dict(placement=a['instance'],preservedFaces=596,removedFaces=34,addedFaces=sides,
                clearanceMm=round((.6-depth)*1000,3))


def proof(read):
    data = read('after-imprint')
    assert data == read('before-imprint') and data['imprintDuration'] == 4200
    samples = data['samples']
    assert len(samples) == 17 and len({r['hash'] for r in samples[-3:]}) == 1
    return dict(**data, excludedInPlay=len(samples))


def story(root, revisions):
    import imprint_tour
    reports = []
    for tag, rev in zip(BOTH, revisions):
        folder = root / (tag + '-tour')
        imprint_tour.verify(folder)
        rows = json.loads((folder / 'tour.json').read_bytes())
        assert all(row['revision']==rev for row in rows)
        reports.append(rows)
    results = []
    for a,b in zip(*reports, strict=True):
        stable = lambda v:[fields(r,'camera','stage') for r in v['visits']]
        assert stable(a)==stable(b) and a['walk']==b['walk']
        for x,y in zip(a['cards'],b['cards'],strict=True):
            assert dict(x,frame=None,sha256=None)==dict(y,frame=None,sha256=None)
            if a['width']==1120:
                assert x==y
        results.append(dict(**fields(b,'width','mode','motion'), visits=len(stable(b)),
            transcript=digest(stable(b)), cards=[r['cards'] for r in (a,b)]))
    assert sum(r['visits'] for r in results)==136
    return results


def geometry_report(read, revisions, previous):
    old, new = [read(tag + '-geometry') for tag in BOTH]
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'),b.pop('revision')] == pair
        assert dict(a,details=None) == dict(previous['after'] if world == 'marrakesh' else previous['unchanged'][world], details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a,b = old.pop(WORLD),new.pop(WORLD)
    one,two = a.pop('details'),b.pop('details')
    changed, = [[x,y] for x,y in zip(one,two,strict=True) if x != y]
    assert all(x[0]=='frontline-salvage' for x in changed)
    assert [(x[1],x[3]) for x in changed] == [(630,1646),(782,2470)]
    assert a == dict(b,faces=a['faces'],data=a['data'],materials=a['materials']) and b['faces'] - a['faces'] == 152
    vertices = dict(mesh=[x[3] for x in changed],sector=[sum(x[3] for x in rows) for rows in (one,two)])
    return dict(unchanged=old,changedMesh=[x[:3] for x in changed],vertices=vertices,before=a,after=b,
                totals={k:b[k]+sum(r[k] for r in new.values()) for k in ('meshes','faces','instances')})


def local(root, folders, i):
    encounters(root, folders, i)
    arrivals(root, folders, i)
    walk(root, folders, i)
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('imprint_tour', root / (BOTH[i] + '-tour'), '--url', url)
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
    assert all(len(t['doors']) == 10 and not t['replans'] for t in returns)
    errors = [t['returnError'] for seat in returns for t in seat['doors']]
    assert max(errors)<=.002 and all(not t['replans'] and t['spawnReturnErrorMetres']<=.002 for t in trips)
    protections = [m for t in data['protections'] for m in t['directed']]
    assert len(protections)==256 and all(not m['visible'] and not m['pulse'] for m in protections)
    turns = [r for team in bots for r in team['turns']]
    assert len(turns)==62 and all(r['plans']==1 for r in turns)
    return dict(sha256=digest(data), routes=sum(len(v['routes']) for v in trips),
                visits=sum(len(v['visits']) for v in trips), crossings=sum(len(v['crossings']) for v in trips),
                doorReturns=len(errors), maxReturnErrorM=max(errors), protectedStarts=256,
                botTurns=len(turns), maxTurnErrorM=max(t['error'] for t in turns))


def combat(read, revisions, hashes):
    data = read('damage')
    assert len(data['aims']) == 109 and data['comparison']['passed']
    assert data['comparison']['newlyDamagingSamples'] == 0
    a,b = [data[tag] for tag in BOTH]
    assert [r['serverSha256'] for r in (a,b)] == hashes
    assert [r['mapRevision'] for r in (a,b)] == revisions
    assert a['damage'] == b['damage'] and a['fixtures'] == b['fixtures']
    assert a['acceptedShots'] == b['acceptedShots'] == 115976
    assert [r['acceptedShots'] for r in b['fixtures']]==[55808,55808,3924,436]
    return dict(shots=b['acceptedShots'], fixtures=b['fixtures'], newDamage=data['comparison']['newDamage'],
                damagingShots=sum(q['damagingShots'] for q in b['fixtures']), digest=digest(b['damage']))


def local_report(root, read, revisions, hashes, prior, folders):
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
                   and r['deviceUsers'] in (2,3) and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromFirstStop',
                                          'restoredLegacyYerevanCheckpoint', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Bookbinder’s workroom','Tram Lane Book Exchange','Green tram stop']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('on-air', 'delivery-lane'):
            rows = read(tag + '-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            key = 'deliveryLane' if stop == 'delivery-lane' else 'clockHouse'
            stable = [fields(r, 'width', 'touch', key, 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    controls['story'] = story(root,revisions)
    paired = [certify(root, tag, rev, h) for tag,rev,h in zip(BOTH,revisions,hashes)]
    assert paired[0]==paired[1]
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 144 and len(moving) == 16 and not any(v['contacts'] for v in fixed)
    assert tools.pursuit(moving)['pursuitContacts'] == 0
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, controls=controls, encounters=live, press=press(read,revisions),proof=proof(read),
                clocks=clock_report(read, folders, hashes, revisions),
                arrivals=paired[0], movingSight=views,
                circuits=circuits(read, revisions, hashes), combat=combat(read, revisions, hashes), visits=tools.summarise(fixed),
                pursuits=tools.pursuit(moving), openings=prior['races']['Ink Junction'])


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
                  assemblies=dict(zip(BOTH, hashes)), ink=local_report(root, read, revisions[WORLD], hashes, prior, folders),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['ink']['visits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
