"""Track the market murals through the medical ramp crossing in both renderers."""
import argparse
import math
from pathlib import Path

from lampline_check import GAIT, actor, load, query
from vellum_check import cue_gallery

# A clear line, a numbered wall or a hit on a walking surface.
# At tick 493 the two pulses strike different walls at the same corner.
CONTACT = {
    ('c7a2', 'ba'): {341: 27, 342: None, 381: None, 382: 'deck', 435: 'deck', 436: None},
    ('c7a2', 'ab'): {510: 29, 511: None, 535: None, 536: 'deck', 604: 'deck', 605: None},
    ('c5a5', 'ba'): {512: 'deck', 513: None, 514: None},
    ('c8a2', 'ba'): {493: {'cyan': 29, 'amber': 27}, 494: None, 495: None},
}

# Camera and target X/Z, followed by the required artwork.
CLOSE = {
    'bakery': (21.66, 1.46, 21.5, -9, 'medics'),
    'bakery-side': (8.1, -15, 18, -15, 'wheels'),
    'bakery-west': (11.42, -18.46, 18, -18.46, 'wheels'),
    'bakery-near': (11.38, -11.6, 18, -11.6, 'wheels'),
    'street': (15.7, .28, 19, -9, 'medics', 'wheels', 'press'),
    'market-east': (21.54, -4.5, 14.24, -3, 'press'),
    'market-south': (7.2, -18.19, 7.2, -7.28, 'signets', 'south'),
    'market-grille': (11.56, -13.64, 11.56, -7.24, 'signets', 'south'),
    'market-north': (10.62, 13.2, 10.62, 7.25, 'north'),
    'north-west': (5.73, 10.5, 5.73, 7.25, 'north'),
    'deck-north': (15.75, -13.5, 13, -7.24, 'signets', 'south', 'press'),
    'alley': (16.69, -22.58, 12.49, -7.24, 'signets', 'south', 'wheels', 'press'),
}
LABELS = ('medics', 'wheels', 'press', 'signets', 'south', 'north')
REGION = """(id,x,y,z)=>{
  if(z< -9)return 'wheels';
  if(x>17)return 'medics';
  if(z>7)return 'north';
  if(z> -7)return 'press';
  return y>1?'signets':'south';
}"""


def obstruction(aim):
    hit = aim['pulseHit']
    if not hit:
        return None
    if hit['faces']:
        face, = hit['faces']
        return face['index']
    # Both inclines and the level deck carry the same track.
    assert 14.55 <= hit['x'] <= 16.95 and -17 <= hit['z'] <= -10
    return 'deck'


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz, *sites) in CLOSE.items():
        camera = dict(id='spokeline-camera', x=x, y=1.4 if name == 'deck-north' else 0, z=z,
                      yaw=math.atan2(tx-x, tz-z), crouching=name == 'north-west')
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=sites[0])
    source = load(nav / f'{edition}-frostwheel-contact.json')
    assert source['world'] == 'montreal' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        selected = CONTACT.get((pair, assignment))
        if not selected:
            continue
        frames = seq[:max(selected)+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, expected in selected.items():
                camera, aim = actor(frames[tick][side]), frames[tick][ray]
                key = f"{assignment}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                hit = obstruction(aim)
                assert hit == (expected[side] if isinstance(expected, dict) else expected)
                assert aim['pulseReaches'] == aim['torsoSight'] == (hit is None)
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'],
                                    pair=pair, held=False, pulse=aim['pulseReaches'],
                                    sight=aim['torsoSight'], hit=[] if hit is None else [hit])
    assert len(poses) == len(CLOSE) + 2 * sum(map(len, CONTACT.values()))
    return poses, details


def required(name, row):
    if 'site' in row:
        return list(CLOSE[name][4:])
    # Both teams pass the relief strip. The south signets remain visible
    # above the crossing while the stretcher drops behind Amber on approach.
    cues = ['wheels']
    if row['seat'].startswith('c'):
        return cues + ['signets', 'south']
    if row['seat'] == 'a2':
        if row['tick'] <= 495:
            cues.append('medics')
        if 435 <= row['tick'] <= 511:
            cues.append('press')
    return cues


def check(before, after, nav, output):
    cue_gallery(before, after, nav, output, world='montreal', release='spokeline',
                meshes=['spokeline-cues'], prefix='sp', labels=LABELS, region=REGION,
                cameras=views, requirements=required)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
