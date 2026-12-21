"""Compare the Stitchrail and Crestmail publications with the Parallax controls."""
from base64 import b64decode
from hashlib import sha256
import json
from unittest.mock import patch

import crestmail_checks_rooms as fixed_rooms
import goldtrace_checks as suite
import sailframe_checks as tools
from goldtrace_checks import actor_capture as ordinary_capture, verify as verify_global
from goldtrace_checks import BOTH, RIVALS, WORLD, digest, local_report as paired_report


BASELINE = suite.ARCHIVE / 'stitchrail/checks/regression.json'
SCRIPT = 'assets/worlds/observatory/aperture.js'
SCRIPT_HASH = '7391ada9941e45bbfd4825ca68f49d65a442313e64287f3b66bf365f3f91fbf5'
PLATES = {
    'assets/sector-atlas/02-crew-now.webp': '8b5a65a46495bde7f4264cf67ce0b6ce388036a760bd7671aaf0f750e068758f',
}
GEOMETRY = suite.GEOMETRY.replace('m.faces.length, await hash(m)', 'm.faces.length, await hash(m), m.vertices.length')


def dish_capture(root, package, i):
    tag = BOTH[i]
    stored = json.loads((root / (tag + '-views.json')).read_bytes())[WORLD]
    with tools.serve(package, root, 7288 + i) as url, suite.sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
            page = browser.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(suite.OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            sweep = suite.SWEEP.replace("type==='machine'", "type==='crew'")
            # The front case blocks the original 2 m approach. Use 15 ticks at this stop.
            sweep = sweep.replace("i<11", "i<5").replace("walker.z-z)<2", "walker.z-z)<1.4")
            scene = page.evaluate(sweep, WORLD)
            assert scene['crew'] == stored['crew'] and scene['revision'] == stored['revision']
            camera = dict(id='observer', y=0, **suite.fields(scene['crew'], 'x', 'z', 'yaw'))
            config = dict(camera=camera, targets=[dict(**scene['actor'], crouching=c) for c in (False, True)],
                          targetTeam='cyan', model='fitter', slot=18, low=False)
            masks = page.evaluate(suite.DEPTH, config)['samples']
            assert all(p['visible'] > 0 for p in masks)
            colour = page.evaluate(suite.RAW, config)
            suite.write(root / (tag + '-dish.json'), dict(config=config, masks=masks, colour=colour))


def actor_capture(root, package, i):
    ordinary_capture(root, package, i)
    dish_capture(root, package, i)


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144
    assert new[SCRIPT] == SCRIPT_HASH
    assert {k: new[k] for k in atlas if k in changes} == PLATES
    assert changes == sorted(PLATES) + [SCRIPT, SCRIPT + '.br', SCRIPT + '.gz']
    served = [SCRIPT] + sorted(k for k in atlas if k.split('/')[-1].startswith('02-'))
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
            const moduleBytes = read(file)
            if (!moduleBytes.equals(z.gunzipSync(read(file + '.gz'))) ||
                !moduleBytes.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            """, folders[i] / 'wwwroot' / SCRIPT)
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas) - len(PLATES), updated=sorted(PLATES)))


def local_report(read, revisions, hashes, prior):
    report = paired_report(read, revisions, hashes, prior)
    reference = json.loads((suite.ARCHIVE / 'goldtrace/checks/regression.json').read_bytes())['parallax']
    for key in ('circuits', 'cover', 'controls', 'visits', 'pursuits', 'openings'):
        assert report[key] == reference[key], key
    assert report['movingSight']['unchangedVisible'] == reference['movingSight']['unchangedVisible']
    data = read('after-parallax-return')
    matrices = [r for stance in data['protections'] for r in stance['matrices']]
    assert len(matrices) == 4 and all(r['lines'] == r['pulses'] == [0] * 8 for r in matrices)
    views = [v for stance in data['protections'] for v in stance['domeViews']]
    assert len(views) == 96 and sum(v['visible'] for v in views) == 70
    error = max(d['returnError'] for seat in data['doorReturns'] for d in seat['doors'])
    assert error <= .002
    report['protection'] = dict(directedStarts=256, clear=0, hits=0, domeViews=96, visible=70,
                                maxDoorErrorM=error)
    return report


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = previous['after'] if world == 'cinder-library' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert all(r[0] == 'frontline-salvage' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(492, 1154), (616, 1726)]
    assert a == dict(b, faces=a['faces'], data=a['data'])
    assert b['faces'] - a['faces'] == changed[1][1] - changed[0][1]
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


EXPECTED_BACKGROUNDS = ['observatory/crew/0']
EXPECTED_COLOUR = {'WebGL': 0, 'Canvas': 0}


def dish_readback(read):
    a, b = [read(tag + '-dish') for tag in BOTH]
    assert a['config'] == b['config'] and a['masks'] == b['masks']
    result = dict(pose=a['config'], maskSha256=digest(a['masks']), ticks=15)
    for mode in ('WebGL', 'Canvas'):
        raw = [b64decode(v) for row in (a, b) for v in row['colour']['samples'][mode]]
        assert all(len(buf) == 4 * 480 * 270 for buf in raw)
        hashes = [sha256(buf).hexdigest() for buf in raw]
        assert hashes == a['colour']['frames'][mode] + b['colour']['frames'][mode]
        x, y, u, v = raw
        first, last = suite.changed(x, y), suite.changed(u, v)
        empty, occupied = suite.changed(x, u), suite.changed(y, v)
        assert first == last and first and empty == occupied and empty and not first & occupied
        result[mode] = dict(targetPixels=len(first), changedTarget=len(first ^ last),
                            paintPixels=len(empty), occupiedChanges=len(occupied),
                            occluded=len(empty - occupied), overlap=len(occupied & (first | last)),
                            outside=len(occupied - empty), hashes=hashes)
    return result


def stations(read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    previous = recorded['stations']
    assert digest(before) == previous['afterSha256']
    assert before.keys() == after.keys() == previous['revisions'].keys() and len(before) == 24
    revisions, changed = {}, []
    for world, a in before.items():
        b = after[world]
        revisions[world] = [a['revision'], b['revision']]
        assert a['revision'] == previous['revisions'][world][1]
        assert (a['revision'] != b['revision']) == (world == WORLD)
        assert a['actor'] == b['actor'] and a['rigs'] == b['rigs']
        for rig, choice in zip(b['rigs'], RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6 and all(s['visible'] for s in rig['samples'])
        for name in ('crew', 'cover', 'machine'):
            x, y = a[name], b[name]
            assert x['clearance'] > .45 and x['moved'] >= .75 and len(x['hashes']) == 2
            assert dict(x, hashes=None) == dict(y, hashes=None)
            for i, (old, new) in enumerate(zip(x['hashes'], y['hashes'], strict=True)):
                if old != new:
                    changed.append(dict(pose=f'{world}/{name}/{i}', before=old, after=new))
        assert dict(a['color'], frames=None) == dict(b['color'], frames=None)
        if world != WORLD:
            assert a == b
    assert [c['pose'] for c in changed] == EXPECTED_BACKGROUNDS
    pixels = suite.actor_readback(read)
    matched = {}
    for mode, count in EXPECTED_COLOUR.items():
        diff = sum(x != y for x, y in zip(*pixels[mode]['hashes'], strict=True))
        assert diff == count
        matched[mode] = 48 - diff
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144-len(changed),
                changedStatic=changed, colourPerRenderer=48, matchedColour=matched, readback=pixels, listeningDish=dish_readback(read),
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions)


def verify(root, folders, urls):
    verify_global(root, folders, urls)
    report = root / 'verified/regression.json'
    data = json.loads(report.read_bytes())
    data['parallax']['fixedRooms'] = fixed_rooms.compare(root / 'rooms', folders, data)
    suite.write(report, data)


if __name__ == '__main__':
    with patch.multiple(suite, BASELINE=BASELINE, SCRIPT=SCRIPT, PLATES=PLATES, GEOMETRY=GEOMETRY,
                        actor_capture=actor_capture, client=client, verify=verify,
                        local_report=local_report, geometry_report=geometry_report, stations=stations):
        suite.main()
