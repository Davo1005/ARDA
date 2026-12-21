"""Paired 24-sector and Cinder Library checks from Rivetmark to Hemline."""
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from unittest.mock import patch

import airwave_checks as library
import brineglass_checks
from potsherd_checks import browser
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls
from waxmark_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH

BASELINE = suite.ARCHIVE / 'rivetmark/checks/regression.json'
CINDER = suite.ARCHIVE / 'stitchrail/checks/regression.json'
WORLD = 'cinder-library'
LABELS = ('Rivetmark', 'Hemline')
SCRIPTS = {
    'assets/worlds/cinder-library/bookmark.js': 'd576f93ae13ebaf53dfe4e0c490b8e068716111959b56fd2b64adcba5bbb77a3',
    'yard.css': '60e7fa17ed5a2fc98df490cb3c897eafc41b74bb4a7bf1fdbb1e9a07cce182cd',
}
PLATES = {'assets/sector-atlas/10-crew-now.webp': '69ba582f579d4bbb9b9e149d4a8ea9ceaf67b55e6bebb65a7605d4f63730f275'}
GEOMETRY = brineglass_checks.GEOMETRY.replace('harbor', WORLD)
CAMERAS = """async world => {
  const {crewView}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await (await fetch('/api/arena?world='+world)).json();
  await view.setArena(map);
  const stamp=crewView(world,view.scene), centre={...stamp,yaw:-.012};
  const poses={stamp,centre,passing:stamp,along:centre,step:{...centre,z:centre.z-.59}};
  const result={revision:map.mapRevision};
  for (const [id,pose] of Object.entries(poses)) {
    const {name,x,z,yaw}=pose;
    const heading=(id==='passing'||id==='along')?-.245:yaw;
    const walker=new SoloCamera(map,{...pose,yaw:heading});
    walker.setKey('KeyW',true);
    const ticks=id==='step'?21:16;
    for(let i=0;i<ticks;i++)walker.step(1/60);
    const distance=Math.hypot(walker.x-x,walker.z-z);
    if(Math.abs(distance-.1*ticks)>1e-6)throw Error('blocked '+name+' '+distance);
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
            for key in ('stamp', 'centre', 'step', 'passing', 'along'):
                pose = scene[key]
                assert pose['name'] == 'Binders’ stamp'
                camera = dict(id='observer', y=0, **fields(pose, 'x', 'z', 'yaw'))
                config = dict(camera=camera, targets=[dict(**pose['actor'], crouching=c) for c in (False, True)],
                              targetTeam='cyan', model='fitter', slot=18, low=False)
                for zoom in (1, 2):
                    page.evaluate('z=>{view.exploreMagnified=z===2; view.depot.stillReady=false; '
                                  'view.depot.lastView=null;view.movement.reset()}', zoom)
                    masks = page.evaluate(view.DEPTH.replace('337.5,', f'{337.5*zoom},'), config)['samples']
                    assert all(v['visible'] > 0 for v in masks)
                    colour = page.evaluate(view.RAW, config)
                    write(root / f'{tag}-{key}-{zoom}.json', dict(config=config, masks=masks, colour=colour,
                          zoom=zoom, distance=pose['distance'], revision=scene['revision']))


def local(root, folders, i):
    package, tag = folders[i], BOTH[i]
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        tools.invoke('dotnet', bot, '--cinder-return', package, root / (tag + '-return.json'))
        tools.invoke('dotnet', bot, '--cinder-encounters', package, root / (tag + '-rooms.json'))
        if i:
            tools.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')
            tools.invoke('dotnet', bot, '--cinder-room-damage', *folders, root / 'damage.json')

    with tools.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=2) as pool:
        rooms = pool.submit(encounters)
        with patch.object(library, 'LABELS', LABELS):
            arrivals = pool.submit(library.approaches, root, package, tag)
            tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome',
                      '--evidence', root / (tag + '-walk'))
            tools.run('ferry_banks_check', url, root / (tag + '-panels'), '--world', WORLD)
            rooms.result()
            arrivals.result()


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(list(PLATES) + [k + ext for k in SCRIPTS for ext in ('', '.br', '.gz')])
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('10-'))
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
        reference = previous['after'] if world == 'opal-viaduct' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(530, 1096), (554, 1192)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == 24
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})



def readback(read, route, zoom, revisions):
    a, b = [read(f'{tag}-{route}-{zoom}') for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['zoom'] == b['zoom'] == zoom
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 21 if route == 'step' else 16
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), ticks=ticks, metres=a['distance'], zoom=zoom)
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first and first == last and occupied <= empty
        assert bool(empty) == (zoom == 1 or route not in ('stamp', 'passing'))
        crosses = route in ('passing', 'along')
        if crosses and empty:
            assert 0 < len(occupied) < len(empty)
        else:
            assert occupied == empty
        # Count all eight neighbours, including diagonal joins at the shoulder.
        edge = occupied & first
        border = {n for n in edge if any(n+p not in first for p in (-481,-480,-479,-1,1,479,480,481))}
        assert border == edge and (not edge or (crosses and mode == 'WebGL'))
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last),
                            paintPixels=len(empty), occupiedChanges=len(occupied),
                            occluded=len(empty - occupied), overlap=len(edge),
                            outside=len(occupied - empty), hashes=hashes,
                            boundary=[[n % 480, n // 480] for n in sorted(edge)])
    return result


def stations(read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    assert digest(before) == recorded['stations']['afterSha256']
    assert before.keys() == after.keys() and len(before) == 24
    repeat = {}
    if after['harbor'] != before['harbor']:
        # Keep the first sample and require two further complete captures to match.
        retry = read('repeat-views')
        assert retry == read('repeat2-views') and retry['harbor'] == before['harbor']
        assert all(after[w] == row for w, row in retry.items() if w != 'harbor')
        frames = ('crew', 'cover', 'machine')
        assert all(dict(after['harbor'][k], hashes=None) == dict(retry['harbor'][k], hashes=None) for k in frames)
        assert {k:v for k,v in after['harbor'].items() if k not in frames} == {
            k:v for k,v in retry['harbor'].items() if k not in frames}
        repeat = dict(initial=digest(after), first=digest(retry), second=digest(read('repeat2-views')),
                      initialHarbor={k: after['harbor'][k]['hashes'] for k in frames})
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
    assert [c['pose'] for c in changed] == [WORLD + '/crew/0']
    extra = {route + ('' if zoom == 1 else '2x'): readback(read, route, zoom, revisions[WORLD])
             for route in ('stamp', 'centre', 'step', 'passing', 'along') for zoom in (1, 2)}
    for name in ('stamp', 'passing'):
        assert fields(extra[name]['pose']['camera'], 'x', 'z', 'yaw') == fields(
            after[WORLD]['crew'], 'x', 'z', 'yaw')
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, repeat=repeat, **extra)


def shots_report(read, revisions, hashes):
    data = read('damage')
    assert data['comparison']['passed'] and data['world'] == WORLD and len(data['aims']) == 109
    rows = [data[tag] for tag in BOTH]
    assert [r.pop('mapRevision') for r in rows] == revisions
    assert [r.pop('serverSha256') for r in rows] == hashes
    shots, candidate = rows
    assert shots == candidate and shots['acceptedShots'] == 129056
    fixtures = {f['fixture']: fields(f, 'acceptedShots', 'damagingShots', 'intendedHits', 'interveningHits',
                                    'byShooterAndVictim') for f in shots['fixtures']}
    assert set(fixtures) == {'uniformFitter', 'uniformWayfinder', 'mixedBooks', 'isolatedPair'}
    assert not any(f['interveningHits'] for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage']) == 760
    damage = {'a2>c7': 120, 'a4>c7': 52, 'a7>c5': 88, 'c7>a2': 120}
    for name, fixture in fixtures.items():
        assert fixture['byShooterAndVictim'] == (damage if name.startswith('uniform') else {})
    return dict(acceptedShots=shots['acceptedShots'], damagingShots=hits, fixtures=fixtures, sha256=digest(shots))


def panels(read, revisions):
    out = {}
    for stop in ('empty-shelf', 'patched-window'):
        groups = [read(tag + '-panels/' + stop) for tag in BOTH]
        settled, frames = [], {}
        for tag, revision, rows in zip(BOTH, revisions, groups, strict=True):
            assert [r['width'] for r in rows] == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == revision and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit']
                       and not r['pageErrors'] for r in rows)
            settled.append([fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows])
            images = rows[0]['phoneFrames']
            assert [r['zoom'] for r in images] == [1, 2]
            assert images[0]['size'] == images[1]['size'] and images[0]['size'][0] == 288
            frames[tag] = images[0]['size']
        assert settled[0] == settled[1]
        assert frames['before'] == frames['after']
        out[stop] = dict(controls=settled[0], phonePixels=frames)
    return out


def local_report(read, revisions, hashes, prior):
    with patch.object(library, 'LABELS', LABELS):
        report = library.library_report(read, revisions, hashes)
    reference = json.loads(CINDER.read_bytes())['cinder']
    for key in ('cover', 'visits', 'pursuits', 'openings', 'circuits', 'controls'):
        assert report[key] == reference[key], key
    assert report['movingSight']['unchangedVisible'] == reference['movingSight']['unchangedVisible']
    report['panels'] = panels(read, revisions)
    shots = report['shots'] = shots_report(read, revisions, hashes)
    native = read('after-return')
    error = max(d['returnError'] for r in native['doorReturns'] for d in r['doors'])
    report['circuits'].update(shots=shots['acceptedShots'], damagingShots=shots['damagingShots'],
                              maxDoorErrorM=error, viewReturns=sum(len(t['views']) for t in native['trips']),
                              horizonChecks=sum(len(t['horizon']) for t in native['trips']))
    return report


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(tools.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    poses = stations(read, recorded)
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
                  assemblies=dict(zip(BOTH, hashes)), cinder=local_report(read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['cinder']['circuits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=actor_capture, tideglass=local, verify=verify, browser=browser):
        suite.main()
