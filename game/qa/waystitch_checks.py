"""Paired Waystitch regression across 24 worlds with Frostwheel mural and firing probes."""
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

BASELINE = suite.ARCHIVE / 'presswell/checks/regression.json'
WORLD = 'montreal'
GEOMETRY = base.brineglass_checks.GEOMETRY.replace('harbor', WORLD)
MESH = base.MESH.replace('cape-town', WORLD).replace('frontline-salvage','spokeline-cues')
CAMERAS = base.CAMERAS.split('  // The panorama')[0] + """
  const {coverView,machineLog,fieldStory}=await import('/frontline-tour.js');
  const crew=crewView(world,view.scene),wall=coverView(world,view.scene),machine=machineLog(world,view.scene);
  const stops=fieldStory(world,crew,wall,machine).views;
  const at=name=>stops.find(v=>v.name===name);
  const positions={crew,wall,machine,stoops:crew.alternate,steps:machine.alternate,die:at('Shift record'),
    bakery:at('Bakery'),pole:at('Rear pole'),clasp:at('Brass clasp'),
    blue:{name:'Blue',x:19.558,z:-4.2,yaw:Math.PI},red:{name:'Red',x:23.27,z:-4.2,yaw:Math.PI}};
  const result={revision:map.mapRevision};
  for(const [key,pose] of Object.entries(positions)){
    const {name,x,z,yaw}=pose;
    function actor(ticks){
      const walker=new SoloCamera(map,pose);
      walker.setKey('KeyW',true);
      for(let i=0;i<ticks;i++)walker.step(1/60);
      const distance=Math.hypot(walker.x-x,walker.z-z);
      if(Math.abs(distance-.1*ticks)>1e-6)throw Error('blocked '+name+' '+distance);
      for(const p of [pose,walker]){
        const clearance=Math.min(map.halfSize-Math.abs(p.x),map.halfSize-Math.abs(p.z),
          ...map.blocks.map(b=>Math.hypot(Math.max(0,Math.abs(p.x-b.x)-b.w/2),Math.max(0,Math.abs(p.z-b.z)-b.d/2))));
        if(clearance<=.45)throw Error('obstructed approach '+key+' '+clearance);
      }
      return {name,x,y:new SoloCamera(map,pose).y,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
    }
    const cap=key[0].toUpperCase()+key.slice(1);
    result[key]=result['low'+cap]=actor(14);
    const ticks={bakery:111,pole:71,clasp:59}[key];
    if(ticks)result['high'+cap]={...actor(ticks),y:pose.detailHeight};
  }
  return result;
}"""
ANGLES = ('crew','wall','machine','stoops','steps','die','bakery','pole','clasp','blue','red')
POSES = ANGLES + tuple('low' + key.capitalize() for key in ANGLES) + ('highBakery','highPole','highClasp')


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
            write(root / (tag + '-mural.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in poses:
                pose = scene[key]
                if key in ('crew','bakery','clasp'):
                    assert pose['name'] == {'crew':'Market wheel','bakery':'Bakery','clasp':'Brass clasp'}[key]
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
    tools.invoke('dotnet', bot, '--frostwheel-return', package, root / (tag + '-return.json'))
    tools.invoke('dotnet', bot, '--frostwheel-encounters', package, root / (tag + '-rooms.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'frost-sight.json')
        tools.invoke('dotnet', bot, '--moving-sight', 'gyumri', *folders, root / 'sight.json')



def arrivals(root, folders, i):
    tools.invoke(sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py', BOTH[i], folders[i],
                 root / 'arrivals', ('Presswell','Waystitch')[i], '--world', 'frostwheel')


def damage(root, folders, i):
    tag, package = BOTH[i], folders[i]
    pairs = root / 'pairs.json'
    if i==0:
        tools.run('goldspoke_checks_masks','fixtures',pairs)
    binary = root / ('rooms-' + tag)
    tools.invoke('dotnet', 'build', tools.QA / 'goldspoke_checks_room/Goldspoke.csproj', '-c', 'Release',
                 '-p:Publication='+str(package),'--artifacts-path',root/('room-obj-'+tag),'-o',binary,'-v:q')
    result = root / (tag + '-damage.json')
    tools.invoke('dotnet', binary / 'BotNavigationChecks.dll',package,pairs,result)
    tools.invoke('node',tools.QA/'goldspoke_checks_edges.mjs',package,pairs,result,root/(tag+'-edges.json'))


def masks(root, folders, i):
    with tools.serve(folders[i], root, 7260+i) as url:
        tools.run('goldspoke_checks_masks',url,root,root/'arrivals/sealed',BOTH[i])
        if i:
            with tools.serve(folders[0], root, 7260) as old:
                tools.run('goldspoke_checks_crossfire',old,url,root)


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
    ticks = {'highBakery':111,'highPole':71,'highClasp':59}.get(route,14)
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
        affected = ('bakery','pole','clasp','blue','red')
        assert bool(empty) == route.lower().endswith(affected)
        outside = occupied - empty
        edge = occupied & first
        coverage, exceptions = {}, []
        if mode == 'WebGL':
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
        assert not outside
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last), paintPixels=len(empty),
                            occupiedChanges=len(occupied), occluded=len(empty - occupied), overlap=len(edge),
                            edgeAlpha=coverage, outside=len(outside), edgeSamples=exceptions, hashes=hashes)
    return result


LEGACY = {'cape-town', 'gyumri', 'lisbon', 'marrakesh', 'melbourne', 'montreal',
          'rio-de-janeiro', 'seoul', 'stockholm', 'tokyo', 'yerevan'}


def stations(root, read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    assert digest(before) == recorded['stations']['afterSha256']
    assert before.keys() == after.keys() and len(before) == 24
    revisions = {}
    for world, a in before.items():
        b = after[world]
        revisions[world] = [a['revision'], b['revision']]
        assert (a['revision'] != b['revision']) == (world in LEGACY)
        assert dict(a, revision=None) == dict(b, revision=None)
        for rig, choice in zip(b['rigs'], view.RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6 and all(s['visible'] for s in rig['samples'])
        for name in ('crew', 'cover', 'machine'):
            pose = a[name]
            assert pose['clearance'] > .45 and pose['moved'] >= .75 and len(pose['hashes']) == 2
    extras = {pose + ('' if zoom == 1 else '2x'): readback(root, read, pose, zoom, revisions[WORLD])
              for pose in POSES for zoom in (1,2)}
    assert [extras[key+'2x']['pose']['camera']['y'] for key in ('highBakery','highPole','highClasp')] == [1.17,1.35,.96]
    return dict(**extras, actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144,
                changedStatic=[], colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions)


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','frostwheel-qa').replace('thread-sign.js','spokeline.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','spokeline.js')
                                                .replace('coil-qa','frostwheel-qa'))]:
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
                    'assets/worlds/montreal/spokeline.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


SCRIPTS = {
    'arena.js': '1a904f19b65493845eff0cd5630fc56a593ce660aea24b11f09d9744accabb14',
    'client.js': 'c1368facb52ce59a39a9f204a919d9424acf761cbbaaddce5efc9f089b29a47f',
    'frontline-tour.js': '82b9f65aeec13eda8bd9d195c7814df800cb32817cec47ae66f3d1da79aba7c7',
    'yard.css': '19786a03539fcfd741ffb4be3a7af217b6d4c93ff1f45b8138d2606437e205e3',
    'assets/worlds/montreal/spokeline.js': '96d84f4a5f91c88a2ee4c7f288f38d095a19e0ee11bbbc8be2eed694d371c854',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    assert {k:new[k] for k in SCRIPTS} == SCRIPTS
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and all(old[k] == new[k] for k in atlas)
    assert changes == sorted(k + ext for k in SCRIPTS for ext in ('', '.br', '.gz'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('19-'))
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
                atlas=dict(unchanged=len(atlas), updated=[]))


def mural(read, revisions):
    a,b = [read(tag+'-mural') for tag in BOTH]
    assert [a['revision'],b['revision']] == revisions
    assert a['instance'] == b['instance'] == dict(mesh='spokeline-cues',position=[0,0,0],rotationY=0,scale=[1,1,1])
    def flatten(raw):
        mesh=raw['mesh']
        assert mesh['decoration']
        return [(q['material'],tuple(tuple(mesh['vertices'][i]) for i in q['indices'])) for q in mesh['faces']]
    before,after=flatten(a),flatten(b)
    assert before[110:] == after[-266:]
    diff = Counter(after)-Counter(before)
    assert not Counter(before)-Counter(after)
    def disjoint(x,y):
        for shape in (x,y):
            for p,q in zip(shape,shape[1:]+shape[:1]):
                axis = lambda v:(v[0]-p[0])*(q[1]-p[1])-(v[1]-p[1])*(q[0]-p[0])
                if max(map(axis,x))<=min(map(axis,y))+1e-9 or min(map(axis,x))>=max(map(axis,y))-1e-9:
                    return True
        return False
    margin, depth, overlap = [], [], []
    for colour, poly in diff:
        z=poly[0][2]
        assert all(-9 < p[2] == z < -8.94 for p in poly)
        margin.extend(min(3.3-abs(x-21.5),2.3-abs(y-2.78)) for x,y,_ in poly)
        depth.append(z+9)
        first, *rest=poly
        assert all((p[0]-first[0])*(q[1]-first[1])>(q[0]-first[0])*(p[1]-first[1])
                   for p,q in zip(rest,rest[1:]))
        for material,other in after[:-266]:
            if material!=colour and abs(other[0][2]-z)<1e-9 and not disjoint(poly,other):
                overlap.append((colour,material,z,poly[0],other[0]))
    assert not overlap,overlap
    assert min(margin)>0
    return dict(addedFaces=diff.total(),unchangedFaces=len(before),outsideMural=266,
                offsetMm=[round(min(depth)*1000,3),round(max(depth)*1000,3)],
                marginMm=round(min(margin)*1000,3),coplanarConflicts=len(overlap),
                finishes=Counter(k[0] for k in diff.elements()))


def geometry_report(read, revisions, previous):
    old, new = [read(tag + '-geometry') for tag in BOTH]
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'),b.pop('revision')] == pair
        assert dict(a,details=None) == dict(previous['after'] if world == 'melbourne' else previous['unchanged'][world], details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a,b = old.pop(WORLD),new.pop(WORLD)
    one,two = a.pop('details'),b.pop('details')
    changed, = [[x,y] for x,y in zip(one,two,strict=True) if x != y]
    assert all(x[0]=='spokeline-cues' for x in changed)
    assert [(x[1],x[3]) for x in changed] == [(376,2649),(425,2948)]
    assert a == dict(b,faces=a['faces'],data=a['data']) and b['faces'] - a['faces'] == 49
    vertices = dict(mesh=[x[3] for x in changed],sector=[sum(x[3] for x in rows) for rows in (one,two)])
    return dict(unchanged=old,changedMesh=[x[:3] for x in changed],vertices=vertices,before=a,after=b,
                totals={k:b[k]+sum(r[k] for r in new.values()) for k in ('meshes','faces','instances')})


def combat_report(read,revisions,hashes):
    # Goldspoke's 42 original open seams were closed by Spokeguard and Ferrule.
    from goldspoke_checks_masks import PAIRS
    assert read('pairs') == json.loads(json.dumps(PAIRS))
    runs=[]
    for i,tag in enumerate(BOTH):
        room, body = read(tag+'-damage'),read(tag+'-masks')
        assert room.pop('mapRevision') == body.pop('revision') == revisions[i]
        assert room.pop('serverSha256') == hashes[i]
        runs.append((room,body,read(tag+'-edges')))
    assert runs[0]==runs[1]
    room,body,edges=runs[0]
    assert room['opening']==dict(fitter=55808,signal=55808,wayfinder=55808)
    assert len(room['offsets'])==109 and room['offsets'][8]==0
    assert len(room['local'])==len(PAIRS)*8==776
    assert len(edges)==200 and len(body['floor'])==152 and len(body['results'])==472
    assert all(len(v['webgl'])==6 and len(v['canvas'])==2 for v in body['results'].values())
    centre,occluders,aims=Counter(),Counter(),Counter()
    catches={}
    for label,trace in room['local'].items():
        assert len(trace)==109
        aims.update(trace)
        group,n,side,stances=label.split('/')
        team='amber' if side=='a' else 'cyan'
        pose=body['results'][f'{group}/{n}/{team}/{stances[0]}']
        low=int(stances[1]=='C')
        visible=bool(pose['webgl'][3*low]['visible'])
        assert visible==bool(pose['canvas'][low]['visible'])
        hit=trace[8]
        if hit=='*':
            assert visible
            centre['direct']+=1
        elif hit=='.':
            centre['missVisible' if visible else 'missHidden']+=1
        else:
            assert group=='arrows' and side=='a'
            centre['intercepted']+=1
            catches[label]='a'+hit
        if label in edges:
            edge=edges[label]
            assert (edge['wall'] is not None)==(edge['mesh'] is not None)==(hit=='.')
            occluders[edge['mesh']['mesh'] if edge['mesh'] else 'clear']+=1
    assert centre==dict(direct=524,missVisible=152,missHidden=72,intercepted=28)
    assert occluders=={'clear':128,'frostwheel-apron':35,'frostwheel-ferrule':19,
                        'montreal-atelier-du-velo':14,'montreal-mounted-commuter':4}
    shots=read('crossfire')
    assert shots['before']==shots['after'] and len(catches)==28
    assert catches=={k:r['recipient'] for k,r in shots['after'].items()}
    minimum={}
    for target in ('a1','recipient'):
        pixels=[px for r in shots['after'].values() for samples in r[r[target] if target=='recipient' else target]
                for px in samples]
        assert len(pixels)==168 and min(pixels)>0
        minimum[target]=min(pixels)
    assert set(aims)==set('*.5678') and sum(aims.values())==84584
    return dict(shots=sum(room['opening'].values())+sum(aims.values()),centres=centre,
                opening=room['opening'],local=dict(intended=aims['*'],misses=aims['.'],
                intercepted={'a'+k:aims[k] for k in '5678'}),sha256=digest(room),
                workshop=dict(total=len(edges),rays=occluders,sha256=digest(edges)),
                masks=dict(sites=len(body['floor']),poses=len(body['results']),sha256=digest(body)),
                crossfire=dict(occupiedCentre=len(catches),minPixels=minimum,sha256=digest(shots['after'])))


def local(root, folders, i):
    encounters(root, folders, i)
    arrivals(root, folders, i)
    damage(root, folders, i)
    masks(root, folders, i)
    walk(root, folders, i)
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('spokeline_tour_check',url,root/(BOTH[i]+'-tour'))
    if i:
        room_clocks(root, folders)


def circuits(read, revisions, hashes):
    seats, records = [], []
    for i, tag in enumerate(BOTH):
        route = read(tag + '-return')
        assert route == read('arrivals/sealed/'+tag+'-frostwheel-returns')
        assert route.pop('revision') == revisions[i] and route.pop('serverSha256') == hashes[i]
        sample = read('arrivals/sealed/'+tag+'-frostwheel-seats')
        assert sample.pop('mapRevision') == revisions[i] and sample.pop('serverSha256') == hashes[i]
        assert sample.pop('release') == ('Presswell','Waystitch')[i]
        seats.append(sample)
        records.append(route)
    assert records[0] == records[1] and route['world'] == WORLD and route['tickRate'] == 60
    assert seats[0] == seats[1] and len(sample['eastLane']) == 4
    trips, bots, returns = route['trips'], route['bots'], sample['doorReturns']
    assert {(t['team'], t['crouch']) for t in trips} == {
        (team, low) for team in ('cyan','amber') for low in (False,True)}
    assert len(trips)==4 and len(bots)==2 and len(returns)==32
    assert all(len(t['doors'])==8 and len(t['shelterReturns'])==3 and not t['replans'] for t in returns)
    errors = [t['returnError'] for seat in returns for t in seat['doors']+seat['shelterReturns']]
    assert max(errors)<=.002 and all(not t['replans'] and t['spawnError']<=.002 for t in trips)
    protections = [m for t in sample['protections'] for m in t['matrices']]
    assert len(protections)==4 and all(m['opposingSeatsPerStart']==8 and m['lines']==m['pulses']==[0]*8
                                      for m in protections)
    turns = [r for team in bots for r in team['turns']]
    assert len(turns)==22 and all(r['plans']==1 for r in turns)
    return dict(sha256=digest([route,sample]),routes=sum(len(v['routes']) for v in trips),
                rooms=sum(len(v['rooms']) for v in trips),crossings=sum(len(v['crossings']) for v in trips),
                doorReturns=256, shelterReturns=96,maxReturnErrorM=max(errors),protectedStarts=256,
                botTurns=len(turns), maxTurnErrorM=max(t['error'] for t in turns))


def arrivals_report(read, revisions, hashes):
    result = read('arrivals/sealed/comparison')
    for i, tag in enumerate(BOTH):
        row = result['publications'][i]
        assert row['mapRevision']==revisions[i] and row['serverSha256']==hashes[i]
        assert result['fingerprints']==read('arrivals/sealed/'+tag+'-frostwheel')['fingerprints']
    assert result['paths']==32 and result['samples']==20441
    assert result['beforeEntry']==128 and result['stoppedDelayTicks']=={'0':128}
    assert not result['oneTickWindows'] and not result['changedWhenHeld']
    return fields(result,'paths','samples','fingerprints','arrivalFirsts','splitWindows','beforeEntry',
                  'patrolLegs','oneTickOpenings','stoppedDelayTicks')


def story(read):
    old, new = [read(tag+'-tour/spokeline') for tag in BOTH]
    assert [row['width'] for row in old]==[320,1120]
    visits = []
    for a,b in zip(old,new,strict=True):
        keys = 'width','height','touchEmulation','errors'
        assert fields(a,*keys)==fields(b,*keys) and not b['errors']
        transcript = lambda x:[fields(v,'step','camera') for v in x['visits']]
        assert transcript(a)==transcript(b) and len(b['visits'])==60
        edits={v['step'] for u,v in zip(a['visits'],b['visits']) if u['text']!=v['text']}
        assert edits=={'carry','crewLast','rear','wrongRear'}
        visits.append(dict(width=b['width'],steps=60,transcript=digest(transcript(b)),changed=sorted(edits)))
    return visits


def local_report(root, read, revisions, hashes, prior, folders):
    combat = combat_report(read,revisions,hashes)
    assert combat['shots']==252008
    views = read('frost-sight')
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
                                          'restoredLegacyYerevanCheckpoint', 'resumedFromJournal', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Market aisle','Workshop lane','Repair stand','Delivery yard']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('market-stoops', 'rescue-steps'):
            rows = read(tag + '-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            key = 'stoops' if stop == 'market-stoops' else 'steps'
            stable = [fields(r, 'width', 'touch', key, 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    controls['story'] = story(read)
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 112 and len(moving) == 16 and not any(v['contacts'] for v in fixed)
    assert tools.pursuit(moving)['pursuitContacts'] == 0
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, controls=controls, encounters=live, mural=mural(read,revisions),
                clocks=clock_report(read, folders, hashes, revisions),
                arrivals=arrivals_report(read,revisions,hashes), movingSight=views,
                circuits=circuits(read, revisions, hashes), combat=combat, visits=tools.summarise(fixed),
                pursuits=tools.pursuit(moving), openings=prior['races']['Frostwheel'])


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
                  assemblies=dict(zip(BOTH, hashes)), frostwheel=local_report(root, read, revisions[WORLD], hashes, prior, folders),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['frostwheel']['visits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
