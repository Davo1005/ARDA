"""Run the Airwave controls with the Stitchrail release files and mesh counts."""
import json
from unittest.mock import patch

from playwright.sync_api import sync_playwright

import airwave_checks as suite
import boundleaf_checks as baseline
from airwave_checks import BOTH, WORLD
from detent_checks import RIVALS
from inkferry_checks_colour import DEPTH, OPEN, RAW, SWEEP
from reedwax_checks import browser as usual_browser
import foilmark_checks


BASELINE = suite.ARCHIVE / 'boundleaf/checks/regression.json'
LABELS = ('Boundleaf', 'Stitchrail')
SCRIPTS = {suite.SCRIPT: '40de2363b7dfad55ac7a9cf2a0cd5271aee68756b36f34e29734082a0f65b173'}
PLATES = {
    'assets/sector-atlas/10-machine-now.webp': '3340874f933c0f356997e02cf8a2681a2a03f517f773de805a456d151b18fb06',
}


def colour(root, package, i):
    tag = BOTH[i]
    row = json.loads((root / (tag + '-views.json')).read_bytes())[WORLD]
    with suite.suite.serve(package, root, 7288 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
            scene = page.evaluate(SWEEP, WORLD)
            assert all(scene[k] == row[k] for k in ('actor', 'machine', 'revision'))
            config = dict(camera=dict(id='observer', y=0, **suite.fields(scene['machine'], 'x', 'z', 'yaw')),
                          targets=[dict(**scene['actor'], crouching=c) for c in (False, True)],
                          targetTeam='cyan', model='wayfinder', slot=19, low=True)
            assert page.evaluate(DEPTH, config)['samples'] == row['rigs'][4]['samples']
            data = page.evaluate(RAW, config)
            samples = data.pop('samples')
            assert data == row['color']
            suite.write(root / (tag + '-actor.json'), samples)


def browser(root, folders, i):
    usual_browser(root, folders, i)
    colour(root, folders[i], i)


def stations(read, nav, changed):
    before, after = (read(tag + '-views') for tag in BOTH)
    assert set(before) == set(after) == set(nav['before']) == set(nav['after']) and len(before) == 24
    revisions = {w: [r['revision'], after[w]['revision']] for w, r in before.items()}
    assert {w for w, pair in revisions.items() if pair[0] != pair[1]} == changed == {WORLD}
    for world, pair in revisions.items():
        assert pair == [nav[t][world]['geometryRevision'] for t in BOTH]
        a, b = before[world], after[world]
        assert a['rigs'] == b['rigs'] and a['actor'] == b['actor']
        assert a['crew'] == b['crew'] and a['cover'] == b['cover']
        for name in ('crew', 'cover', 'machine'):
            assert b[name]['clearance'] > .45 and b[name]['moved'] >= .75 and len(b[name]['hashes']) == 2
        for rig, rival in zip(b['rigs'], RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == rival
            assert len(rig['samples']) == 6 and all(s['visible'] > 0 for s in rig['samples'])
        if world != WORLD:
            assert a == b
        else:
            assert dict(a['machine'], hashes=None) == dict(b['machine'], hashes=None)
            assert dict(a['color'], frames=None) == dict(b['color'], frames=None)
            x, y = a['machine']['hashes'], b['machine']['hashes']
            assert x[0] != y[0] and x[1] == y[1] and a['machine']['name'] == 'Index fault'
            natural = [r['color']['frames'] for r in (a, b)]
            assert all(set(frame) == {'WebGL', 'Canvas'} for frame in natural)
            for mode in ('WebGL', 'Canvas'):
                assert all(len(f[mode]) == 2 for f in natural)
                assert len(set(natural[0][mode] + natural[1][mode])) == 4
            changed_frames = dict(machine=[x[0], y[0]], natural=natural)
    with patch.object(foilmark_checks, 'WORLD', WORLD):
        pixels = foilmark_checks.actor_readback(read)
    return dict(readback=pixels, actorMasks=720, clearDepthMasks=720, staticRgba=144, colourPerRenderer=48,
                unchangedRgba=143, unchangedColourPerRenderer=46, changedFrames=changed_frames,
                beforeSha256=suite.digest(before), afterSha256=suite.digest(after), revisions=revisions)


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        if world != WORLD:
            assert a == b and a.pop('details') is None
    assert old.keys() - {WORLD} == previous['unchanged'].keys()
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    assert a == previous['after'] and old == previous['unchanged']
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert changed[0][:3] == previous['changedMesh'][1]
    assert all(r[0] == 'cinder-endpaper-marbling' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(16300, 19762), (16206, 20082)]
    assert a == dict(b, faces=a['faces'], data=a['data'])
    assert b['faces'] - a['faces'] == changed[1][1] - changed[0][1]
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    assert all(counts[0] == previous['vertices'][k][1] for k, counts in vertices.items())
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


if __name__ == '__main__':
    with patch.object(baseline, 'BASELINE', BASELINE), patch.multiple(
        suite, BASELINE=BASELINE, SCRIPTS=SCRIPTS, PLATES=PLATES, LABELS=LABELS,
        browser=browser, check_stations=stations, geometry_report=geometry_report, library_report=baseline.library_report
    ):
        suite.main()
