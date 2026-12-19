"""Waymark paired views of the porter badges, carriage and contact edges."""
import argparse
import base64
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from bellflower_art_check import INSTALL, PREVIOUS, ROUTE, STORY
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from vellum_check import MEASURE, SETUP

EPILOGUE = 'thread point cap hem child rider look roof scan safe'.split()
WIDE = {
    'needle-end': (-.82, -.88, -2.46, -.88),
    'porter-end': (-8.46, 3.06, -6.875, 4),
    'luggage-end': (-1.78, 9.26, -3.5, 9.5),
    'shelter-end': (-3.37, 14, -1.525, 14),
    'hinge-south': (-4.27, 1.91, -4.14, 3.61),
    'hinge-east': (-3.69, 1.99, -4.14, 3.61),
}
CONTACT = {
    'c1-a2': (107, 108), 'c1-a4': (129, 130, 131), 'c1-a7': (0, 1),
    'c2-a8': (276, 277, 278, 279, 292, 293, 294, 295),
    'c3-a5': (31,), 'c3-a6': (35,), 'c5-a3': (108, 109, 110), 'c5-a7': (0, 1)
}
MESHES = ['rosevault-waymark']
LABELS = ['clock', 'platform', 'cases', 'points']
REGION = """(id,x,y,z)=>z<0?'clock':z<6?'platform':z<11?'cases':'points'"""


def views(page, nav, edition, revision, route):
    poses, details = {}, {}
    for labels, stops, zoom in ((PREVIOUS, route['saved'], False), (STORY, route['stops'], True),
                                (EPILOGUE, route['epilogue'], True)):
        for name, stop in zip(labels, stops, strict=True):
            key = name + ('-2x' if zoom else '')
            camera = dict(id=key, x=stop['x'], y=0, z=stop['z'], yaw=stop['yaw'],
                          crouching=zoom and bool(stop.get('lowPanel')), magnify=zoom)
            if stop.get('bellflower'):
                camera['bellflower'] = dict(stage=stop['bellflower'], elapsed=1800, still=False)
            if stop.get('scarf'):
                camera['scarf'] = dict(elapsed=3400, still=True)
            poses[key] = dict(camera=camera, actors=[], timeMs=4500,
                              height=stop.get('detailHeight', 0) if zoom else 0)
            details[key] = dict(site=stop['name'], zoom=2 if zoom else 1)
    for name, (x, z, tx, tz) in WIDE.items():
        camera = dict(id=name, x=x, z=z, y=0, yaw=math.atan2(tx-x, tz-z), crouching=False)
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=name, zoom=1)

    source = load(nav / f'{edition}-rosevault-panels.json')
    assert source['world'] == 'yerevan' and source['tickRate'] == 60 and source['mapRevision'] == revision
    for race in source['assignments']:
        ticks = CONTACT[race['pair']]
        pair = race['pair'].replace('-', '')
        frames = race['samples'][:max(ticks)+1]
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        assert assignment in ('ab', 'ba') and all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick in ticks:
                camera, aim = actor(frames[tick][side]), frames[tick][ray]
                key = f"{assignment}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                hit = [f['index'] for f in (aim['pulseHit'] or {}).get('faces', [])]
                assert aim['pulseReaches'] == aim['torsoSight'] == (not hit)
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'], pair=pair,
                                    held=False, pulse=aim['pulseReaches'], sight=aim['torsoSight'], hit=hit,
                                    slope=aim['slope'], rangeM=aim['cylinderEntryM'],
                                    target=[aim['pulseHit'][k] for k in 'xyz'] if hit else None)
    assert len(poses) == 138
    return poses, details


def check_hit(camera, row, faces):
    # The retaining strips and hinge are rectangular solids. Account for the
    # actual descent from the ramp, and stop at the rival's near cylinder.
    x, y, z = camera['x'], camera['torsoY'], camera['z']
    start = (x, y, z)
    slope = (math.sin(camera['yaw']), row['slope'], math.cos(camera['yaw']))
    rays = []
    for face in faces:
        if len(face) != 4:
            continue
        for i, (origin, speed) in enumerate(zip(start, slope)):
            if not speed or any(v[i] != face[0][i] for v in face):
                continue
            t = (face[0][i]-origin)/speed
            if not 0 < t <= row['rangeM']:
                continue
            point = tuple(a+b*t for a, b in zip(start, slope))
            if all(min(u)-1e-8 <= p <= max(u)+1e-8 for p, u in zip(point, zip(*face))):
                rays.append((t, point))
    row['guardHit'] = min(rays)[1] if rays else None
    if row['pulse']:
        assert not rays, row
    direct = (row['pair'] in ('c1a7', 'c5a7') and row['tick'] == 0 or
              row['tick'] in (109, 130) or
              row['tick'] in (277, 278, 293, 294) and row['assignment'] == 'ba')
    if direct:
        assert rays and math.dist(row['guardHit'], row['target']) < 1e-6, row


def photograph(old, new, mode, report, output):
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    for key, q in report['poses'].items():
        row = report['details'][key]
        title = f'{mode} · {key.upper().replace("-", " ")}'
        if 'pulse' in row:
            title += ' · clear' if row['pulse'] else ' · blocked'
        prior = old.evaluate("q=>{draw(q);return view.canvas.toDataURL()}", q)
        data = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
        filename = mode.lower() + '-' + key + '.jpg'
        (output / filename).write_bytes(base64.b64decode(data))
        report['photos'].append(filename)
        if row.get('tick') in (109, 130) or (row.get('assignment') == 'ba' and
                                             row['tick'] in (277, 278, 293, 294)):
            crop = new.evaluate(CROP, dict(prior=prior, title=title))
            (output / ('crop-' + filename)).write_bytes(base64.b64decode(crop))
            report['crops'].append('crop-' + filename)
    return new.evaluate(MEASURE, dict(webgl=webgl, poses=report['poses'], labels=LABELS))


def inspect(old, new, mode, report):
    shots, issues = report['renders'][mode], report['issues']
    for label, key in zip(LABELS, ('thread-2x', 'cap-2x', 'child-2x', 'roof-2x'), strict=True):
        ink = shots[key]['cues'][label]
        if ink['distinct'] < 5000 or ink['strong'] < 100:
            issues.append(f'{mode} {key} lost badge')
    for key in ('rider-2x', 'look-2x'):
        if shots[key]['changed'] < 128:
            issues.append(f'{mode} {key} passenger unchanged')
    timed = {k: q for k, q in report['poses'].items() if q['actors']}
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', mode == 'WebGL')
    before = {key: set(old.evaluate(RIVAL, q)) for key, q in timed.items()}
    after = {key: set(new.evaluate(RIVAL, q)) for key, q in timed.items()}
    new.evaluate('gpu=>suppress(gpu)', mode == 'WebGL')
    for key, q in timed.items():
        original, visible = before[key], after[key]
        reference = set(new.evaluate(RIVAL, q))
        shots[key].update(before=len(original), after=len(visible), gained=len(visible-original),
                          lost=len(original-visible), withoutGuard=len(reference),
                          missing=len(reference-visible), extra=len(visible-reference))
        if reference != original:
            issues.append(f'{mode} {key} changed without plates')
        if original and not visible:
            issues.append(f'{mode} {key} lost sight of rival')
    print(mode, len(shots), 'views', issues, flush=True)


def capture(mode, before, after, nav, output):
    report = dict(issues=[], renders={}, photos=[], crops=[])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        old, new = pages
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/')+'/health')
            report[edition] = page.evaluate(OPEN.replace('gyumri', 'yerevan'))
        route = new.evaluate(ROUTE)
        previous = old.evaluate(ROUTE)
        assert previous['saved'] == route['saved']
        route['epilogue'] = new.evaluate("async()=> (await import('/frontline-tour.js')).waymarkStory().views")
        for edition, page in zip(('before', 'after'), pages, strict=True):
            poses, details = views(page, nav, edition, report[edition], route)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            config = dict(poses=poses, world='yerevan', ids=MESHES, prefix='', labels=LABELS, existing={})
            report[edition+'Art'] = page.evaluate(SETUP.replace('/* REGION */', REGION), config)
            faces = page.evaluate(INSTALL, MESHES)
            assert bool(faces) == (edition == 'after')
        for key in ('blocks', 'surfaces'):
            assert report['beforeArt'][key] == report['afterArt'][key]
        for key, row in report['details'].items():
            if 'tick' in row:
                check_hit(poses[key]['camera'], row, faces)
        report['renders'][mode] = photograph(old, new, mode, report, output)
        inspect(old, new, mode, report)
    return report


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(capture, mode, before, after, nav, output) for mode in ('WebGL', 'Canvas')]
        a, b = [result.result() for result in results]
    for key in ('poses', 'details', 'before', 'after', 'beforeArt', 'afterArt'):
        assert a[key] == b[key]
    for key in ('photos', 'crops', 'issues'):
        a[key].extend(b[key])
    a['renders'].update(b['renders'])
    a['method'] = (
        'Matched 1280 × 720 frames, saved 1× and story 2× cameras. Timed views use native 60 Hz positions, '
        '20 Hz rival presentation and normal level camera yaw. Clear and blocked describe the native pulse, '
        'including its slope from the ramp. Black and ID passes identify fixture pixels. Visible, distinct '
        'and strong require RGB shifts of 1, 32 and 72. Body support includes equipment and shadow. '
        'A control pass removes only the Waymark mesh. WebGL 1280 × 720, Canvas 640 × 360.')
    write(output / 'waymark.json', a)
    assert len(a['photos']) == 276 and len(a['crops']) == 32
    assert not a['issues'], a['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
