"""Wickglass. Paired walk, lamp, clinic and first-person interception views."""
import argparse
import base64
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from bellflower_art_check import INSTALL, ROUTE
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from vellum_check import MEASURE, SETUP

STOPS = {
    0: 'corner', 1: 'east-base-2x', 2: 'south-base-2x', 4: 'lamp-2x', 6: 'wait-2x',
    7: 'alarm-2x', 8: 'ride-2x', 9: 'lit-2x', 10: 'home'
}
SAVED = ('lift-steps clinic-pulleys aid-chest lift-brake brake-drum '
         'porter-tile cable-tile brake-shoe gold-steps upper-square').split()
# Auxiliary views in addition to the exact story cameras. Height is relative to standing.
STREET = {
    'street': (12, -25.7, 6.55, -20.1, .12, False),
    'south-wall': (3, -26.21, 2.725, -20.21, 1, False),
    'east-wall': (11.95, -17.225, 6.21, -17.225, 1, False),
    'east-tiles': (10.95, -6.55, 6.21, -6.55, 1.72, False),
    'bakery-front': (19, -8.1, 24, -8.1, 0, False),
    'bakery-back': (34, -10.55, 30, -10.55, 0, False),
    'glass-east-2x': (9.1, -20.1, 6.55, -20.1, 2.14, True),
    'glass-off-2x': (6.55, -22.65, 6.55, -20.1, 2.14, True),
    'lamp-back-2x': (7.62, -17.8, 6.55, -20.1, -1.11, True),
    'feet-2x': (8.21, -21.76, 6.55, -20.1, -1.11, True),
    'east-tile-2x': (10.95, -6.55, 6.21, -6.55, 1.72, True)
}
TICKS = (27, 28, 29, 35, 36, 37, 38, 39)
CROPS = (28, 36, 37, 38, 39)
# The upper square is 3.6 m above the street. Keep both the elevated player
# and the nearby corner in the same 4× inset. Never tilt the in-game aim.
SLOPE_CROP = CROP.replace('{prior,title}', '{prior,title,top}').replace('480,270,320', '480,top,320')
MESHES = ['wickglass-marker']
LABELS = ['foot', 'lamp', 'tile']
REGION = """(id,x,y,z)=>z>-14?'tile':y>1?'lamp':'foot'"""


def views(page, nav, edition, revision, route):
    poses, details = {}, {}

    def add(key, stop, zoom, step=None):
        x, z = stop['x'], stop['z']
        y = page.evaluate('([x,z])=>view.floorAt.heightAt.supportAt(x,z)??0', [x, z])
        camera = dict(id=key, x=x, y=y, z=z, yaw=stop['yaw'], magnify=zoom, crouching=False)
        stage = stop.get('wick')
        if stage:
            camera['wick'] = dict(stage=stage, elapsed=4000, still=True)
        poses[key] = dict(camera=camera, actors=[], timeMs=4500, height=y + stop.get('detailHeight', 0))
        details[key] = dict(site=stop['name'], zoom=2 if zoom else 1, step=step, stage=stage)

    for index, name in STOPS.items():
        stop = route['night'][index]
        add(name, stop, not stop.get('overview'), step=index)
    for name, stop in zip(SAVED, route['saved'][:10], strict=True):
        add(name, stop, False)
    for name, (x, z, tx, tz, height, zoom) in STREET.items():
        add(name, dict(name=name, x=x, z=z, yaw=math.atan2(tx-x, tz-z), detailHeight=height), zoom)

    source = load(nav / f'{edition}-cerulean-contact.json')
    audit = load(nav / f'{edition}-cerulean-interception.json')
    assert source['world'] == audit['world'] == 'lisbon' and source['tickRate'] == 60
    assert source['mapRevision'] == audit['mapRevision'] == revision
    interception = {a['cyanMark']: a['samples'] for a in audit['cases']}
    parked = actor(audit['parked'])
    assert parked['id'] == 'a3' and not parked['isMoving']
    for race in source['assignments']:
        pair = race['pair'].replace('-', '')
        frames = race['samples'][:max(TICKS)+1]
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        assert assignment in ('ab', 'ba') and all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick in TICKS:
                frame = frames[tick]
                camera, aim = actor(frame[side]), frame[ray]
                key = f"{assignment}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                q = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                poses[key] = q
                recipient = side + 'Recipient'
                pulse = frame['duel'][recipient]
                assert aim['pulseReaches'] == (pulse == frame[other]['id'])
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'], pair=pair,
                                    parked=False, pulse=aim['pulseReaches'], sight=aim['torsoSight'],
                                    recipient=pulse, slope=aim['slope'],
                                    hit=[f['index'] for f in (aim['pulseHit'] or {}).get('faces', [])])
                if side == 'cyan' and pair == 'c8a6':
                    occupied = frame['occupied'][recipient]
                    sample = interception[race['cyanMark']][tick]
                    assert sample['tick'] == tick and sample['cyan'] == frame[side]
                    crossing = sample['aimedAtA6']
                    lead = aim['cylinderEntryM'] - crossing['entryM']
                    intercept = crossing['reachableEnemy'] and lead > 0
                    assert (occupied == 'a3') == intercept == (tick in (28, 36, 37, 38))
                    poses[key+'-parked'] = dict(q, actors=[*q['actors'], parked])
                    details[key+'-parked'] = dict(details[key], parked=True, recipient=occupied,
                                                  leadM=lead, interceptMargin=crossing['radiusMinusAbsOffsetM'])
    assert len(poses) == 110
    return poses, details


def photograph(old, new, mode, report, output):
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    for key, q in report['poses'].items():
        row = report['details'][key]
        title = f'{mode} · {key.upper().replace("-", " ")}'
        if 'pulse' in row:
            title += ' · ' + (row['recipient'] or 'blocked').upper()
        prior = old.evaluate("q=>{draw(q);return view.canvas.toDataURL()}", q)
        data = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
        filename = mode.lower() + '-' + key + '.jpg'
        (output / filename).write_bytes(base64.b64decode(data))
        report['photos'].append(filename)
        if row.get('tick') in CROPS:
            row['cropTop'] = 214 if row['slope'] > 0 else 326
            crop = new.evaluate(SLOPE_CROP, dict(prior=prior, title=title, top=row['cropTop']))
            (output / ('crop-' + filename)).write_bytes(base64.b64decode(crop))
            report['crops'].append('crop-' + filename)
    return new.evaluate(MEASURE, dict(webgl=webgl, poses=report['poses'], labels=LABELS))


def inspect(old, new, mode, report):
    shots, issues = report['renders'][mode], report['issues']
    for key, label in [('east-base-2x', 'foot'), ('south-base-2x', 'foot'), ('feet-2x', 'foot'),
                       ('glass-off-2x', 'lamp'), ('lamp-2x', 'lamp'), ('east-tile-2x', 'tile')]:
        ink = shots[key]['cues'][label]
        if ink['distinct'] < 50000 or ink['strong'] < 25000:
            issues.append(f'{mode} {key} lost {label}')
    for key in ('bakery-front', 'bakery-back', 'lift-steps', 'brake-drum'):
        if shots[key]['changed'] > shots[key]['marked']:
            issues.append(f'{mode} {key} changed outside marker')
    timed = {k: q for k, q in report['poses'].items() if q['actors']}
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', mode == 'WebGL')
    # The two Amber bodies can overlap when C8 aims at A6. Measure A3 on its own
    # by comparing pixels with a second pass that omits just the stationary player.
    parked = RIVAL.replace('actors:[]', 'actors:q.actors.slice(0,1)')
    moving = RIVAL.replace('actors:[]', 'actors:q.actors.slice(1)')
    for key, q in timed.items():
        if len(q['actors']) == 2:
            before_parked = set(old.evaluate(parked, q))
            after_parked = set(new.evaluate(parked, q))
            before_moving = set(old.evaluate(moving, q))
            after_moving = set(new.evaluate(moving, q))
            shots[key].update(parkedBefore=len(before_parked), parkedAfter=len(after_parked),
                              movingBefore=len(before_moving), movingAfter=len(after_moving))
            if before_parked != after_parked:
                issues.append(f'{mode} {key} A3 changed')
            if before_moving != after_moving:
                issues.append(f'{mode} {key} A6 changed')
    before = {key: set(old.evaluate(RIVAL, q)) for key, q in timed.items()}
    after = {key: set(new.evaluate(RIVAL, q)) for key, q in timed.items()}
    new.evaluate('gpu=>suppress(gpu)', mode == 'WebGL')
    for key, q in timed.items():
        original, visible = before[key], after[key]
        reference = set(new.evaluate(RIVAL, q))
        shots[key].update(before=len(original), after=len(visible), gained=len(visible-original),
                          lost=len(original-visible), withoutMarker=len(reference),
                          missing=len(reference-visible), extra=len(visible-reference))
        if reference != original:
            issues.append(f'{mode} {key} changed without marker')
        if original != visible:
            issues.append(f'{mode} {key} changed rival visibility')
    print(mode, len(shots), 'views', issues, flush=True)


def capture(mode, before, after, nav, output):
    report = dict(issues=[], renders={}, photos=[], crops=[])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        old, new = pages
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/')+'/health')
            report[edition] = page.evaluate(OPEN.replace('gyumri', 'lisbon'))
        route = new.evaluate(ROUTE.replace('yerevan', 'lisbon'))
        previous = old.evaluate(ROUTE.replace('yerevan', 'lisbon'))
        assert previous['saved'] == route['saved']
        route['night'] = new.evaluate("async()=> (await import('/frontline-tour.js')).wickglassStory().views")
        for edition, page in zip(('before', 'after'), pages, strict=True):
            poses, details = views(page, nav, edition, report[edition], route)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            config = dict(poses=poses, world='lisbon', ids=MESHES, prefix='', labels=LABELS, existing={})
            report[edition+'Art'] = page.evaluate(SETUP.replace('/* REGION */', REGION), config)
            faces = page.evaluate(INSTALL.replace('yerevan', 'lisbon'), MESHES)
            assert bool(faces) == (edition == 'after'), f'{edition} marker absent or duplicated after background load'
        for key in ('blocks', 'surfaces'):
            assert report['beforeArt'][key] == report['afterArt'][key]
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
        '20 Hz rival presentation and normal level camera yaw. Captions give the native pulse recipient. '
        'Parked views add A3 to the C8 versus A6 duel. Positive leadM means A3 is nearer along this shot. '
        'Black and ID passes identify fixture pixels. Visible, distinct '
        'and strong require RGB shifts of 1, 32 and 72. Body support includes equipment and shadow. '
        'A control pass removes only the Wickglass mesh. WebGL 1280 × 720, Canvas 640 × 360.')
    write(output / 'wickglass.json', a)
    assert len(a['photos']) == 220 and len(a['crops']) == 100
    assert not a['issues'], a['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
