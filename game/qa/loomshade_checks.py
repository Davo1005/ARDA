"""Test Loomshade against Twinfoil on 24 isolated, published worlds."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from math import dist
from statistics import mean
from pathlib import Path
import sys

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

import sailframe_checks as suite
from caprail_checks import sensitive_routes
from fairlead_regression import salt_report
from filigree_checks import ARCHIVE
from foilmark_checks import interval_controls, presentation
from frontline_render_check import write
from keelson_checks import intervals
from moonwake_regression import digest, fields
from sailcloth_checks import BOTH
from twinfoil_checks import GEOMETRY, WORLD, arrivals, browser, circuits, explore, geometry, stations
from undertow_regression import salt

BASELINE = ARCHIVE / 'twinfoil/checks/regression.json'
SCRIPTS = {
    'assets/worlds/opal-viaduct/kitewire.js': '5fb7ef6aabd2c28c3d39bc3508c3a185777a0062d4ce5079aabc36884ca229b8',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(suite.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert {k: new[k] for k in SCRIPTS} == SCRIPTS
    assert changes == sorted(k + suffix for k in SCRIPTS for suffix in ('', '.gz', '.br'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('09-'))
    assert len(served) == 7
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(suite.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(suite.served(url, path)).hexdigest() == files[path]
        suite.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib'), files = process.argv.slice(1)
            for(const file of files){
                const moduleBytes = read(file)
                if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                    !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            }
            """, *(folders[i] / 'wwwroot' / path for path in SCRIPTS))
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas), updated=[]))


# Use the released scene wrapper and the real inspection camera. All comparisons include the survey lights.
FLIGHT = """async camera=>{
    const {worldScene:scene} = await import('/assets/worlds/opal-viaduct/scene.js')
    const canvas = document.createElement('canvas')
    const faces = (kite, active=false, node=canvas) => scene.viewFaces(camera, camera.y + 1.33, {
        player:{...camera,kite}, players:[], canvas:node, active, yaw:camera.yaw, now:4500
    })
    const background = faces(null)
    const stored = JSON.stringify(background)
    const digest = async text=>{
        const raw = await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text))
        return Array.from(new Uint8Array(raw),n=>n.toString(16).padStart(2,'0')).join('')
    }
    if(!background.length || JSON.stringify(faces(null,true))!==stored) throw Error('Scene lighting')
    const record = {lights:background.length, base:await digest(stored), stages:{}, safe:[]}
    for(const stage of ['launch','stall','soar','safe']){
        const hashes=[]
        for(let tick=0; tick<=120; tick++){
            const kite={stage,still:false,elapsed:1000*tick/24}
            const visible=faces(kite)
            if(JSON.stringify(visible.slice(0,background.length))!==stored ||
               JSON.stringify(faces(kite,true))!==stored) throw Error('Signal escaped Explore')
            const body=visible.slice(background.length)
            if(!body.length || body.some(f=>!f.points.flat().every(Number.isFinite) ||
                                         !f.color.every(Number.isFinite))) throw Error('Invalid kite faces')
            hashes.push(await digest(JSON.stringify(visible)))
            if(stage==='safe') record.safe.push(body)
        }
        const end=hashes[120]
        for(const kite of [{stage,still:true,elapsed:0},{stage,still:false,elapsed:6000}]){
            if(await digest(JSON.stringify(faces(kite,false,document.createElement('canvas'))))!==end)
                throw Error('Terminal frame mismatch')
        }
        record.stages[stage]=hashes
    }
    if(JSON.stringify(faces(null))!==stored) throw Error('Signal did not clear')
    return JSON.stringify(record)
}"""


def flight(root, package, i):
    run = json.loads((root / (BOTH[i] + '-explore.json')).read_bytes())[0]
    camera = next(r['camera'] for r in run['records'] if r['step'] == 'safe' and r['zoom'] == 2)
    with suite.serve(package, root, 7276 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
            page = browser.new_page()
            page.goto(url + '/health')
            data = page.evaluate(FLIGHT, camera)
            (root / (BOTH[i] + '-flight.json')).write_text(data, encoding='utf8')


def geometry_report(read, revisions, recorded):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        assert a == b, world
        meshes = a.pop('details')
        reference = recorded['after'] if world == WORLD else recorded['unchanged'][world]
        assert a == reference
        if world == WORLD:
            assert recorded['changedMesh'][1] in meshes
    return dict(unchanged=old, totals={k: sum(r[k] for r in old.values()) for k in ('meshes', 'faces', 'instances')})


def explore_report(root, read, revisions):
    old, new = (read(tag + '-explore') for tag in BOTH)
    reference = json.loads(BASELINE.read_bytes())['opal']['explore']['runs']
    records, changed = [], []
    for a, b in zip(old, new, strict=True):
        assert [a.pop('revision'), b.pop('revision')] == revisions
        prior = next(row['frames'] for row in reference if row['width'] == a['width'])
        first, second = a.pop('records'), b.pop('records')
        assert a == b and len(first) == len(second) == 32
        snapshots = []
        for i, (before, after) in enumerate(zip(first, second, strict=True)):
            rgba = [before.pop('rgba'), after.pop('rgba')]
            current = prior[i]['rgba']
            assert rgba[0] == (current[-1] if isinstance(current, list) else current)
            assert before == after
            row = dict(**before, rgba=rgba[0])
            if rgba[0] != rgba[1]:
                file = f"{a['width']}-{i}.png"
                frames = []
                for tag, sha in zip(BOTH, rgba, strict=True):
                    with Image.open(root / (tag + '-explore') / file) as image:
                        pixels = image.convert('RGBA')
                        assert sha256(pixels.tobytes()).hexdigest() == sha
                        frames.append(pixels.convert('RGB'))
                red, green, blue = ImageChops.difference(*frames).split()
                delta = ImageChops.lighter(red, ImageChops.lighter(green, blue))
                count = sum(delta.histogram()[1:])
                assert count > 0
                row.update(rgba=rgba, changedPixels=count, bounds=delta.getbbox())
                changed.append([a['width'], before['step'], before['zoom'], count])
            snapshots.append(row)
        assert [r['rgba'] for r in snapshots[12:14]] == [r['rgba'] for r in snapshots[-2:]]
        records.append(dict(**a, frames=snapshots))
    assert [r['width'] for r in records] == [360, 1920]
    assert [r[:3] for r in changed] == [
        [w, 'safe', z] for w in (360, 1920) for z in (2, 1)]
    return dict(rendererMs=1250, reducedMotion=True, matched=64 - len(changed), changed=changed, poses=64, runs=records)


def opal(root, folders, i):
    package, tag = folders[i], BOTH[i]
    out = str(root / (tag + '-opal'))
    bot = root / (tag + '-bot') / 'BotNavigationChecks.dll'
    server = 'PrismYard.Server.dll'
    assert (bot.parent / server).read_bytes() == (package / server).read_bytes()

    def encounters():
        suite.invoke('dotnet', bot, '--opal-return', package, out + '-return.json')
        suite.invoke('dotnet', bot, '--opal-sight', package, out + '-rays.json')
        suite.invoke('dotnet', bot, '--opal-encounters', package, out + '-rooms.json')
        if i:
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, *folders, root / 'sight.json')

    with suite.serve(package, root, 7257 + i) as url, ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(encounters)
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        suite.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        suite.run('waypost_tour_check', url, out + '-tour')
        rooms.result()
    suite.invoke(sys.executable, '-B', suite.QA / 'OpalArrivals' / 'run.py', tag, package,
                 root / 'arrivals', ('Twinfoil', 'Loomshade')[i])


def flight_report(read):
    a, b = (read(tag + '-flight') for tag in BOTH)
    assert a['lights'] == b['lights'] == 108 and a['base'] == b['base']
    assert len(a['safe']) == len(b['safe']) == 121
    stages = {}
    for stage in ('launch', 'stall', 'soar', 'safe'):
        old, new = a['stages'][stage], b['stages'][stage]
        assert len(old) == len(new) == 121
        changes = [i for i, row in enumerate(old) if row != new[i]]
        assert changes == (list(range(1, 121)) if stage == 'safe' else [])
        stages[stage] = dict(changed=len(changes), before=digest(old), after=digest(new))
    lit, lenses, diamonds, count = {}, [], [], []
    for tick, (old, new) in enumerate(zip(a['safe'], b['safe'], strict=True)):
        # Sail, tether, drone and three rim rings precede the three inner lens rings.
        assert old[:164] == new[:164]
        assert all(len(face['points']) == 18 for face in new[161:167])
        lens = new[164:167]
        assert (old[164:167] != lens) == bool(tick)
        lenses.append(lens)
        increase = len(new) - len(old)
        assert increase in (0, 2, 4, 6)
        # Under the kite, the original pennants must unfurl at precisely the same moments.
        assert old[167:] == new[167 + increase:]
        glints = new[167:167 + increase]
        assert all(len(face['points']) == 4 for face in glints)
        diamonds.append(glints)
        count.append(increase // 2)
        lit.setdefault(increase // 2, tick)
    assert count == sorted(count) and set(lit) == {0, 1, 2, 3}
    last_lens = next(i for i in range(121) if all(lens == lenses[i] for lens in lenses[i:]))
    last_glint = next(i for i in range(121) if all(stars == diamonds[i] for stars in diamonds[i:]))
    assert 0 < last_lens < last_glint < 120
    def centre(face):
        return [mean(axis) for axis in zip(*face['points'])]

    # Read the near spar tip from the two adjacent sail panels. The outer
    # lens disk sits 183 mm in front of its mount in the span's local frame.
    initial = a['safe'][0]
    tip = initial[23]['points'][2]
    assert tip == initial[33]['points'][3]
    mount = [v + .183 * d for v, d in zip(centre(initial[161]), (-.09486, 0, -.99549))]
    distance = [dist(centre(lens[-1]), tip) for lens in lenses]
    assert all(distance[t] < distance[t - 1] for t in range(1, last_lens + 1))
    for group in diamonds:
        for i, outer in enumerate(group[::2]):
            k = .41 + .204 * i
            expected = [x + (y - x) * k for x, y in zip(mount, tip)]
            assert dist(centre(outer), expected) < 1e-8
            expected[2] += .02
            assert dist(centre(group[2*i+1]), expected) < 1e-8
    return dict(hz=24, samples=484, activeExclusions=484, reducedEndStates=4, heldEndStates=4,
                lights=a['lights'], lightsSha256=a['base'], stages=stages,
                glintFirstTicks=[lit[k] for k in (1, 2, 3)], lensSettledTick=last_lens,
                glintsSettledTick=last_glint, maxAdditionalFaces=6,
                pupilToSparM=[round(distance[t], 6) for t in (0, 120)])


def local_report(root, read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live, controls = {}, {}
    for tag, rev, server in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-opal-rooms')
        assert play['serverSha256'] == server
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts') for r in samples]
        tour = read(tag + '-opal-tour/waypost')
        assert [row['width'] for row in tour] == [320, 1120]
        assert all(not row['errors'] and len(row['visits']) == 40 for row in tour)
        # A full turn can leave a one-ulp yaw difference at the van.
        for row in tour:
            for visit in row['visits']:
                camera = visit['camera']
                camera['yaw'] = round(camera['yaw'], 12)
        assert controls.setdefault('waypost', digest(tour)) == digest(tour)
        for walk, device in [('walk', 'keyboard'), ('portrait/walk', 'touch')]:
            steps = read(tag + '-opal-walk/' + walk)
            assert steps['world'] == WORLD and steps['input'] == device and not steps['browserErrors']
            assert all(steps[k] for k in ('reloadedCompleted', 'resumedFromJournal', 'replayed', 'hiddenAndReopened'))
            assert steps['stops'] == ['Kite chart', 'Hall post', 'Kite ticket', 'Broken rail']
            steps.pop('feet')
            assert controls.setdefault(device, digest(steps)) == digest(steps)
        for stop in ('footpath-chart', 'stranded-car'):
            rows = read(tag + '-opal-panels/' + stop)
            assert sorted(r['width'] for r in rows) == [320, 1120]
            assert all(r['world'] == WORLD and r['revision'] == rev and r['scenicReturn']
                       and r['directOutpostReturn'] and r['directTourExit'] and not r['pageErrors'] for r in rows)
            stable = [fields(r, 'width', 'touch', 'viewpoint', 'travel', 'postcard') for r in rows]
            assert controls.setdefault(stop, stable) == stable
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 144 and len(moving) == 16 and not any(v['contacts'] for v in fixed)
    assert [(v['team'], v['slot'], v['contacts']) for v in moving if v['contacts']] == [
        ('cyan', 7, 1), ('amber', 1, 1)]
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(circuits=circuits(read, revisions, hashes), cover=routes, controls=controls, encounters=live,
                arrivals=arrivals(read, revisions, hashes), flight=flight_report(read),
                explore=explore_report(root, read, revisions), movingSight=views,
                visits=suite.summarise(fixed), pursuits=suite.pursuit(moving),
                openings=prior['races']['Opal Viaduct'])


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    poses = stations(read, recorded)
    revisions = poses['revisions']
    result, _ = suite.gameplay(read, root, hashes, revisions, prior)
    for key, value in result.items():
        if key == 'quay':
            assert all(part == recorded[key][k] for k, part in value.items())
        else:
            assert value == recorded[key], key
    result.update(stations=poses, **presentation(root, read, folders, prior))
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), opal=local_report(root, read, revisions[WORLD], hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    for key in ('controls', 'arrivals', 'circuits', 'cover', 'visits', 'pursuits', 'openings'):
        assert result['opal'][key] == recorded['opal'][key], key
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['opal']['circuits'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', default='all', choices=(
        'all', 'native', 'local', 'geometry', 'explore', 'browser', 'salt', 'intervals', 'verify'))
    parser.add_argument('--stage', choices=BOTH)
    args = parser.parse_args()
    root = args.scratch.resolve()
    root.mkdir(parents=True, exist_ok=True)
    folders = args.before.resolve(), args.after.resolve()
    for i, tag in enumerate(BOTH):
        if args.stage and tag != args.stage:
            continue
        if args.suite in ('all', 'native'):
            suite.native(root, folders[0], folders[i], tag)
            suite.invoke('node', suite.QA / 'guided_walk_exit_check.mjs', output=root / (tag + '-exit.txt'))
        if args.suite in ('all', 'salt'):
            salt(root, folders[i], tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folders[i], tag)
        if args.suite in ('all', 'local'):
            opal(root, folders, i)
        if args.suite in ('all', 'geometry'):
            geometry(root, folders[i], i)
        if args.suite in ('all', 'browser'):
            browser(root, folders, i)
        if args.suite in ('all', 'explore'):
            explore(root, folders[i], i)
            flight(root, folders[i], i)
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
