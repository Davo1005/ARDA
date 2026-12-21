"""Compare Daypost and Brineglass on isolated servers and in the Breakwater tour."""
from base64 import b64decode
from hashlib import sha256
import json
from unittest.mock import patch

import sailframe_checks as tools
import crestmail_checks as art
import goldtrace_checks as view
import tuglight_checks as suite
from tuglight_checks import BOTH, WORLD, digest, fields, write, sync_playwright, explore as ordinary_explore


BASELINE = suite.ARCHIVE / 'daypost/checks/regression.json'
SCRIPT = 'assets/worlds/harbor/drawdown.js'
SCRIPT_HASH = '74bd8b8c7fc53594ad621e247fd3bf45611379c904be61ff75851cf1f7a3f3a9'
PLATES = {
    'assets/sector-atlas/03-crew-now.webp': '551f926d49b6275b7d05e596b954b5bf48adfaf08998349f7aebd7183a148845',
    'assets/sector-atlas/03-front-now.webp': '96f403d936d770cf2c330e376e882b8ba8d26cce429002041e134225bb556334',
}
GEOMETRY = art.GEOMETRY.replace('observatory', WORLD)
CAMERAS = """async world => {
  const {crewView,frontlineStops}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await (await fetch('/api/arena?world='+world)).json();
  await view.setArena(map);
  const result={revision:map.mapRevision};
  const poses={waterTug:crewView(world,view.scene),waterPoint:frontlineStops(world,view.scene)[0]};
  for (const [id,pose] of Object.entries(poses)) {
    const {name,x,z,yaw}=pose;
    const walker=new SoloCamera(map,pose);
    walker.setKey('KeyW',true);
    for(let i=0;i<21;i++)walker.step(1/60);
    const distance=Math.hypot(walker.x-x,walker.z-z);
    if(distance<1.3)throw Error('short approach '+name+' '+distance);
    result[id]={name,x,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
  }
  return result;
}"""


def actor_capture(root, package, i):
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(CAMERAS, WORLD)
            for key, name in [('waterTug', 'Water tug'), ('waterPoint', 'Water point')]:
                pose = scene[key]
                assert pose['name'] == name
                camera = dict(id='observer', y=0, **fields(pose, 'x', 'z', 'yaw'))
                config = dict(camera=camera, targets=[dict(**pose['actor'], crouching=c) for c in (False, True)],
                              targetTeam='cyan', model='fitter', slot=18, low=False)
                masks = page.evaluate(view.DEPTH, config)['samples']
                assert all(v['visible'] > 0 for v in masks)
                colour = page.evaluate(view.RAW, config)
                write(root / (tag + '-' + key + '.json'), dict(config=config, masks=masks, colour=colour,
                      distance=pose['distance'], revision=scene['revision']))


def explore(root, package, i):
    ordinary_explore(root, package, i)
    actor_capture(root, package, i)


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and new[SCRIPT] == SCRIPT_HASH
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(PLATES) + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('03-'))
    assert len(served) == 7
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(tools.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(tools.served(url, path)).hexdigest() == files[path]
        tools.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), file = process.argv[1]
            const source = read(file)
            if (!source.equals(z.gunzipSync(read(file + '.gz'))) ||
                !source.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            """, folders[i] / 'wwwroot' / SCRIPT)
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
        assert dict(a, details=None) == dict(previous['unchanged'][world], details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(646, 2000), (700, 2240)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 54
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def readback(read, key, revisions):
    a, b = [read(tag + '-' + key) for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    assert a['distance'] == b['distance'] and abs(a['distance'] - 2.1) < 1e-6
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), ticks=21, metres=a['distance'])
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first == last and first and occupied and occupied <= empty
        # A blended edge can include both background and actor in one pixel.
        edge = occupied & first
        assert all(any(i + j not in first for j in (-480, 480, -1, 1)) for i in edge)
        assert len(edge) == (3 if (key, mode) == ('waterPoint', 'WebGL') else 0)
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last),
                            paintPixels=len(empty), occupiedChanges=len(occupied),
                            occluded=len(empty - occupied), overlap=len(edge),
                            edgePixels=[[i % 480, i // 480] for i in sorted(edge)],
                            outside=len(occupied - empty), hashes=hashes)
    return result


def stations(read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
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
    assert [c['pose'] for c in changed] == ['harbor/crew/0']
    extra = {key: readback(read, key, revisions[WORLD]) for key in ('waterTug', 'waterPoint')}
    assert fields(extra['waterTug']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=143,
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, **extra)


def explore_report(read, revisions):
    before, after = [read(tag + '-explore') for tag in BOTH]
    paths = []
    for a, b in zip(before, after, strict=True):
        assert [a.pop('revision'), b.pop('revision')] == revisions
        first, second = a.pop('records'), b.pop('records')
        assert a == b and len(first) == 30
        changes = []
        for x, y in zip(first, second, strict=True):
            assert dict(x, rgba=None) == dict(y, rgba=None)
            if x['rgba'] != y['rgba']:
                assert (x['name'] == 'Water tug' and x['zoom'] == 1) or x['name'] == 'Battery feed'
                changes.append(fields(x, 'name', 'action', 'stage', 'zoom'))
        assert len(changes) == {360: 7, 1920: 5}[a['width']]
        for frames in (first, second):
            assert [x['zoom'] for x in frames if x['stage'] == 'water'] == [2, 1]
            assert [x['rgba'] for x in frames[:2]] == [x['rgba'] for x in frames[-4:-2]]
            assert frames[2:4] == frames[-2:]
        paths.append(dict(**a, changed=changes, beforeSha256=digest(first), afterSha256=digest(second)))
    assert [r['width'] for r in paths] == [360, 1920]
    return dict(rendererMs=1250, reducedMotion=True, matched=48, changed=12, poses=60, runs=paths)


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, BASELINE=BASELINE, explore=explore, explore_report=explore_report,
            client=client, geometry_report=geometry_report, stations=stations):
        suite.main()
