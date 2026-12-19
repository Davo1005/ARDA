"""Follow the water run between the quay market and the two timber approaches."""
import argparse
import math
from pathlib import Path

from lampline_check import GAIT, actor, load, query
from vellum_check import cue_gallery

# Both mark assignments reach the same three corners at these ticks.
# 84 is the scan receiver and 5 is the lower east wall of the market.
CONTACT = {
    'c1a6': {560: None, 561: 84, 562: 84, 563: 84, 564: 84, 565: 84, 566: None},
    'c6a3': {548: 84, 549: None, 550: None},
    'c5a5': {96: 5, 97: None, 98: None},
}

# Camera and target X/Z. The first shot of each mural comes from above
# or beyond the lane. The last seven include retained equipment and the basin.
CLOSE = {
    'pour': (19.75, -4.75, 7.25, -4.15, 'pour', 'basin'),
    'pour-shoulder': (14.7, -8.55, 7.25, -4.15, 'pour'),
    'pour-near': (14.04, -4.15, 7.25, -4.15, 'pour'),
    'skiff': (21, -12.6, 21, 2.5, 'skiff', 'south', 'basin'),
    'skiff-shoulder': (27.31, -8.96, 21, 2.5, 'skiff', 'south'),
    'skiff-near': (21, -4.75, 21, 2.5, 'skiff', 'basin'),
    'south': (19.75, -13.88, 19.75, -4.75, 'south', 'skiff', 'basin'),
    'south-shoulder': (14.11, -11.8, 19.75, -6.13, 'south', 'skiff', 'basin'),
    'south-near': (19.75, -9.78, 19.75, -6.13, 'south', 'skiff'),
    'north': (19.75, 1.61, 19.75, -4.75, 'north', 'basin'),
    'north-shoulder': (24.4, 1.82, 19.75, -3.37, 'north', 'pour'),
    'north-near': (19.75, -.1, 19.75, -3.37, 'north'),
    'lane-south': (9.61, -13.42, 9.61, 1, 'pour', 'skiff'),
    'lane-north': (9.26, 9.79, 9.26, -3, 'pour', 'north'),
    'sacks': (-4.839, -19.952, -5, -17),
    'patches': (-2.65, -13.8, -4.311, -17, 'basin'),
    'receiver-west': (8.12, -.5, 11.5, -.5, 'skiff', 'basin'),
    'receiver-east': (15.84, -.5, 11.5, -.5, 'pour'),
    'carrier': (31, -23, 31+math.sin(2.495), -23+math.cos(2.495), 'basin'),
    'basin': (34.63, -28.1, 45.6, -28.1, 'basin'),
    'market-south': (0, -19.38, 0, -8.25),
}
LABELS = ('pour', 'skiff', 'south', 'north', 'basin')
EXISTING = {'spindle-basin': ['capeArt-' + name for name in
                             ('tidalWater', 'wetStone', 'quayStone', 'dustyIron', 'rail', 'oxide')]}
REGION = """(id,x,y,z)=>{
  if(id==='spindle-basin')return 'basin';
  if(x<8)return 'pour';
  if(z>2)return 'skiff';
  return z< -4.75?'south':'north';
}"""

# Backgrounds can change behind these four objects. Compare the actual
# geometry, placed instances and material colours in the matched camera log.
RETAINED = """async ()=>{
    const {meshes,instances,materials}=view.scene;
    const retained={};
    for(const id of ['salvage','foundry','crossing','horizon']){
        const mesh=meshes.find(m=>m.id==='frontline-'+id);
        const placed=instances.filter(i=>i.mesh===mesh.id);
        if(!placed.length)throw Error('No placement for '+id);
        const shades=[...new Set(mesh.faces.map(f=>f.material))].map(k=>[k,materials[k].color]);
        const bytes=new TextEncoder().encode(JSON.stringify([mesh.vertices,mesh.faces,placed,shades]));
        const hash=await crypto.subtle.digest('SHA-256',bytes);
        retained[id]=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
    }
    return retained;
}"""


def views(page, nav, edition, revision):
    poses, details = {}, {}
    if edition == 'after':
        # Independently check the navigation marks against the painter's face ranges.
        page.evaluate("""()=>{
            const m=view.scene.meshes.find(m=>m.id==='spindle-tidemark');
            if(!m.groups || m.groups.north!==m.faces.length)throw Error('Missing Tidemark group');
            const region=""" + REGION + """;
            let first=0;
            for(const label of ['pour','skiff','south','north']){
                const stop=m.groups[label];
                if(!(stop>first))throw Error('Empty '+label);
                for(let i=first;i<stop;i++){
                    const f=m.faces[i];
                    const center=a=>f.indices.reduce((n,j)=>n+m.vertices[j][a],0)/f.indices.length;
                    if(region(m.id,...[0,1,2].map(center))!==label)throw Error('Misplaced '+label);
                }
                first=stop;
            }
        }""")
    for name, (x, z, tx, tz, *sites) in CLOSE.items():
        camera = dict(id='tidemark-camera', x=x, y=1.25 if name in ('pour', 'skiff-near') else 0, z=z,
                      yaw=math.atan2(tx-x, tz-z), crouching=name in ('south-near', 'north-near'))
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=sites[0] if sites else name)
    retained = page.evaluate(RETAINED)
    for name, item in [('sacks', 'salvage'), ('patches', 'salvage'), ('receiver-west', 'foundry'),
                       ('receiver-east', 'foundry'), ('carrier', 'horizon'), ('south', 'crossing')]:
        details[name]['retained'] = retained[item]
    source = load(nav / f'{edition}-spindle-contact.json')
    assert source['world'] == 'cape-town' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        selected = CONTACT.get(pair)
        if not selected:
            continue
        assert assignment in ('ab', 'ba')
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
                hit = [face['index'] for face in (aim['pulseHit'] or {}).get('faces', [])]
                assert hit == ([] if expected is None else [expected])
                assert aim['pulseReaches'] == aim['torsoSight'] == (expected is None)
                # The rectangular pulse blocker includes the sloped ends of
                # the receiver. A blocked centre ray can leave the rival visible.
                impact = [aim['pulseHit'][a] for a in 'xyz'] if hit else None
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'],
                                    pair=pair, held=False, pulse=aim['pulseReaches'],
                                    sight=aim['torsoSight'], hit=hit, impact=impact,
                                    nativeTarget=[frames[tick][other][a] for a in 'xyz'])
    assert len(poses) == len(CLOSE) + 4 * sum(map(len, CONTACT.values()))
    return poses, details


def required(name, row):
    if 'site' in row:
        return list(CLOSE[name][4:])
    # Looking east from A6 and A5, the new water is visible beyond the
    # obstacles. Neither camera can see an entire mural.
    return {'c1': ['pour'], 'a6': ['basin'], 'c6': ['skiff', 'south'],
            'a3': ['pour'], 'c5': ['skiff'], 'a5': ['basin']}[row['seat']]


def check(before, after, nav, output):
    cue_gallery(before, after, nav, output, world='cape-town', release='tidemark',
                meshes=['spindle-tidemark', 'spindle-basin'], prefix='tm', labels=LABELS, region=REGION,
                cameras=views, requirements=required, existing=EXISTING)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
