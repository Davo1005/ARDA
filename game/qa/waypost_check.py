"""Compare marked routes through Opal's bridgehouse at three pairs of opposing starts."""
import argparse
import math
from pathlib import Path

from lampline_check import GAIT, actor, load, query
from vellum_check import cue_gallery

# Block on impact, or None for a clear shot. Both assignments exercise the
# same transitions independently, including both one-tick gaps on C8/A3.
CONTACT = {
    'c8a3': {104: 26, 105: None, 106: 30, 111: 30, 112: None, 113: 1},
    'c8a8': {42: None, 43: None, 44: 30},
    'c6a7': {388: 26, 389: None, 390: 30},
}

# Pose X/Z, target X/Z and required region. View the high panels across the
# approach and the wayposts at crouched eye height to include their bases.
CLOSE = {
    'portal-south': (0, -24, 0, -14, 'south'),
    'portal-north': (0, 24, 0, 14, 'lintel'),
    'east-south-2x': (4.3, -32.4, 4.3, -14, 'south'),
    'east-north-2x': (4.3, 32.4, 4.3, 14, 'north'),
    'west-north-2x': (-4.3, 32.4, -4.3, 14, 'north'),
    'lockers': (-4, 20.82, -4, 15.875, 'lockers'),
    'wall-east': (1, 0, 5.8, 0, 'hall'),
    'wall-west': (-1, 5.5, -5.8, 5.5, 'hall'),
    'post-south': (.9, -9.76, .9, -6, 'centrePost'),
    'post-north': (.9, -2.24, .9, -6, 'centrePost'),
    'post-exit': (-.125, 31.51, -.125, 27.75, 'outerPosts'),
    'post-west': (-4.13, -27.625, -.375, -27.625, 'outerPosts'),
    'south-return': (-3.4, -30.78, -1.26, -26.98, 'outerPosts'),
}
LABELS = ('south', 'north', 'lintel', 'lockers', 'centrePost', 'outerPosts', 'hall')
REGION = """(id,x,y,z)=>{
  if(Math.abs(z)>26)return 'outerPosts';
  if(z< -13)return 'south';
  if(z>15)return 'lockers';
  if(z>13)return Math.abs(x)<2?'lintel':'north';
  return Math.abs(x)>4?'hall':'centrePost';
}"""


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz, cue) in CLOSE.items():
        camera = dict(id='opal-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z),
                      crouching=name.startswith(('post-', 'lockers')), magnify=name.endswith('-2x'))
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=cue)
    source = load(nav / f'{edition}-opal-contact.json')
    assert source['world'] == 'opal-viaduct' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    tested = set()
    for race in source['assignments']:
        seq = race['samples']
        pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
        if pair not in CONTACT:
            continue
        code = (race['cyanMark'] + race['amberMark']).lower()
        tested.add((pair, code))
        frames = seq[:max(CONTACT[pair])+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, block in CONTACT[pair].items():
                frame = frames[tick]
                camera, aim = actor(frame[side]), frame[ray]
                key = f"{code}-{camera['id']}-aim-{tick}"
                assert key not in poses, key
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                assert aim['pulseReaches'] == aim['torsoSight'] == (block is None)
                hit = [w['index'] for w in (aim['pulseHit'] or {}).get('faces', [])]
                assert hit == ([] if block is None else [block])
                details[key] = dict(tick=tick, assignment=code, seat=camera['id'], pair=pair,
                                    pulse=aim['pulseReaches'], sight=aim['torsoSight'], hit=hit)
    assert tested == {(pair, code) for pair in CONTACT for code in ('ab', 'ba')}
    assert len(poses) == len(CLOSE) + 4 * sum(map(len, CONTACT.values()))
    return poses, details


def required(name, row):
    if 'site' in row:
        return [row['site']]
    if row['pair'] == 'c8a8':
        # The distant centre post is 37 m from A8. Judge the nearer
        # single punch and outside panels on this straight approach.
        if row['seat'] == 'a8':
            return ['north', 'lintel', 'lockers', 'outerPosts']
        return ['south', 'centrePost']
    if row['seat'].startswith('c'):
        # C8 is east of the outer post. Only the west end carries a stamp.
        return ['south', 'hall', 'centrePost']
    return ['north', 'lintel', 'lockers', 'hall', 'centrePost']


def check(before, after, nav, output):
    cue_gallery(before, after, nav, output, world='opal-viaduct', release='waypost',
                meshes=['waypost-cues'], prefix='wp', labels=LABELS, region=REGION,
                cameras=views, requirements=required)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
