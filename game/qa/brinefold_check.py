"""Photograph both approaches to the salt register and the west face of the crossing."""
import argparse
import math
from pathlib import Path

from lampline_check import GAIT, actor, load, query
from vellum_check import cue_gallery

# Expected obstruction on the specified tick, or None for a clear pulse.
CONTACT = {
    ('a3', 'ab', False): {235: 14, 236: None, 263: None, 264: 18, 375: 18, 376: None},
    ('a3', 'ba', False): {412: 18, 413: None, 517: None, 518: 'deck', 554: 'deck', 555: None},
    ('a2', 'ba', False): {267: 18, 268: None, 313: None, 314: None},
    ('a2', 'ba', True): {267: 18, 268: 18, 313: 18, 314: None},
}

# Camera X/Z, target X/Z and required paint. The dish shot looks west
# from the raised deck over the cabinets to the archive's two portals.
CLOSE = {
    'wall': (18.76, 0, 12.3, 0, 'wall'),
    'dish': (37, 1, 12.3, 0, 'wall'),
    'drawers-west': (21.23, -7.5, 26.5, -7.5, 'drawerEnd'),
    'drawers-east': (31.56, -7.5, 26.5, -7.5, 'drawerEnd'),
    'drawers-south': (26.6, -12.5, 26.5, -7.5, 'drawers'),
    'drawers-north': (26.6, -2.5, 26.5, -7.5, 'drawers'),
    'case-west': (25.84, -6.15, 30.51, -6.15, 'caseEnd'),
    'case-east': (36.7, -6.15, 30.51, -6.15, 'caseEnd'),
    'case-south': (30.57, -10.49, 30.5, -6.15, 'case'),
    'case-north': (30.57, -1.95, 30.5, -6.15, 'case'),
    'deck': (31.16, 1, 35.625, 1, 'deck'),
    'fox': (32.34, 7.5, 28.434, 7.5, 'fox'),
}
LABELS = ('wall', 'case', 'drawers', 'caseEnd', 'drawerEnd', 'deck', 'fox')
REGION = """(id,x,y,z)=>{
  if(x<15)return 'wall';
  if(x>34)return 'deck';
  if(z>6)return 'fox';
  // Include the fox's nose on the new low end strip, just above the plinth.
  const end=y>.24 && y<1.52;
  if(z< -7)return end?'drawerEnd':'drawers';
  return end?'caseEnd':'case';
}"""


def obstruction(aim):
    hit = aim['pulseHit']
    if not hit:
        return None
    if hit['faces']:
        block, = hit['faces']
        return block['index']
    # The wedge and deck are walking surfaces without a wall index.
    assert 35.625 <= hit['x'] <= 38.375 and -4 <= hit['z'] <= 6
    return 'deck'


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz, cue) in CLOSE.items():
        camera = dict(id='salt-camera', x=x, y=1.25 if name == 'dish' else 0, z=z,
                      yaw=math.atan2(tx-x, tz-z),
                      crouching=name in ('drawers-west', 'drawers-east', 'case-west'))
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=cue)
    for run in ('contact', 'parked'):
        held = run == 'parked'
        source = load(nav / f'{edition}-salt-{run}.json')
        assert source['world'] == 'salt-archive' and source['tickRate'] == 60
        assert source['mapRevision'] == revision
        for race in source['assignments']:
            seq = race['samples']
            amber = seq[0]['amber']['id']
            assignment = (race['cyanMark'] + race['amberMark']).lower()
            selected = CONTACT.get((amber, assignment, held))
            if not selected or seq[0]['cyan']['id'] != 'c5':
                continue
            frames = seq[:max(selected)+1]
            assert all(f['tick'] == i for i, f in enumerate(frames))
            if held:
                # The parked trace repeats the last advancing A2 sample.
                # Present the fixed position without a running gait.
                stop = frames[239]['amber']
                for frame in frames[240:]:
                    assert all(frame['amber'][k] == stop[k] for k in ('x', 'y', 'z', 'yaw'))
                    frame['amber']['isMoving'] = False
            for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
                targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
                presented = page.evaluate(GAIT, targets)
                for tick, expected in selected.items():
                    camera, aim = actor(frames[tick][side]), frames[tick][ray]
                    key = f"{assignment}-{camera['id']}-{'held' if held else 'aim'}-{tick}"
                    assert key not in poses
                    poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                    hit = obstruction(aim)
                    assert hit == expected and aim['pulseReaches'] == aim['torsoSight'] == (hit is None)
                    details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'],
                                        pair='c5'+amber, held=held, pulse=aim['pulseReaches'],
                                        sight=aim['torsoSight'], hit=[] if hit is None else [hit])
    assert len(poses) == len(CLOSE) + 2 * sum(map(len, CONTACT.values()))
    return poses, details


def required(name, row):
    if 'site' in row:
        return [row['site']]
    if row['seat'] == 'a2':
        return ['case', 'caseEnd']
    if row['seat'] == 'a3' or row['tick'] <= 264:
        return ['case', 'drawers']
    if row['tick'] >= 517:
        # C5 has turned north and can no longer see the register.
        return ['deck', 'fox']
    return ['case', 'deck'] if row['tick'] >= 375 else ['case']


def check(before, after, nav, output):
    cue_gallery(before, after, nav, output, world='salt-archive', release='brinefold',
                meshes=['brinefold-cues'], prefix='bf', labels=LABELS, region=REGION,
                cameras=views, requirements=required)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Native contact and parked records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
