"""Check Sunplume against Detent on isolated, published servers."""
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
from sys import argv
from playwright.sync_api import sync_playwright
from detent_checks import RIVALS, DEPTH, clocks
from pinion_regression import market_lane
from frontline_render_check import OPEN, write
from moonwake_regression import SUITES, fields, digest
from drawell_regression import package

WORLD = 'gyumri'
HERE = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
ARCHIVE = HERE/'rekindle'

# Both shoulders of gate-south. Preserve native positions and headings. For
# the return view, look from the same moving pose toward the second player.
GATE = DEPTH.replace('yaw:1.31', 'yaw:config.heading').replace(
    'walkAmount:.68,walkPhase:.81', 'walkAmount:config.amount,walkPhase:config.phase')
STRIDE = """samples=>{
 const gait=new GateMotion();
 return samples.map(([i,x,y,z])=>{
   const time=4500 + i*1000/60;
   if(i%3===0) gait.observe({id:'target',spawnSequence:1,x,y,z,yaw:0,grounded:true,crouching:false,isMoving:i>0},time);
   const pose=gait.sample(time);
   return [pose.walkAmount,pose.walkPhase];
 });
}"""


def gate(url, prefix, output):
    def read(name):
        return json.loads(gzip.decompress(Path(str(prefix)+'-east-'+name+'.json.gz').read_bytes()))
    tracks, headings = read('tracks'), read('yaw')
    assert tracks['mapRevision'] == headings['mapRevision']
    samples = {p['id']: p['samples'] for p in tracks['paths'] if p['mode']=='auto'}
    yaws = {p['id']: p['yaw'] for p in headings['paths'] if p['mode']=='auto'}
    results = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        stage = page.evaluate("""async () => {
          window.cornerEye=(await import('/movement-stance.js')).eyeHeight;
          window.GateMotion=(await import('/rival-motion.js')).RivalMotion;
          const map=await (await fetch('/api/arena?world=gyumri')).json();
          await view.setArena(map);
          const anchors=[[-19.9,-20.8],[12.7,-20.8]].map(([x,z])=>{
             const clearance=Math.min(...map.blocks.map(b=>Math.max(
                Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)));
             const y=view.floorAt.heightAt(x,z);
             if(clearance<=.45||Math.abs(y)>.05)throw Error([x,z,y,clearance]);
             return {x,y,z,clearance,floor:view.floorAt(x,z)};
          });
          const signs=view.scene.meshes.filter(m=>['thread-ramp','thread-yard'].includes(m.id))
                      .map(m=>({id:m.id,faces:m.faces.length}));
          return {revision:map.mapRevision,anchors,signs};
        }""")
        assert stage['revision'] == tracks['mapRevision']
        for seat, ticks in [('c1', [370,375,380,385,*range(388,397),400,430]),
                            ('c2', [460,465,470,475,480,485,*range(487,495),500])]:
            for mark, watcher in zip('AB', stage['anchors'], strict=True):
                key = seat+'-'+mark
                trajectory = samples[key]
                gait = page.evaluate(STRIDE, trajectory)
                assert max(gait[t][0] for t in ticks) > .80
                for tick in ticks:
                    t, x, y, z = trajectory[tick][:4]
                    assert t == tick and y == 0
                    mover = dict(x=x,y=y,z=z)
                    anchor = fields(watcher, 'x','y','z')
                    for reverse in [False, True]:
                        eye, rival = (mover,anchor) if reverse else (anchor,mover)
                        yaw = math.atan2(rival['x']-eye['x'],rival['z']-eye['z'])
                        amount, phase = [0,0] if reverse else gait[tick]
                        cfg = dict(camera=dict(**eye,id='observer',yaw=yaw),
                                   targets=[dict(**rival,crouching=c) for c in (False,True)],
                                   targetTeam='amber' if reverse else 'cyan', model='fitter', slot=19,
                                   heading=yaw+math.pi if reverse else yaws[key][tick], amount=amount, phase=phase)
                        masks = page.evaluate(GATE, cfg)['samples']
                        results.append(dict(key=key,tick=tick,reverse=reverse,cfg=cfg,masks=masks))
        write(output,dict(**stage,results=results))
    print('Gate poses',len(results),'from',stage['revision'][:10],stage['signs'])


def fire(url, output):
    import rekindle_fire_check as kiln
    # The tile keeps the kiln lit. Compare the same two original camera
    # positions while retaining the previous exact count and restoration tests.
    kiln.SETUP = kiln.SETUP.replace('p.kiln==="fired"', 'p.kiln==="fired"&&!p.glaze')
    output.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as chrome:
        report = kiln.compare(chrome,url,output)
    write(output/'fire.json', report)
    print('Kiln pairs', len(report['samples']), report['revision'][:12])


def verify_gate(read):
    a, b = [read(e+'-gate') for e in ['before','after']]
    assert not a['signs'] and {m['id'] for m in b['signs']} == {'thread-yard', 'thread-ramp'}
    assert a['anchors'] == b['anchors'] and a['results'] == b['results']
    masks = [s for r in b['results'] for s in r['masks']]
    assert len(masks) == 720 and all(s['visibleHash'] and s['fullHash'] for s in masks)
    hidden = sum(s['visible'] == 0 for s in masks)
    full = sum(s['visible'] == s['silhouette'] for s in masks)
    return dict(anchors=b['anchors'], signs=b['signs'], orientations=len(b['results']),
                masks=len(masks), hidden=hidden, full=full, partial=len(masks)-hidden-full,
                ticks={k:[r['tick'] for r in b['results'] if r['key']==k and not r['reverse']]
                       for k in sorted(set(r['key'] for r in b['results']))}, sha256=digest(b['results']))


def verify_kiln(root, read, info):
    fire = [read(e+'-fire/fire') for e in info]
    assert [v['revision'] for v in fire] == [p['revision'] for p in info.values()]
    assert fire[0]['samples'] == fire[1]['samples'] and fire[0]['geometry'] == fire[1]['geometry']
    assert len(fire[1]['samples']) == 8
    pictures = {}
    for pair in fire[1]['samples']:
        assert pair['changed'] >= 20
        for name in pair['files']:
            checksums = {hashlib.sha256((root/(e+'-fire')/name).read_bytes()).hexdigest() for e in info}
            assert len(checksums) == 1
            pictures[name] = checksums.pop()
    assert len(pictures) == 16
    controls = []
    for a,b in zip(*(read(e+'-story/rekindle') for e in info), strict=True):
        assert a['width'] == b['width'] and not a['errors'] and not b['errors']
        height = []
        for x,y in zip(a['visits'], b['visits'], strict=True):
            assert fields(x,'step','stage','camera','text') == fields(y,'step','stage','camera','text')
            if x['sceneHeight'] != y['sceneHeight']:
                assert x['step']=='lit' and y['sceneHeight']>=120
                height.append([x['sceneHeight'], y['sceneHeight']])
        assert len(b['visits']) == 27
        controls.append(dict(width=b['width'], visits=len(b['visits']), litHeightChanges=height,
                             choicesSha256=digest([fields(v,'step','stage','camera','text') for v in b['visits']])))
    assert len(controls) == 2
    for name in ['drying-yard','cold-kilns']:
        for e in info:
            panels=read(e+'-panels/'+name)
            assert len(panels) == 2 and {v['width'] for v in panels} == {320,1120}
            assert all(v['revision']==info[e]['revision'] and v['muted'] and v['scenicReturn'] and
                       v['directOutpostReturn'] and v['directTourExit'] and not v['pageErrors'] for v in panels)
    return dict(controls=controls, fireGeometry=fire[1]['geometry'], framesSha256=digest(pictures),
                samples=[fields(v,'camera','zoom','mode','changed','bounds') for v in fire[1]['samples']],
                checkedReturns=['Cold kilns','Drying yard'])


def routes(root, read, info):
    pair = read('native/sealed/comparison')
    assert pair['chartFrames'] == 59987
    assert len(pair['pairedChoices']) == 4 and all(sum(r['winners'].values()) == 128 for r in pair['pairedChoices'].values())
    turns, walks, rooms = [], [], {}
    for i,e in enumerate(info):
        data = info[e]
        assert pair['publications'][i]['mapRevision'] == data['revision'] == read(e+'-gate')['revision']
        assert pair['publications'][i]['serverSha256'] == data['serverSha256']
        a, b = read(e+'-turns'), read(e+'-approaches')
        assert a['revision'] == b['mapRevision'] == data['revision']
        assert a['serverSha256'] == b['serverSha256'] == data['serverSha256']
        report = 'before-paired' if e=='before' else 'after-coalclay'
        assert b['raceSha256'] == hashlib.sha256((root/(report+'.json')).read_bytes()).hexdigest()
        turns.append(fields(a, 'originalScripted','adjustedScripted','trials','corner'))
        walks.append(fields(b, 'trips','steering'))
        live = read(e+'-rooms')
        assert live['serverSha256'] == data['serverSha256'] and len(live['observations']) == 4
        rooms[e] = []
        for row in live['observations']:
            assert row['MapRevision'] == data['revision'] and row['snapshots'] and row['elapsedSeconds'] >= 90
            assert row['deviceUsers'] >= 1 and row['botToBotImpacts'] > 0
            rooms[e].append(fields(row,'mode','sample','deviceUsers','botToBotImpacts','snapshots','elapsedSeconds',
                                   'firstObservedSeconds'))
    assert walks[0] == walks[1] and len(walks[0]['trips'])==32 and len(walks[0]['steering'])==10
    assert turns[0] == turns[1] and len(turns[0]['trials'])==12
    assert len(turns[0]['originalScripted']['replans'])==1 and not turns[0]['adjustedScripted']['replans']
    return dict(**fields(pair,'equalityHashes','chartFrames','patrolLegs','signedPhysical','pairedChoices'),
                rooms=rooms, turns=fields(turns[0],'originalScripted','adjustedScripted','corner'),
                trials=12, approaches=32, steering=10, turnSha256=digest(turns[0]), approachSha256=digest(walks[0]))


def stations(read, nav):
    a, b = (read(e+'-views') for e in nav)
    assert set(a) == set(b) == set(nav['after']) == set(nav['before']) and len(a) == 24
    assert {k for k in a if a[k]['revision'] != b[k]['revision']} == {WORLD}
    for e, views in zip(nav, [a, b]):
        assert all(row['revision'] == nav[e][key]['geometryRevision'] for key, row in views.items())
    hashes = {}
    for world, prior in a.items():
        final = b[world]
        same = fields(final, 'crew', 'cover', 'machine', 'actor', 'rigs', 'color')
        assert fields(prior, *same) == same, world
        for name in ('crew', 'cover', 'machine'):
            stop = final[name]
            assert stop['clearance'] > .45 and stop['moved'] >= .75 and len(stop['hashes']) == 2
        for rig, choice in zip(final['rigs'], RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6
            assert {(s['tier'],s['crouching']) for s in rig['samples']} == {
                (tier,low) for tier in [0,.5,1] for low in [False,True]}
            for s in rig['samples']:
                assert 0 < s['visible'] <= s['silhouette'] and len(s['visibleHash']) == len(s['fullHash']) == 64
        frames = final['color']['frames']
        assert set(frames) == {'WebGL','Canvas'}
        assert all(len(set(v)) == len(v) == 2 for v in frames.values())
        hashes[world] = digest(same)
    return dict(places=len(a)*3, unchangedRgba=len(a)*6, resolution=[800,450],
                maskResolution=[480,270], rigs=RIVALS, actorMasks=len(a)*len(RIVALS)*6,
                referenceMasks=len(a)*len(RIVALS)*6, naturalFramesPerRenderer=len(a)*2,
                naturalWithRivalPerRenderer=len(a), sha256PerWorld=hashes)


def performance(root, output, read, info):
    proof = json.loads((ARCHIVE/'performance.json').read_bytes())
    tape = HERE/'sunplume/checks/gyumri.json.gz'
    replay, timing = read('replay'), read('inspection')
    capture = replay['tape']
    assert capture['sha256'] == proof['tape']['sha256'] == hashlib.sha256(gzip.decompress(tape.read_bytes())).hexdigest()
    assert capture['frames'] == 143 and capture['botSeats'] == 15 and capture['world'] == WORLD
    assert capture['framebuffer'] == [800,450] and replay['layoutMatches']
    pixels = replay['beforeAfterPixels']['high']
    assert pixels['actorIdsMatchEveryFrame']
    for field in ['staticAlphaMismatch', 'actorDepthMaskMismatch', 'actorUncoveredMaskMismatch']:
        assert pixels[field] == 0
    assert len(timing['blocks']) == 12 and len({r['stop'] for r in timing['blocks']}) == 6
    for e, pub in info.items():
        r = replay['editions'][e]
        assert r['dllSha256'] == pub['serverSha256']
        assert timing[e] == r['mapRevision'] == pub['revision']
        assert r['layoutSha256'] == proof['editions']['before']['layoutSha256']
        assert len(r['tiers']['high']['rounds']) == 3
        assert timing['stats'][e+'Ms']['samples'] == 288
    output.mkdir(parents=True, exist_ok=True)
    write(output/'replay.json', replay)
    write(output/'inspection.json', timing)


def main(root, before, after, output):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    sight = read('sight')
    info = {}
    for edition, folder in [('before',before), ('after',after)]:
        revisions = {r['world']:r['geometryRevision'] for r in read(edition+'-nav')['results']}
        info[edition] = dict(revision=revisions[WORLD], mapRevisionsSha256=digest(revisions),
                             rendererSha256=hashlib.sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest(),
                             serverSha256=hashlib.sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest())
    assert info['before']['rendererSha256'] == info['after']['rendererSha256']
    packages = package(before, info['before'])
    final_files = package(after, info['after'])
    assert fields(packages,'plates','layoutSha256','mapManifestSha256') == fields(
        final_files,'plates','layoutSha256','mapManifestSha256')
    assert not any(sight[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert [info[e]['revision'] for e in info] == [sight['priorRevision'], sight['revision']]
    assert sight['samples'] == 92160 and sight['serverSha256'] == info['after']['serverSha256']
    route = read('after-routes')
    assert packages['layoutSha256'] == route['layoutSha256']
    assert read('before-routes') == route and len(route['worlds']) == 24
    assert all([t['spawnSlots'] for t in w['teams']] == [8, 8] for w in route['worlds'])
    assert len(read('balance')) == 24 and all(r['baseLines'] == r['sectorLines'] for r in read('balance'))
    audio, nav, walks = {}, {}, {}
    for e, pub in info.items():
        bots = read(e+'-nav')
        assert not bots['errors'] and bots['worldCount'] == len(bots['results']) == 24
        nav[e] = {r['world']: r for r in bots['results']}
        assert set(nav[e]) == {r['world'] for r in bots['liveRooms']}
        assert sorted(r['botCount'] for r in bots['liveRooms']) == [1]*3 + [3]*27 + [15]
        assert all(r['snapshots'] for r in bots['liveRooms'])
        assert nav[e][WORLD]['geometryRevision'] == pub['revision']
        for r in nav[e].values():
            assert r['reachableCover'] and r['deckTraces'] and all(v['arrived'] for v in r['visits'])
        audio[e] = read(e+'-audio')
        assert audio[e]['defaults'] == dict(bed=False, steps=False)
        assert audio[e]['persisted'] and audio[e]['mutedMixStops'] and not audio[e]['pageErrors']
        assert audio[e]['stepsOnlyHasNoBedSources'] and not audio[e]['hiddenOnNavigation']['sources']
        assert audio[e]['waitingRoom']['roomAfterClosingExplore'] == 'silent'
        walks[e] = []
        for path in ('walk', 'portrait/walk'):
            walk = read(e+'-walk/'+path)
            assert not walk['browserErrors'] and walk['resumedFromFirstStop']
            assert walk['replayed'] and walk['reloadedCompleted'] and walk['hiddenAndReopened']
            walks[e].append(fields(walk, 'input', 'stops', 'finishClue'))
            assert walk['restoredLegacyYerevanCheckpoint'] and walk['world'] == WORLD
    assert walks['before'] == walks['after'] and all(len(x['stops']) == 3 for x in walks['after'])
    direct = read('after-direct')
    assert direct == read('before-direct')
    assert len(direct) == 24 and {v['key'] for v in direct} == set(nav['after'])
    assert all(r['restored']['world'] == r['key'] and r['clue'] for r in direct)
    pulse = read('before-nav')['pulseGeometry']
    assert pulse == read('after-nav')['pulseGeometry']
    visits = {}
    for w, a in sorted(nav['before'].items()):
        b = nav['after'][w]
        assert a['visits'] == b['visits']
        visits[w] = len(a['visits'])
    sectors = {}
    for suite in SUITES:
        report = read('after-'+suite)
        assert read('before-'+suite)['baseline'] == report['baseline']
        for e, source in zip(('before', 'after'), ('baseline', 'candidate')):
            assert report[source]['serverSha256'] == info[e]['serverSha256']
        for x, y in zip(report['baseline']['sectors'], report['candidate']['sectors'], strict=True):
            assert all(x[k] == y[k] for k in ('name', 'summary', 'sides', 'legs'))
            assert x['summary']['races'] == 128
            if x['name'] in sectors:
                assert sectors[x['name']] == x['summary']
            sectors[x['name']] = x['summary']
    assert len(sectors) == 24 and sum(visits.values()) == 2368
    for e, side in (('before','baseline'), ('after','candidate')):
        revisions = {row['mapRevision'] for suite in SUITES for row in read('after-'+suite)[side]['sectors']}
        assert revisions == {r['geometryRevision'] for r in nav[e].values()}
    paths, static, lights = read('paths'), read('static')['sectors'], read('lighting')['worlds']
    assert len(static) == len(lights) == 24
    assert {r['revision'] for r in static} == {w['geometryRevision'] for w in nav['after'].values()}
    assert all(r['differences'] == 0 for r in static)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0 for r in lights for h in r['headings'])
    atlas = {}
    for e in info:
        rows = read(e+'-atlas/glint-atlas')['runs']
        assert {r['width'] for r in rows} == {320,1120} and len(rows) == 2
        assert all(not r['issues'] and len(r['checked']) == 72 for r in rows)
        atlas[e] = {r['width']: len(r['checked']) for r in rows}
    def transcript(check):
        raw = (root / ('after-'+check+'.txt')).read_bytes()
        assert raw == (root / ('before-'+check+'.txt')).read_bytes()
        return raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
    guides = re.search(r'(\d+) walks, (\d+) stops, (\d+) matching camera frames', transcript('walks'))
    exits = re.findall(r'Passed (\d+) checkpoint', transcript('exit'))
    assert guides and exits and len(paths) == 286
    assert tuple(map(int, guides.groups())) == (22, 76, 9002) and sum(map(int, exits)) == 9780
    corners = market_lane(read, {k:dict(revision=r['yerevan']['geometryRevision']) for k,r in nav.items()})
    stops = stations(read, nav)
    tour = clocks(root, read)
    overview = dict(
        releases=info, changedMapRevisions=[WORLD],
        access=dict(worlds=len(route['worlds']), coverPositions=sum(w['coverCount'] for w in route['worlds']),
                    teams=2, seatsEach=8, coalclay=next(
            r for r in route['worlds'] if r['world'] == WORLD), identicalRoutesSha256=digest(route),
            unchangedSpawnSight=len(read('balance'))),
        bots=dict(identicalVisits=sum(visits.values()), visitsPerWorld=visits,
                  visitsSha256=digest({k: v['visits'] for k, v in nav['after'].items()}),
                  pulseGeometryChecks=len(pulse), roomCountsByBotsPerEdition={1:3, 3:27, 15:1},
                  liveRooms={e: len(read(e+'-nav')['liveRooms']) for e in info}),
        openings=dict(suites=SUITES, uniqueWorlds=len(sectors), racesInMatchingSummaries=sum(s['races'] for s in sectors.values()),
                      summariesSha256=digest(sectors)),
        files=dict(before=packages,after=final_files), stations=stops,
        coalclay=dict(sight=sight, gate=verify_gate(read), kiln=verify_kiln(root, read, info),
                      travel=routes(root, read, info)), rosevaultMarket=corners,
        retained=dict(storyReturns=len(direct), storySha256=digest(direct), directedPaths=len(paths), identicalCameraFrames=sum(p['matchingFrames'] for p in paths),
                      pathsSha256=digest(paths), walks=int(guides[1]), stops=int(guides[2]),
                      identicalGuideFrames=int(guides[3]), checkpointHeadingPairs=sum(map(int, exits)),
                      bird=tour, footpaths=walks['after'], atlas=atlas),
        staticRendererComparison=dict(frames=sum(r['frames'] for r in static),
            differences=sum(r['differences'] for r in static), floorChecks=sum(r['floorSamples'] for r in static),
            cullingAndCacheHeadings=sum(len(r['headings']) for r in lights)),
        audio=audio)
    performance(root, output, read, info)
    output.mkdir(parents=True, exist_ok=True)
    write(output/'regression.json', overview)
    print('Verified 24 worlds, 22 guided walks, all actor frames, Clockwork bird and audio settings.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please enable assertions')
    if len(argv) == 5 and argv[1] == 'gate':
        gate(argv[2], Path(argv[3]), Path(argv[4]))
    elif len(argv) == 4 and argv[1] == 'fire':
        fire(argv[2], Path(argv[3]))
    elif len(argv) == 6 and argv[1] == 'verify':
        main(*map(Path, argv[2:]))
    else:
        raise SystemExit('Expected gate URL NATIVE_PREFIX FILE or fire URL OUTPUT or verify SCRATCH BEFORE AFTER OUTPUT')
