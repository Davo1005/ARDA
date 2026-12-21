"""Paired Pinroll regression across 24 worlds with Resonance barrel and firing probes."""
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

BASELINE = suite.ARCHIVE / 'waystitch/checks/regression.json'
WORLD = 'rio-de-janeiro'
GEOMETRY = base.brineglass_checks.GEOMETRY.replace('harbor', WORLD)
MESH = base.MESH.replace('cape-town', WORLD)
CAMERAS = base.CAMERAS.split('  // The panorama')[0] + """
  const {coverView,machineLog,fieldStory}=await import('/frontline-tour.js');
  const crew=crewView(world,view.scene),wall=coverView(world,view.scene),machine=machineLog(world,view.scene);
  const barrel=fieldStory(world,crew,wall,machine).views[0],radio=frontlineStops(world,view.scene)[2];
  const reverse={...barrel,z:-3.294,yaw:Math.PI};
  const positions={crew,radio,wall,machine,lane:crew.alternate,strip:machine.alternate,barrel,reverse};
  for(const side of [-1,1])for(const across of [-1,1]){
    const name=(side<0?'front':'back')+(across<0?'Left':'Right');
    positions[name]={name,x:-3.896+1.43*across,z:-6+side*2.77,yaw:Math.atan2(-1.43*across,-side*2.137)};
  }
  const result={revision:map.mapRevision};
  for(const [key,pose] of Object.entries(positions)){
    const {name,x,z,yaw}=pose;
    const walker=new SoloCamera(map,pose);
    walker.setKey('KeyW',true);
    const ticks=12;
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
  result.detail={...result.barrel,y:barrel.detailHeight};
  result.reverseDetail={...result.reverse,y:barrel.detailHeight};
  return result;
}"""
ANGLES = ('crew','radio','wall','machine','lane','strip','barrel','reverse','frontLeft',
          'frontRight','backLeft','backRight')
POSES = ANGLES + tuple('low' + key[0].upper() + key[1:] for key in ANGLES) + ('detail','reverseDetail')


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
            write(root / (tag + '-radioMesh.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in poses:
                pose = scene[key]
                if key in ('crew','wall','radio'):
                    assert pose['name'] == {'crew':'Five beats','wall':'Speaker bank','radio':'Field radio'}[key]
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
    tools.invoke('dotnet', bot, '--resonance-return', package, root / (tag + '-return.json'))
    tools.invoke('dotnet', bot, '--resonance-sight', package, root / (tag + '-rays.json'))
    tools.invoke('dotnet', bot, '--resonance-encounters', package, root / (tag + '-rooms.json'))
    if i:
        tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
        tools.invoke('dotnet', bot, '--resonance-timing', *folders, root / 'timings.json')
        tools.invoke('dotnet', bot, '--resonance-room-damage', *folders, root / 'damage.json')


def arrivals(root, folders, i):
    tag = BOTH[i]
    tools.invoke(sys.executable, '-B', tools.QA / 'ResonanceArrivals/run.py', tag, folders[i],
                 root / 'arrivals', ('Waystitch', 'Pinroll')[i],
                 '--return-control', root / (tag + '-return.json'))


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
    ticks = 12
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
        affected = ('crew','radio','lane','barrel','reverse','frontleft','frontright','backleft','backright','detail')
        assert bool(empty) == route.lower().endswith(affected)
        outside = occupied - empty
        edge = occupied & first
        coverage, exceptions = {}, []
        if mode == 'WebGL':
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
        if route in ('detail','reverseDetail'):
            assert empty and not occupied
        assert not outside
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last), paintPixels=len(empty),
                            occupiedChanges=len(occupied), occluded=len(empty - occupied), overlap=len(edge),
                            edgeAlpha=coverage, outside=len(outside), edgeSamples=exceptions, hashes=hashes)
    return result


def stations(root, read, recorded):
    with patch.multiple(base, WORLD=WORLD, POSES=POSES, readback=readback):
        result = base.stations(root, read, recorded)
    for key in ('detail2x','reverseDetail2x'):
        assert result[key]['pose']['camera']['y']==-.5
    return result


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','resonance-qa').replace('thread-sign.js','downbeat.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','downbeat.js')
                                                .replace('coil-qa','resonance-qa'))]:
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
                    'assets/worlds/rio-de-janeiro/downbeat.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


PLATE = 'assets/sector-atlas/20-crew-now.webp'
SCRIPTS = {
    'assets/worlds/rio-de-janeiro/downbeat.js': 'a00303251fca8ef16657b948b0afcea8d19e9a027e9533b7435d7dae73128dba',
    'yard.css': '9de2865b265c9321f85640b55272ac7eddd41764e5db6232bf564c6922c07ca7',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    assert {k:new[k] for k in SCRIPTS} == SCRIPTS
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and [k for k in atlas if old[k] != new[k]] == [PLATE]
    assert new[PLATE] == '3936593c8d07320679bcd3364478d11caea6db52b7eb6eaf8acc2e5a0e805a25'
    assert changes == sorted([PLATE]+[k + ext for k in SCRIPTS for ext in ('', '.br', '.gz')])
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('20-'))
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


def flattened(raw):
    mesh=raw['mesh']
    return [(f['material'],tuple(tuple(mesh['vertices'][i]) for i in f['indices'])) for f in mesh['faces']]


def drum(faces):
    def separated(x,y):
        for shape in (x,y):
            for p,q in zip(shape,shape[1:]+shape[:1]):
                def axis(v):
                    return (v[0]-p[0])*(q[1]-p[1])-(v[1]-p[1])*(q[0]-p[0])
                if max(map(axis,x))<=min(map(axis,y))+1e-11 or min(map(axis,x))>=max(map(axis,y))-1e-11:
                    return True
        return False
    sides={-1:[],1:[]}
    pins={-1:[],1:[]}
    depths,clearances=[],[]
    failures,conflicts=[],[]
    for i,(material,points) in enumerate(faces):
        sign=1 if points[0][2]>0 else -1
        first,*rest=points
        if not all(sign*((p[0]-first[0])*(q[1]-first[1])-(q[0]-first[0])*(p[1]-first[1]))>1e-12
                   for p,q in zip(rest,rest[1:])):
            failures.append((i,material))
        normalized=sorted((round(sign*(.368-x),10),round(y,10),round(sign*z,10)) for x,y,z in points)
        sides[sign].append((material,normalized))
        for x,y,z in points:
            clearances.append(min((.5-abs(x))*3,(.5-abs(z))*1.4,y*2.05,(1-y)*2.05))
            depths.append(sign*z*1.4)
        if material=='dbPeg':
            pins[sign].append((sum(x for x,y,z in normalized)/len(points),sum(y for x,y,z in normalized)/len(points)))
        if not all(abs(p[2]-first[2])<1e-10 for p in points):
            continue
        for j,(colour,other) in enumerate(faces[:i]):
            if material!=colour and all(abs(p[2]-first[2])<1e-10 for p in other) and not separated(points,other):
                conflicts.append((j,i,colour,material))
    assert not failures,failures
    assert not conflicts,conflicts
    assert min(clearances)>0 and min(depths)>.6
    assert len(sides[-1])==len(sides[1])
    mismatch = [i for i,(x,y) in enumerate(zip(sides[-1],sides[1])) if x!=y]
    assert mismatch == (list(range(64,73)) if len(sides[1])==73 else []), mismatch
    assert pins[-1]==pins[1] and len(pins[1])==5
    heights = [round(y*2050,3) for x,y in sorted(pins[1])]
    assert [b>a for a,b in zip(heights,heights[1:])] == [True,False,True,False]
    return dict(facesPerSide=len(sides[1]),repositionedCrankFaces=len(mismatch),clearanceMm=round(min(clearances)*1000,3),
                depthsMm=[round(min(depths)*1000,3),round(max(depths)*1000,3)],
                pinHeightsMm=heights,coplanarConflicts=len(conflicts),reversedTriangles=len(failures))


def radio(read,revisions):
    records=[read(t+'-radioMesh') for t in BOTH]
    assert [r['revision'] for r in records]==revisions
    assert all(r['instance']==dict(mesh='frontline-salvage',position=[-5,0,-6],rotationY=0,
                scale=[3,2.05,1.4]) for r in records)
    a,b=map(flattened,records)
    assert a[:154]==b[:154] and a[-506:]==b[-506:] and len(a)==740
    before,after=drum(a[154:-506]),drum(b[154:-506])
    assert before['pinHeightsMm']==after['pinHeightsMm']
    def projection(faces, count):
        material,plate=faces[-7]
        assert material=='flAluminium' and all(p[2]==.453 for p in plate)
        edge=max(p[0] for p in plate)
        rear=faces[-506-count:-506]
        assert all(.451<p[2]<.453 for _,points in rear for p in points)
        def clearance(portion):
            return round((min(p[0] for _,pts in portion for p in pts)-edge)*3000,4)
        return dict(crank=clearance(rear),redGrip=clearance([f for f in rear if f[0]=='dbCrank']))
    before['plaqueMarginMm']=projection(a,4)
    after['plaqueMarginMm']=projection(b,9)
    assert before['plaqueMarginMm']['redGrip']<0<after['plaqueMarginMm']['crank']
    assert after['plaqueMarginMm']['redGrip']>20
    return dict(outsideBarrel=660,before=before,after=after)


def geometry_report(read, revisions, previous):
    old, new = [read(tag + '-geometry') for tag in BOTH]
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'),b.pop('revision')] == pair
        assert dict(a,details=None) == dict(previous['after'] if world == 'montreal' else previous['unchanged'][world], details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a,b = old.pop(WORLD),new.pop(WORLD)
    one,two = a.pop('details'),b.pop('details')
    changed, = [[x,y] for x,y in zip(one,two,strict=True) if x != y]
    assert all(x[0]=='frontline-salvage' for x in changed)
    assert [(x[1],x[3]) for x in changed] == [(740,2448),(806,2920)]
    assert a == dict(b,faces=a['faces'],data=a['data']) and b['faces'] - a['faces'] == 66
    vertices = dict(mesh=[x[3] for x in changed],sector=[sum(x[3] for x in rows) for rows in (one,two)])
    return dict(unchanged=old,changedMesh=[x[:3] for x in changed],vertices=vertices,before=a,after=b,
                totals={k:b[k]+sum(r[k] for r in new.values()) for k in ('meshes','faces','instances')})


def local(root, folders, i):
    encounters(root, folders, i)
    arrivals(root, folders, i)
    walk(root, folders, i)
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('downbeat_tour_check', url, root / (BOTH[i] + '-tour'))
    if i:
        room_clocks(root, folders)


def circuits(read,revisions,hashes):
    records=[]
    for i,tag in enumerate(BOTH):
        data=read(tag+'-return')
        assert data==read('arrivals/sealed/'+tag+'-resonance-returns')
        rays=read(tag+'-rays')
        for item in (data,rays):
            assert item.pop('revision') == revisions[i] and item.pop('serverSha256') == hashes[i]
            assert item['world']==WORLD and item['tickRate']==60
        records.append((data,rays))
    assert records[0]==records[1]
    trips=data['trips']
    assert {(t['team'],t['crouch']) for t in trips}=={(t,c) for t in ('cyan','amber') for c in (False,True)}
    assert all(not t['replans'] and t['spawnError']<=.002 for t in trips)
    errors=[p['returnError'] for t in trips for p in t['views']]
    assert len(errors)==24 and max(errors)<=.002
    turns=[turn for team in data['bots'] for turn in team['turns']]
    assert len(turns)==22 and all(q['plans']==1 for q in turns)
    lines=[q for t in trips for q in t['sight']]
    assert len(lines)==24 and sum(v['hitMetres'] is None for v in lines)==12
    starts=[v[k] for v in rays['motion'] for k in ('cyanToAmber','amberToCyan')]
    assert len(starts)==16 and all(v['initialExposureTicks']==0 for v in starts)
    assert len(rays['shelters'])==8 and all(v['shelter']['firstPulseContact']>0 for v in rays['shelters'])
    return dict(sha256=digest(records[0]),routes=sum(len(t['routes']) for t in trips),
                rooms=sum(len(t['rooms']) for t in trips), crossings=sum(len(t['crossings']) for t in trips),
                visits=sum(len(t['visits']) for t in trips), views=len(errors), maxReturnErrorM=max(errors),
                clear=12,blocked=12,botTurns=len(turns),maxTurnErrorM=max(v['error'] for v in turns),
                protectedStarts=len(starts), shelterWalks=[dict(team=v['team'],crouch=v['crouched'],
                **fields(v['shelter'],'walkedMetres','ticks')) for v in rays['shelters']])


def timing(read,revisions,hashes):
    data=read('timings')
    assert data['world']==WORLD and data['equal']==data['evaluated']==128
    assert [data[t]['serverSha256'] for t in BOTH]==hashes
    assert [data[t]['mapRevision'] for t in BOTH]==revisions
    assert len(data['pairs'])==2 and all(v['before']==v['after'] and not v['earlierByTicks'] for v in data['pairs'])
    for key in ('botDuels','deckControl','leadSixSeconds'):
        assert data[key]['before']==data[key]['after']
    assert data['deckArrivals']==dict(tested=32,unchanged=32,changed=[])
    return dict(contacts=data['equal'],marks=data['deckArrivals']['unchanged'],deck=data['deckControl']['after'],
                samples=digest(data['leadSixSeconds']['after']),duels=data['botDuels']['after'])


def story(read):
    results=[]
    a,b=[read(t+'-tour/downbeat') for t in BOTH]
    assert [v['width'] for v in a]==[1120,320]
    for x,y in zip(a,b,strict=True):
        assert fields(x,'width','height','touchEmulation')==fields(y,'width','height','touchEmulation')
        assert not x['errors'] and not y['errors']
        signed=lambda row:[fields(v,'step','camera','text') for v in row['visits']]
        assert len(y['visits'])==35 and signed(x)==signed(y)
        results.append(dict(width=y['width'],transcript=digest(signed(y)),steps=[v['step'] for v in y['visits']]))
    return results


def combat(read, revisions, hashes):
    data = read('damage')
    assert len(data['aims']) == 109 and data['comparison']['passed']
    assert data['comparison']['newlyDamagingSamples'] == 0
    a,b = [data[tag] for tag in BOTH]
    assert [r['serverSha256'] for r in (a,b)] == hashes
    assert [r['mapRevision'] for r in (a,b)] == revisions
    assert a['damage'] == b['damage'] and a['fixtures'] == b['fixtures']
    assert a['acceptedShots'] == b['acceptedShots'] == 129056
    assert all(q['damagingShots']==q['intendedHits'] and not q['interveningHits'] for q in b['fixtures'])
    assert [r['acceptedShots'] for r in b['fixtures']]==[55808,55808,15696,1744]
    return dict(shots=b['acceptedShots'], fixtures=b['fixtures'], newDamage=data['comparison']['newDamage'],
                damagingShots=sum(q['damagingShots'] for q in b['fixtures']), digest=digest(b['damage']))


def paths(read, revisions, hashes):
    record = read('arrivals/sealed/comparison')
    assert len(record['publications']) == 2
    for i, tag in enumerate(BOTH):
        record_i = record['publications'][i]
        assert record_i['mapRevision'] == revisions[i] and record_i['serverSha256'] == hashes[i]
        assert read('arrivals/sealed/' + tag + '-resonance-returns') == read(tag + '-return')
        assert read('arrivals/sealed/' + tag + '-resonance')['equalities'] == record['equalities']
    assert record['routeCount'] == 32 and record['samples'] == 15594
    assert record['arrivalFirsts']['races'] == 128
    shots = record['exposure']['roomShots']
    assert sum(r['accepted'] for r in shots.values()) == 7808
    return dict(**fields(record, 'routeCount','samples','arrivalFirsts','patrolLegs','equalities',
                         'scope'), roomShots=shots, acceptedShots=7808)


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
            assert steps['stops'] == ['Tiled gate','Band’s chairs','Music stand']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('radio-lane', 'centre-strip'):
            rows = read(tag + '-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            key = 'viewpoint'
            stable = [fields(r, 'width', 'touch', key, 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    controls['story'] = story(read)
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 112 and len(moving) == 16 and not any(v['contacts'] for v in fixed)
    assert [(r['team'],r['slot'],r['contacts']) for r in moving if r['contacts']] == [('amber',4,1)]
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, controls=controls, encounters=live, radio=radio(read,revisions),
                timing=timing(read,revisions,hashes),
                clocks=clock_report(read, folders, hashes, revisions),
                arrivals=paths(read, revisions, hashes), movingSight=views,
                circuits=circuits(read, revisions, hashes), combat=combat(read, revisions, hashes), visits=tools.summarise(fixed),
                pursuits=tools.pursuit(moving), openings=prior['races']['Resonance'])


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
                  assemblies=dict(zip(BOTH, hashes)), resonance=local_report(root, read, revisions[WORLD], hashes, prior, folders),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['resonance']['visits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
