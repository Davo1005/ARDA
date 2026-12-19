"""Check the Coil locker corner against the dispatch story and both moving crews."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from fender_check import GUARD, first_hit
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from vellum_check import MEASURE, SETUP
from waxwing_check import DRAW, INSTRUMENT, ROUTE, cameras, verify_hooks

CONTACT = {35: 107, 36: 107, 37: None, 38: None, 119: None, 120: 109, 235: 109, 236: None}
RIVET = GUARD.replace('spindle-fender', 'coil-rivet').replace('cape-town', 'tokyo')
CLOSE = {
    'south-post': (2.1, -18.7, 2.1, -16),
    'north-post': (2.1, -13.3, 2.1, -16),
    'west-end': (-.52, -16.08, 2.1, -16.08),
    'corner': (.52, -18.54, 2.1, -16.375),
    'lane-south': (.89, -20.61, 2.1, -16.375),
    'lane-north': (1.58, -10.5, 2.1, -16.375),
    'north-west': (.754, -13.946, 2.1, -15.625),
    'north-east': (7.246, -13.946, 5.9, -15.625),
    'catch-west': (.794, -15.228, 2.1, -15.625),
    'catch-east': (7.206, -15.228, 5.9, -15.625),
}


def views(page, nav, edition, revision):
    poses, details = cameras(page.evaluate(ROUTE))
    for name, (x, z, tx, tz) in CLOSE.items():
        camera = dict(id='rivet-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z),
                      crouching=name in ('south-post', 'north-post', 'corner'))
        poses[name] = dict(camera=camera, actors=[], timeMs=4500, height=0)
        details[name] = dict(site=name)
    add_race(page, nav, edition, revision, poses, details, 'contact', 'c2a2', CONTACT)
    # The ribbon locker (#110) lies between the north catch and A3.
    add_race(page, nav, edition, revision, poses, details, 'north', 'c6a3',
             {39: 110, 40: 107, 41: 107, 42: 107})
    assert len(poses) == 92
    return poses, details


def add_race(page, nav, edition, revision, poses, details, trace, pair, ticks):
    source = load(nav / f'{edition}-coil-{trace}.json')
    assert source['world'] == 'tokyo' and source['tickRate'] == 60 and source['mapRevision'] == revision
    for race in source['assignments']:
        frames = race['samples'][:max(ticks)+1]
        if frames[0]['cyan']['id'] + frames[0]['amber']['id'] != pair:
            continue
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        assert assignment in ('ab', 'ba') and all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, expected in ticks.items():
                camera, aim = actor(frames[tick][side]), frames[tick][ray]
                key = f"{assignment}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                q = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                poses[key] = dict(**q, height=camera['y'])
                hit = [f['index'] for f in (aim['pulseHit'] or {}).get('faces', [])]
                # A2's reverse ray at tick 36 also touches the short west strap.
                expected_faces = [] if expected is None else [expected]
                if pair == 'c6a3' and side == 'amber':
                    expected_faces = [110]
                if tick == 36 and side == 'amber':
                    expected_faces.append(112)
                assert hit == expected_faces
                assert aim['pulseReaches'] == aim['torsoSight'] == (not hit)
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'],
                                    pair=pair, held=False, pulse=aim['pulseReaches'],
                                    sight=aim['torsoSight'], hit=hit)


def check_rays(report, faces):
    # The immediate locker passes are level. The later rising route at
    # the umbrella post is a separate control for native and rendered sight.
    for key, row in report['details'].items():
        if row.get('tick', 1000) <= 42:
            hit = first_hit(report['poses'][key]['camera'], faces)
            row['guardHit'] = hit
            if row['pair'] == 'c2a2':
                assert bool(hit) == (107 in row['hit']), key
            else:
                assert bool(hit) == (row['tick'] >= 40), key
                if row['seat'] == 'c6' and row['tick'] in (40, 41):
                    assert abs(hit[0]-5.9) < 1e-8


def photograph(old, new, mode, report, output):
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    retained = {}
    for key, q in report['poses'].items():
        row = report['details'][key]
        title = f'{mode} · {key.upper().replace("-", " ")}'
        if 'pulse' in row:
            title += ' · clear' if row['pulse'] else ' · blocked'
        prior = old.evaluate("q=>{draw(q);return view.canvas.toDataURL()}", q)
        pair = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
        name = mode.lower() + '-' + key + '.jpg'
        (output / name).write_bytes(base64.b64decode(pair))
        report['photos'].append(name)
        if row.get('tick', 1000) <= 38:
            data = new.evaluate(CROP, dict(prior=prior, title=title))
            (output / ('crop-' + name)).write_bytes(base64.b64decode(data))
            report['crops'].append('crop-' + name)
        # Compare all view-dependent geometry, including reflection layers
        # and every folding envelope, tooth, print and ticket in the delivery.
        baseline = old.evaluate('()=>layers()')
        assert baseline == new.evaluate('()=>layers()'), (mode, key)
        retained[key] = baseline['count']
    scores = new.evaluate(MEASURE, dict(webgl=webgl, poses=report['poses'], labels=['guard']))
    for key, count in retained.items():
        scores[key]['retained'] = count
    return scores


def inspect(old, new, mode, report):
    shots = report['renders'][mode]
    issues = report['issues']
    for key in ('south-post', 'corner', 'west-end', 'lane-south', 'north-east', 'north-west',
                'catch-east', 'catch-west'):
        if shots[key]['distinct'] < 128 or shots[key]['strong'] < 32:
            issues.append(f'{mode} {key} missing corner')
    for key in ('letters-2x', 'canopy-2x', 'stamp-2x', 'wing-2x', 'offer-2x', 'receipt-2x', 'match'):
        if shots[key]['changed']:
            issues.append(f'{mode} {key} changed')
    timed = {k: q for k, q in report['poses'].items() if q['actors']}
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', mode == 'WebGL')
    before = {key: set(old.evaluate(RIVAL, q)) for key, q in timed.items()}
    after = {key: set(new.evaluate(RIVAL, q)) for key, q in timed.items()}
    new.evaluate('gpu=>suppress(gpu)', mode == 'WebGL')
    for key, q in timed.items():
        row = report['details'][key]
        original, visible = before[key], after[key]
        reference = set(new.evaluate(RIVAL, q))
        shots[key].update(before=len(original), after=len(visible), gained=len(visible-original),
                          lost=len(original-visible), withoutRivet=len(reference),
                          missing=len(reference-visible), extra=len(visible-reference))
        if reference != original:
            issues.append(f'{mode} {key} changed without guard')
        if row['tick'] >= 119 and visible != original:
            issues.append(f'{mode} {key} changed umbrella control')
        if original and not visible:
            issues.append(f'{mode} {key} lost sight of rival')
    print(mode, len(shots), 'views', issues, flush=True)


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], crops=[], method=(
        'Matched 1280 × 720 views at 60 Hz with 20 Hz rival presentation. Clear/blocked refers to '
        'the native pulse. The 4× crops enlarge the centre. Black and ID passes isolate the guard. '
        'Visible, distinct and strong count channel shifts of 1, 32 and 72 on marked pixels. '
        'Changed uses 32 across the whole frame. Before and after count RGB changes with and without '
        'the rival including equipment and shadow, at 1280 × 720 WebGL and 640 × 360 software. '
        'WithoutRivet removes only the new guard. Retained counts matching view-dependent faces.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[edition] = page.evaluate(OPEN.replace('gyumri', 'tokyo'))
            poses, details = views(page, nav, edition, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            page.evaluate(INSTRUMENT)
            art = page.evaluate(SETUP.replace('/* REGION */', "()=>'guard'"), dict(
                poses=poses, world='tokyo', ids=['coil-rivet'], prefix='', labels=['guard'], existing={}))
            report[edition+'Art'] = art
            faces = page.evaluate(RIVET)
            assert len(faces) == art['faces'] and bool(faces) == (edition == 'after')
            page.evaluate(DRAW)
            checks = verify_hooks(page, poses)
            assert report.setdefault('checks', checks) == checks
        for field in ('blocks', 'surfaces'):
            assert report['beforeArt'][field] == report['afterArt'][field]
        check_rays(report, faces)
        for mode in ('WebGL', 'Canvas'):
            report['renders'][mode] = photograph(*pages, mode, report, output)
            inspect(*pages, mode, report)
    write(output / 'rivet.json', report)
    assert len(report['photos']) == 184 and len(report['crops']) == 32
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
