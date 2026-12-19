"""Follow the Cloudbell pressure cues at the north corner and the six-tick cabinet gap."""
import argparse
import math
from pathlib import Path

from lampline_check import GAIT, actor, load, query
from vellum_check import cue_gallery

# Expected pulse obstruction by tick. A7 is still advancing through the
# second opening in both traces, so the contact sequence suffices for A7.
CONTACT = {
    ('c6a6', 'ab', False): {949: 5, 950: None},
    ('c6a6', 'ba', False): {940: 5, 941: None},
}
for marks in ('ab', 'ba'):
    CONTACT['c6a6', marks, True] = {953: 5, 954: None}
    CONTACT['c6a4', marks, False] = {952: 5, 953: None, 954: None}
    CONTACT['c6a4', marks, True] = {952: 5, 953: 5, 954: None}
    CONTACT['c6a7', marks, False] = {
        279: 18, **dict.fromkeys(range(280, 286)), 286: 3, 1005: 5, 1006: None,
    }

# Camera and target X/Z. The ramp overlooks the plinth from the raised walkway.
CLOSE = {
    'west': (-18.88, 5.85, -12.2, 5.85, 'west'),
    'west-plinth': (-16, 7.83, -12.2, 7.83, 'west'),
    'northwest': (-17.7, 15.06, -12.08, 8.99, 'butterfly'),
    'ramp': (-5, 19.875, -10, 9.2, 'butterfly'),
    'north': (0, 26.8, 0, 9.2, 'gauges'),
    'butterfly': (-10.98, 13.25, -10.98, 9.02, 'butterfly'),
    'wheel': (-3.66, 13.25, -3.66, 9.02, 'wheel'),
    'gauges': (3.66, 13.25, 3.66, 9.02, 'gauges'),
    'clamp': (10.98, 13.25, 10.98, 9.02, 'clamp'),
    'east': (18, 7.6, 12.2, 7.6, 'east'),
    'east-portal': (23.86, 2.37, 12.2, 3.1, 'east'),
    'pressure-north': (15.875, 9.75, 15.875, 4.875, 'pressure'),
}
LABELS = ('west', 'butterfly', 'wheel', 'gauges', 'clamp', 'east', 'pressure')
# Each north pane includes its corresponding section of the stone base.
REGION = """(id,x,y,z)=>{
  if(x>14)return 'pressure';
  if(x< -12)return 'west';
  if(x>12)return 'east';
  return x< -7.32?'butterfly':x<0?'wheel':x<7.32?'gauges':'clamp';
}"""


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz, cue) in CLOSE.items():
        camera = dict(id='petal-camera', x=x, y=1.15 if name == 'ramp' else 0, z=z,
                      yaw=math.atan2(tx-x, tz-z), crouching=False)
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=cue)
    for run in ('contact', 'parked'):
        held = run == 'parked'
        source = load(nav / f'{edition}-cloudbell-{run}.json')
        assert source['world'] == 'cloudbell-conservatory' and source['tickRate'] == 60
        assert source['mapRevision'] == revision
        for race in source['assignments']:
            seq = race['samples']
            pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
            assignment = (race['cyanMark'] + race['amberMark']).lower()
            selected = CONTACT.get((pair, assignment, held))
            if not selected:
                continue
            frames = seq[:max(selected)+1]
            assert all(f['tick'] == i for i, f in enumerate(frames))
            if held:
                # The parked trace repeats the last advancing sample. End the running gait.
                last = {'c6a6': 885, 'c6a4': 950}[pair]
                stop = frames[last]['amber']
                for frame in frames[last+1:]:
                    assert all(frame['amber'][k] == stop[k] for k in ('x', 'y', 'z', 'yaw'))
                    frame['amber']['isMoving'] = False
            for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
                targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
                presented = page.evaluate(GAIT, targets)
                for tick, expected in selected.items():
                    camera, aim = actor(frames[tick][side]), frames[tick][ray]
                    key = f"{assignment}-{pair}-{camera['id']}-{'held' if held else 'aim'}-{tick}"
                    assert key not in poses
                    poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                    hit = [face['index'] for face in (aim['pulseHit'] or {}).get('faces', [])]
                    assert hit == ([] if expected is None else [expected])
                    assert aim['pulseReaches'] == aim['torsoSight'] == (expected is None)
                    details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'],
                                        pair=pair, held=held, pulse=aim['pulseReaches'],
                                        sight=aim['torsoSight'], hit=hit)
    assert len(poses) == len(CLOSE) + 2 * sum(map(len, CONTACT.values()))
    return poses, details


def required(name, row):
    if name in ('north', 'northwest'):
        return ['butterfly', 'wheel', 'gauges', 'clamp'] + (['west'] if name == 'northwest' else [])
    if name == 'ramp':
        return ['butterfly', 'wheel']
    if name == 'east':
        return ['east', 'pressure']
    if 'site' in row:
        return [row['site']]
    if row['seat'] == 'c6':
        # C6 sees only the edge of the handplate at the second A7 opening.
        return ['west']
    if row['seat'] == 'a7':
        return ['east', 'pressure'] if row['tick'] <= 286 else ['butterfly', 'wheel', 'gauges']
    return ['butterfly', 'wheel']


def check(before, after, nav, output):
    cue_gallery(before, after, nav, output, world='cloudbell-conservatory', release='petal',
                meshes=['petal-cues'], prefix='pt', labels=LABELS, region=REGION,
                cameras=views, requirements=required)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Native contact and parked records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
