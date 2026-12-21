"""Compare Dewlace and Copperband across all sectors with Salt Archive controls."""
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import sys
from unittest.mock import patch

import brineglass_checks as art
import foilmark_checks as records
from foilmark_checks import actor_capture as machine_capture, archive_checks as original_archive
from foilmark_checks import archive_local as original_local
import sailframe_checks as tools
import goldtrace_checks as view
import tuglight_checks as suite
from tuglight_checks import BOTH, digest, fields, write, sync_playwright


BASELINE = suite.ARCHIVE / 'dewlace/checks/regression.json'
WORLD = 'salt-archive'
SCRIPT = 'assets/worlds/salt-archive/ledger.js'
SCRIPT_HASH = 'f52bae0a9f3293876815cc5640d8681122ae464c1d7dfe5c93aaa5e95d79c8d1'
PLATES = {
    'assets/sector-atlas/06-crew-now.webp': 'c3a8cca5b2a24b34371192d119a21d4e0f2ede6adcd29aa8782ec9f980939857',
    'assets/sector-atlas/06-machine-now.webp': 'aed93eaaa5c7af26201742db321797448e68da7c4f63c08338b098cd9d9a4c0f',
}
GEOMETRY = art.GEOMETRY.replace('harbor', WORLD)
CAMERAS = art.CAMERAS.replace('waterTug', 'saltPeaks').replace('waterPoint', 'fieldRadio').replace(
    'frontlineStops(world,view.scene)[0]', 'frontlineStops(world,view.scene)[2]').replace(
    'i<21', "i<(id==='saltPeaks'?16:21)")


def actor_capture(root, package, i):
    machine_capture(root, package, i)
    tag = BOTH[i]
    with tools.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(CAMERAS, WORLD)
            for key, name in [('saltPeaks', 'Salt peaks'), ('fieldRadio', 'Field radio')]:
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


def arrivals(root, package, i):
    tools.invoke(sys.executable, '-B', tools.QA / 'ParallaxArrivals/run.py', BOTH[i], package,
                 root / 'arrivals', ('Dewlace', 'Copperband')[i], '--world', 'salt')


def survey(root, package, i):
    out = root / ('archive-' + BOTH[i] + '-survey')
    with tools.serve(package, root, 7282 + i) as url:
        tools.run('drawell_survey', out, '--url', url)


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and new[SCRIPT] == SCRIPT_HASH
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(PLATES) + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('06-'))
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


def geometry_report(read, revisions):
    previous = json.loads(BASELINE.read_bytes())['geometry']
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'rain-gardens' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'archive-register-radio' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(156, 570), (186, 768)]
    assert a == dict(b, faces=a['faces'], data=a['data']) and b['faces'] - a['faces'] == changed[1][1] - changed[0][1]
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def readback(read, key, revisions):
    a, b = [read(tag + '-' + key) for tag in BOTH]
    assert [r['revision'] for r in (a, b)] == revisions
    assert a['config'] == b['config'] and a['masks'] == b['masks'] and len(a['masks']) == 6
    ticks = 16 if key == 'saltPeaks' else 21
    assert a['distance'] == b['distance'] and abs(a['distance'] - ticks / 10) < 1e-6
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), ticks=ticks, metres=a['distance'])
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = view.changed(x, y), view.changed(u, v)
        empty, occupied = view.changed(x, u), view.changed(y, v)
        assert first == last and first and occupied <= empty
        # A blended edge can include both background and actor in one pixel.
        edge = occupied & first
        assert len(edge) == (3 if mode == 'WebGL' else 0)
        assert all(any(i + j not in first for j in (-481, -480, -479, -1, 1, 479, 480, 481)) for i in edge)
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
        assert a['actor'] == b['actor'] and a['rigs'] == b['rigs']
        assert dict(a['color'], frames=None) == dict(b['color'], frames=None)
        if world != WORLD:
            assert a == b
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
    assert [c['pose'] for c in changed] == ['salt-archive/crew/0', 'salt-archive/crew/1', 'salt-archive/machine/0']
    extra = {key: readback(read, key, revisions[WORLD]) for key in ('saltPeaks', 'fieldRadio')}
    assert fields(extra['saltPeaks']['pose']['camera'], 'x', 'z', 'yaw') == fields(
        after[WORLD]['crew'], 'x', 'z', 'yaw')
    machine = records.actor_readback(read)
    matched = {}
    for renderer, data in machine.items():
        assert all(a != b for a, b in zip(*data['hashes'], strict=True))
        matched[renderer] = 46
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour=matched, readback=machine,
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions, **extra)


def local(root, folders, i):
    with ThreadPoolExecutor(max_workers=1) as pool:
        rooms = pool.submit(original_local, root, folders, i)
        arrivals(root, folders[i], i)
        rooms.result()


def archive(root, read, revisions, hashes, prior):
    result = original_archive(root, read, revisions, hashes, prior)
    timings = read('arrivals/sealed/comparison')
    publications = timings.pop('publications')
    assert [t['mapRevision'] for t in publications] == revisions
    assert [t['serverSha256'] for t in publications] == hashes
    assert timings['samples'] == 23366 and timings['paths'] == 32
    assert timings['arrivalFirsts']['races'] == timings['beforeEntry'] == 128
    for tag, publication in zip(BOTH, publications, strict=True):
        assert read('arrivals/sealed/' + tag + '-salt') == dict(timings, **publication)
    samples = fields(timings, 'paths', 'samples', 'beforeEntry', 'atEntry', 'afterEntry', 'stoppedDelayTicks')
    result['arrivals'] = dict(**samples, sha256=digest(timings))

    native = read('archive-after-return')
    matrices = [m for item in native['protections'] for m in item['matrices']]
    assert len(matrices) == 4 and all(m['lines'] == m['pulses'] == [0] * 8 for m in matrices)
    rooms = sum(len(t['rooms']) for t in native['trips'])
    doors = [d['returnError'] for seat in native['doorReturns'] for d in seat['doors']]
    assert len(doors) == result['circuits']['doors'] and max(doors) <= .002
    damage = read('damage')
    assert len(damage['aims']) == 109
    shots = damage['after']
    assert all(f['interveningHits'] == 0 for f in shots['fixtures'])
    hits = sum(f['damagingShots'] for f in shots['fixtures'])
    assert hits == sum(len(r['aimIndices']) for r in shots['damage'])
    result['circuits'].update(rooms=rooms, maxDoorErrorM=max(doors), directedStarts=256,
                              clearCentres=0, directHits=0, botLegs=sum(result['circuits']['patrolLegs'].values()),
                              shots=shots['acceptedShots'], damagingShots=hits,
                              byVictim={r['fixture']:r['byShooterAndVictim'] for r in shots['fixtures']})
    return result


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            records, BASELINE=BASELINE, actor_capture=actor_capture, archive_local=local, survey=survey,
            archive_checks=archive, client=client, geometry=view.geometry, geometry_report=geometry_report,
            stations=stations, browser=view.browser):
        records.main()
