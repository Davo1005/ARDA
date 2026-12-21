"""Compare Shutter and Bowline across all sectors with Spindle Quay controls."""
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import math
import sys
import subprocess
from unittest.mock import patch

import brineglass_checks
import starboard_checks as quay
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls
from waxmark_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH

BASELINE = suite.ARCHIVE / 'shutter/checks/regression.json'
WORLD = 'cape-town'
SCRIPTS = {
    'assets/worlds/cape-town/selvedge.js':'5d0363fb23b4fbe6369cc03ce039e801de5e82fba4ae859ced99c2a535db553a',
    'frontline-tour.js':'06a67041acc3485e79291d353e8aa5057c0dca62e2a97004791b207cab3001ae',
    'yard.css':'71c908794fa44c68e44ccfb123f6e7edabef7b6986934d0eb11cc1ec2d259dfc',
    'client.js':'adbeb8afdca4d2b8bc0af459ba4897681fc444b7de19444b5d50ceff690688ef',
}
PLATES = {
    'assets/sector-atlas/14-crew-now.webp':'c7a8131a92a669273da252cc7485b348ff15c85e9402835bb8d61fd7a911c43a',
}
GEOMETRY = brineglass_checks.GEOMETRY.replace('harbor', WORLD)
CAMERAS = """async world => {
  const {crewView,frontlineStops}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await (await fetch('/api/arena?world='+world)).json();
  await view.setArena(map);
  // The panorama can finish decoding after setArena. Compare the same final sky in each pair.
  const start=performance.now();
  while(!view.skyline && performance.now()-start<12000)
    await new Promise(resolve=>requestAnimationFrame(resolve));
  if(!view.skyline) throw Error('Missing Spindle Quay skyline');
  const crew=crewView(world,view.scene),water=frontlineStops(world,view.scene)[2],patches=crew.alternate;
  const poses={crew,water,patches,lowCrew:crew,lowWater:water,lowPatches:patches};
  for(const [i,u] of [.056,.228,.394].entries()){
    for(const side of [-1,1]){
      const name=(side<0?'south':'north')+(i+1), yaw=side<0?0:Math.PI;
      const pose={name,x:-5+2.75*u,z:-17+2.95*side,yaw};
      poses[name]=pose;
      if(i===1)poses[side<0?'lowSouth2':'lowNorth2']=pose;
    }
  }
  const result={revision:map.mapRevision};
  for(const [id,pose] of Object.entries(poses)){
    const {name,x,z,yaw}=pose;
    const walker=new SoloCamera(map,pose);
    walker.setKey('KeyW',true);
    const ticks=id.toLowerCase().includes('water')?29:17;
    for(let i=0;i<ticks;i++)walker.step(1/60);
    const distance=Math.hypot(walker.x-x,walker.z-z);
    if(Math.abs(distance-.1*ticks)>1e-6)throw Error('blocked '+name+' '+distance);
    result[id]={name,x,y:new SoloCamera(map,pose).y,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
  }
  return result;
}"""
POSES = ('crew','water','patches','lowCrew','lowWater','lowPatches',
         'south1','south2','south3','north1','north2','north3','lowSouth2','lowNorth2')
RECHECK = ('crew','water','patches','lowCrew','south2','north2')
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
            write(root / (tag + '-sacks.json'), page.evaluate(MESH, WORLD))
            scene = page.evaluate(CAMERAS, WORLD)
            for key in poses:
                pose = scene[key]
                if key in ('crew','water','patches'):
                    assert pose['name'] == {'crew':'Twin sails', 'water':'Water point', 'patches':'Sail patches'}[key]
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


def explore(root, package, i):
    actor_capture(root, package, i)
    alpha(root, package, i)
    for repeat in ('rep1', 'rep2'):
        directory = root / repeat
        directory.mkdir(exist_ok=True)
        actor_capture(directory, package, i, RECHECK)


def local(root, folders, i):
    tag, package = BOTH[i], folders[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    assert (bot.parent / 'PrismYard.Server.dll').read_bytes() == (package / 'PrismYard.Server.dll').read_bytes()

    def encounters():
        tools.invoke('dotnet', bot, '--spindle-encounters', package, root / (tag + '-rooms.json'))
        if i:
            tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    def routes():
        name = ('Shutter', 'Bowline')[i]
        data = root / 'arrivals'
        tools.invoke(sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py',
                     tag, package, data, name, '--world', 'spindle')
        replay = data / ('bin-' + tag) / 'BotNavigationChecks.dll'
        tools.invoke('dotnet', replay, '--spindle-water', package, data / 'sealed' / (tag + '-spindle-water.json'))
        for key in ('shoulder', 'doors'):
            tools.invoke('dotnet', replay, '--spindle-' + key, package, data / 'sealed' / tag, name)

    with tools.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=3) as pool:
        rooms = pool.submit(encounters)
        arrivals = pool.submit(routes)
        shots = pool.submit(quay.shots, root, package, tag)
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome',
                  '--evidence', root / (tag + '-walk'))
        tools.run('ferry_banks_check', url, root / (tag + '-panels'), '--world', WORLD)
        for task in (rooms, arrivals, shots):
            task.result()


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(list(PLATES) + [k + ext for k in SCRIPTS for ext in ('', '.br', '.gz')])
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('14-'))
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
                story=story(folders), preview=recertify(folders[1]),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'kestrel-cableway' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(604, 1460), (676, 1868)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 72
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def sack_report(read, revisions):
    rows = [read(tag + '-sacks') for tag in BOTH]
    assert [r['revision'] for r in rows] == revisions
    a, b = rows
    assert a['instance'] == b['instance'] == dict(mesh='frontline-salvage', position=[-5,0,-17],
        rotationY=0, scale=[2.75,1.85,1.4])

    def faces(mesh):
        scale = a['instance']['scale']
        vertices = [tuple(round(x*m,6) for x,m in zip(v,scale,strict=True)) for v in mesh['vertices']]
        return Counter((f['material'], tuple(vertices[i] for i in f['indices'])) for f in mesh['faces'])

    old, new = faces(a['mesh']), faces(b['mesh'])
    dropped = old - new
    moved = Counter()
    for material, points in dropped.elements():
        assert material in {'svHem', 'svCotton', 'svCanvas', 'svThread'}
        assert all(abs(z) in (.531,.533,.537,.538) for x,y,z in points)
        moved[(material, tuple((x,y,round(z+(.015 if z>0 else -.015),6)) for x,y,z in points))] += 1
    assert sum(dropped.values()) == 150 and not moved - (new - old)
    extra = new - old - moved
    for sign in (-1,1):
        for centre in (.154,.627,1.0835):
            def group(source):
                return [(material,points) for material,points in source.elements()
                        if all(abs(x-centre) <= .19101 and sign*z > 0 for x,y,z in points)]
            patch, sleeve = group(moved), group(extra)
            assert len(patch) == 25 and len(sleeve) == 12
            assert Counter(m for m,p in sleeve) == {
                'svSlate':2,'svHem':2,'svRope':4,'svThread':2,'flRubber':2}
            assert all(.498 <= abs(z) <= .560 for m,p in sleeve for x,y,z in p)
    assert sum(extra.values()) == 72
    steel = [abs(z) for material,p in (old & new).elements() if material=='flSteel'
             for x,y,z in p if -.05<x<1.29 and 1.14<y<1.58]
    assert max(steel) == .5397
    return dict(placement=a['instance'], retained=sum((old & new).values()), moved=sum(moved.values()),
                depthChangeMm=15, added=sum(extra.values()), steelDepth=max(steel), insetDepth=.546,
                insetClearanceMm=round(1000*(.546-max(steel)),2), addedSha256=digest(sorted(extra.elements())))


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
    ticks = 29 if route.lower().endswith('water') else 17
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
        assert empty and occupied
        outside = occupied - empty
        edge = occupied & first
        coverage, exceptions = {}, []
        if mode == 'WebGL':
            before, after = [(root / f'{tag}-{key}.alpha').read_bytes() for tag in BOTH]
            assert before == after and sha256(after).hexdigest() == b['masks'][0]['visibleHash']
            coverage = dict(sorted(Counter(after[i] for i in edge).items()))
            assert set(coverage) <= {64, 128, 191}
            if outside:
                # Covered and uncovered subsamples can yield identical empty colours.
                expected = {('crew',2):(337,173,191), ('lowSouth2',1):(280,55,128)}
                x0,y0,value = expected[(route,zoom)]
                i, = outside
                assert i == x0+480*y0 and after[i] == value and i in edge
                assert any(i+p not in first for p in (-481,-480,-479,-1,1,479,480,481))
                assert any(i+p in empty for p in (-481,-480,-479,-1,1,479,480,481))
                exceptions.append(dict(x=x0, y=y0, alpha=value,
                                       rgba=[list(q[i*4:i*4+4]) for q in raw]))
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
    preview = root / 'preview'
    carried, optical = [], {}
    if (preview / 'after-views.json').is_file():
        for pose in POSES:
            for zoom in (1,2):
                for ext in ('.json','.alpha'):
                    name = f'after-{pose}-{zoom}{ext}'
                    assert (preview / name).read_bytes() == (root / name).read_bytes()
                    carried.append(name)
        earlier = read('preview/after-views')
        final = read('after-views')
        def unchanged(rows):
            return {**rows, WORLD:{**rows[WORLD], 'crew':{**rows[WORLD]['crew'],
                    'hashes':rows[WORLD]['crew']['hashes'][:1]}}}
        assert unchanged(earlier) == unchanged(final)
        pair = [row[WORLD]['crew']['hashes'][1] for row in (earlier,final)]
        assert pair[0] != pair[1]
        optical = dict(pose='Twin sails', zoom=2, rgba=pair, unchanged=143)
    return dict(matchedPreviewFiles=len(carried), previewZoom=optical, actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, repeat=repeat,
                **extra)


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
    const story=world==="cape-town"?mod.fieldStory(world,crew,cover,machine):null;
    rows[world]={crew,machine,cover,story};
  }
}
process.stdout.write(JSON.stringify(Object.values(output)));
"""


def story(folders):
    rows = json.loads(subprocess.check_output(['node','--input-type=module','-e',TOUR,*folders]))
    assert len(rows[0]) == len(rows[1]) == 24
    a, b = (m[WORLD] for m in rows)
    assert b['crew'].pop('lowPanel') is False
    assert b['crew']['name'] == 'Twin sails'
    views = b['story']['views']
    assert views[0].pop('lowPanel') is False and views[0]['name'] == 'Twin sails'
    assert rows[0] == rows[1]
    return dict(crewLowPanel=False, openingLowPanel=False, views=len(views), common=digest(rows[0]))


def recertify(final):
    """If the first preview is present, prove the server and art were carried over."""
    pilot = final.parent / 'bowline-live'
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
    def active(blob):
        return [q for row in blob.splitlines() if (q:=row.strip()) and not q.startswith(b'//')]
    extra = b'if(world==="cape-town")stop.lowPanel=false;'
    assert active(last).count(extra)==1 and [r for r in active(last) if r!=extra]==active(first)
    return dict(files=len(a), before=digest(a), after=digest(b), delta=delta)


def water_routes(read, revisions, hashes):
    def pair(name):
        rows = [read(f'arrivals/sealed/{tag}-spindle-{name}') for tag in BOTH]
        assert [r.pop('mapRevision') for r in rows] == revisions
        assert [r.pop('serverSha256') for r in rows] == hashes
        if name != 'water':
            assert [r.pop('release') for r in rows] == ['Shutter', 'Bowline']
            assert all(r['world'] == WORLD for r in rows)
        assert rows[0] == rows[1] and rows[0]['tickRate'] == 60
        return rows[0]

    circuits = pair('water')['results']
    assert {(r['team'],r['slot']) for r in circuits} == {(t,n) for t in ('amber','cyan') for n in range(1,9)}
    stops = ['Water point', 'Twin sails', 'Harbour receiver', 'Dock carrier',
             'Harbour receiver', 'Twin sails', 'Water point', 'Start']
    assert all([leg['name'] for leg in r['legs']] == stops for r in circuits)
    legs = [leg for r in circuits for leg in r['legs']]
    assert all(leg['plans'] == 1 and leg['error'] < .33 for leg in legs)
    controls = {}
    for key, count, samples in [('shoulder',8,7044), ('doors',6,4849)]:
        for suffix in ('','-held'):
            name = key + suffix
            rows = pair(name)['assignments']
            assert len(rows) == count and sum(len(r['samples']) for r in rows) == samples
            controls[name] = dict(assignments=count, samples=samples, firstSight=[r['first'] for r in rows],
                                  sha256=digest(rows))
    return dict(starts=len(circuits), stops=stops, botLegs=len(legs), maxErrorM=max(leg['error'] for leg in legs),
                sha256=digest(circuits), controls=controls, samples=sum(r['samples'] for r in controls.values()))


def arrivals(read, revisions, hashes):
    data = read('arrivals/sealed/comparison')
    assert [r['mapRevision'] for r in data['publications']] == revisions
    assert [r['serverSha256'] for r in data['publications']] == hashes
    assert data['samples'] == 32007 and data['paths'] == 32 and data['tickRate'] == 60
    assert data['arrivalFirsts']['races'] == data['beforeEntry'] == 128
    assert data['patrolLegs'] == {'cyan': 35, 'amber': 35}
    assert data['windowCounts'] == {'1':22,'2':104,'3':2}
    return fields(data, 'samples', 'paths', 'tickRate', 'arrivalFirsts', 'fingerprints',
                  'splitWindows','windowCounts','oneTickOpenings','beforeEntry','patrolLegs')


def panels(read, revisions):
    result = {}
    for name, role in [('sail-patches','Crew'), ('crane-sling','Machine')]:
        pair = [read(tag + '-panels/' + name) for tag in BOTH]
        result[name] = []
        for a,b in zip(*pair,strict=True):
            assert [a.pop('revision'), b.pop('revision')] == revisions
            origins, steps = [], []
            for i, row in enumerate((a,b)):
                origin = row.pop('restoredMagnified' + role)
                moved = row.pop('restoredMoved' + role)
                origins.append(origin)
                assert origin['zoom'] and origin['crouch'] == (role == 'Machine' or i == 0)
                assert moved['yaw'] == origin['yaw'] and not moved['zoom'] and not moved['crouch']
                dx, dz = moved['x'] - origin['x'], moved['z'] - origin['z']
                assert abs(dx*math.cos(moved['yaw']) - dz*math.sin(moved['yaw'])) < 1e-8
                steps.append(round(dx*math.sin(moved['yaw']) + dz*math.cos(moved['yaw']),6))
                assert steps[-1] > .18
            assert dict(origins[0],crouch=None) == dict(origins[1],crouch=None)
            assert a == b and b['world'] == WORLD and not b['pageErrors']
            assert b['scenicReturn'] and b['directOutpostReturn'] and b['directTourExit']
            if b['width'] == 320:
                assert [x['zoom'] for x in b['phoneFrames']] == [1,2]
                assert all(x['size'] == [288,175] for x in b['phoneFrames'])
            result[name].append(dict(**fields(b, 'width','touch','travel','viewpoint','postcard'),
                                     inputMetres=steps, closeups=origins))
        assert [r['width'] for r in result[name]] == [320,1120]
    return result


def local_report(read, revisions, hashes, native):
    moving = read('sight')
    assert [moving['priorRevision'], moving['revision']] == revisions and moving['serverSha256'] == hashes[1]
    assert moving['samples'] == 92160 and moving['unchangedVisible'] == 15936
    assert not any(moving[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert moving['unchangedVisible'] == sum(v['visible'] for v in native['sight'].values())
    for tag in BOTH:
        assert read(tag + '-spindle') == read('arrivals/sealed/' + tag + '-spindle-returns')
    shots = quay.opening_shots(read, revisions, hashes)
    circuits = dict(fields(native['native'], 'protectedStarts', 'routes', 'roomEntries', 'doorReturns',
                           'maxDoorErrorM', 'sight', 'botLegs', 'turnErrorM', 'crossingSamples', 'loftSamples'),
                    shots=shots['acceptedShots'], damagingShots=shots['damagingShots'])
    return dict(circuits=circuits, movingSight=moving, arrivals=arrivals(read,revisions,hashes),
                encounters=quay.encounters(read,revisions,hashes), water=water_routes(read,revisions,hashes),
                shots=shots, sacks=sack_report(read,revisions), controls=quay.walk(read), panels=panels(read,revisions))


def browser(root, folders, i):
    view.browser(root, folders, i)
    if not i:
        initial = json.loads((root / 'before-views.json').read_bytes())
        if digest(initial) != json.loads(BASELINE.read_bytes())['stations']['afterSha256']:
            with tools.serve(folders[i], root, 7296) as url:
                for name in ('before-repeat','before-repeat2'):
                    tools.run('detent_checks', 'capture', url, root / (name + '-views.json'))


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
                  assemblies=dict(zip(BOTH, hashes)), spindle=local_report(read, revisions[WORLD], hashes, result["quay"]),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['spindle']['circuits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
