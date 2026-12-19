"""Check the ninth tray and its surrounding murals on both Rain Gardens approaches."""
import argparse
import math
from pathlib import Path

from lampline_check import GAIT, actor, load, query
from vellum_check import SETUP, cue_gallery

# Block on impact, or None for a clear pulse. Preserve the full four-tick
# opening as well as the single-tick glimpses between the two cabinets.
SPLIT = {213: 16, 214: None, 215: 17}
CONTACT = {
    ('c8a7', 'ab'): {
        423: 17, 424: None, 425: None, 426: None, 427: None, 428: 17,
        441: 17, 442: None, 443: None, 466: None, 467: None, 468: 17,
        561: 17, 562: None, 563: None,
    },
    ('c8a7', 'ba'): {269: 17, 270: None, 271: None},
    ('c2a3', 'ab'): SPLIT,
    ('c2a3', 'ba'): SPLIT,
    ('c5a3', 'ba'): {489: 17, 490: None, 491: 17},
}

# Camera X/Z, target X/Z and the foreground cue. Stay north of the
# scanner for the east view so both ends of the long rail fit in frame.
CLOSE = {
    'ninth-west': (-21.61, 11.25, -17.375, 11.25, 'ninth'),
    'ninth-east': (-13.28, 13.05, -17.375, 11.25, 'ninth'),
    'ninth-south': (-17.375, 5.38, -17.375, 11.25, 'ninth'),
    'ninth-north': (-17.375, 17.12, -17.375, 11.25, 'ninth'),
    'crest': (-20.73, 4.95, -14.25, 4.95, 'crest'),
    'eye': (-11, 22.8, -11, 8.25, 'eye'),
    'hummingbird': (-5.5, 22.8, -5.5, 8.25, 'hummingbird'),
    'cosmos': (1.1, 22.8, 1.1, 8.25, 'cosmos'),
    'field': (-12.56, 23.49, -17.376, 11.25, 'eye'),
    'partition': (-6.61, -3.7, -.25, -3.7, 'partition'),
    'partition-2x': (-12.69, .31, -.25, -3.7, 'partition'),
    'bend': (-24.35, 18.39, -19.4, 14.5, 'stones'),
    'path': (-20.5, -.5, -18.156, 14.5, 'stones'),
}
LABELS = ('ninth', 'crest', 'eye', 'hummingbird', 'cosmos', 'partition', 'stones')
REGION = """(id,x,y,z)=>{
  if(y<.09)return 'stones';
  if(x< -16)return 'ninth';
  if(x< -14.2)return 'crest';
  if(z<1)return 'partition';
  if(x< -8.6)return 'eye';
  return x< -2.2?'hummingbird':'cosmos';
}"""


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz, cue) in CLOSE.items():
        camera = dict(id='rain-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z),
                      crouching=name.startswith('ninth-'), magnify=name.endswith('-2x'))
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=cue)
    source = load(nav / f'{edition}-rain-contact.json')
    assert source['world'] == 'rain-gardens' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    tested = set()
    for race in source['assignments']:
        seq = race['samples']
        pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
        code = (race['cyanMark'] + race['amberMark']).lower()
        sample = CONTACT.get((pair, code))
        if not sample:
            continue
        tested.add((pair, code))
        frames = seq[:max(sample)+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, block in sample.items():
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
    assert tested == set(CONTACT)
    assert len(poses) == len(CLOSE) + 2 * sum(map(len, CONTACT.values()))
    if edition == 'after':
        check_details(page, poses, details)
    return poses, details


# A visible rail alone should not hide a failed end stamp. Check the gold
# inside the three-bar badge at A7's longest sightlines. On the walking
# approach, label each of the five stone fans independently.
FINE_REGION = """(id,x,y,z)=>{
  if(y<.09)return String(Math.round((z-4.2)/2.7)+1);
  return x< -16 && y>1.1 && y<1.6?'stamp':'other';
}"""
FINE_MASKS = """({poses,webgl})=>{
  const counts={}, reads={};
  for(const pass of [null,'black','tags']){
    setPass(webgl,pass);
    for(const [name,pose] of Object.entries(poses)){
      draw(pose);
      const pixels=view.ctx.getImageData(0,0,1280,720).data;
      if(!pass){reads[name]={pixels};continue;}
      if(pass==='black'){reads[name].black=pixels;continue;}
      const {pixels:rgb,black}=reads[name];
      const result=counts[name]=[0,0,0,0,0,0];
      for(let i=0;i<pixels.length;i+=4){
        const tag=(pixels[i]-black[i]>48?1:0)|(pixels[i+1]-black[i+1]>48?2:0)|
                  (pixels[i+2]-black[i+2]>48?4:0);
        if(tag>0 && tag<6)result[tag-1]++;
        if(tag===6 && rgb[i]>110 && rgb[i+1]>70 && rgb[i+2]<75)result[5]++;
      }
    }
  }
  setPass(true,null);
  return counts;
}"""


def check_details(page, poses, details):
    sample = {k: p for k, p in poses.items() if k == 'path' or details[k].get('seat') == 'a7'}
    page.evaluate(SETUP.replace('/* REGION */', FINE_REGION), dict(
        poses=sample, world='rain-gardens', ids=['dewmark-cues'], prefix='dw',
        labels=['1', '2', '3', '4', '5', 'stamp', 'other'], existing={}))
    for webgl in (True, False):
        counts = page.evaluate(FINE_MASKS, dict(poses=sample, webgl=webgl))
        stones = counts.pop('path')[:5]
        gold = min((v[5], k) for k, v in counts.items())
        print('WebGL' if webgl else 'Canvas', 'stone pixels', stones, 'minimum gold', gold, flush=True)
        assert min(stones) >= 128 and gold[0] >= 32


def required(name, row):
    if name == 'bend':
        return ['ninth', 'crest', 'eye', 'hummingbird', 'cosmos', 'stones']
    if name == 'path':
        return ['ninth', 'stones']
    if name == 'field':
        return ['ninth', 'eye', 'stones']
    if name == 'hummingbird':
        return ['eye', 'hummingbird', 'cosmos']
    if 'site' in row:
        return [row['site']]
    if row['seat'].startswith('a'):
        # At 269–271 the outer rim of the bird panel is just in frame.
        # Only demand that panel when its blue drops are in view.
        cues = ['eye', 'ninth', 'stones']
        if row['seat'] != 'a7' or row['assignment'] == 'ab':
            cues.append('hummingbird')
        return cues
    if row['seat'] == 'c2':
        return ['ninth', 'crest']
    # C8 on A looks along the stepping stones, away from the west wall.
    if row['seat'] == 'c8' and row['assignment'] == 'ab':
        return ['ninth', 'stones']
    return ['ninth', 'crest', 'stones']


def check(before, after, nav, output):
    cue_gallery(before, after, nav, output, world='rain-gardens', release='dewmark',
                meshes=['dewmark-cues'], prefix='dw', labels=LABELS, region=REGION,
                cameras=views, requirements=required)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
