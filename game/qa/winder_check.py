"""Compare Coil Market's low rack guard and the two prints on the return locker."""
import argparse
import json
from collections import Counter
from pathlib import Path

from coil_parcel_check import GEOMETRY, validate as check_parcel
from equipment_comparison import compare_equipment


GUARD = dict(x=2.078, z=-16.29, w=.044, d=.17, h=.94)
CAMERAS = """const poses={
  crane:{x:.05,z:-17.55,yaw:Math.PI-Math.atan2(.075,3.95),lowPanel:true},
  sorter:{x:.05,z:-25.45,yaw:Math.atan2(.075,3.95),lowPanel:true},
  guard:{x:.82,z:-18.24,yaw:Math.atan2(1.258,1.95),lowPanel:true},
  aisle:{x:1.6,z:-19.6,yaw:0},
  door:{x:.125,z:-18.9,yaw:Math.PI},back:{x:.125,z:-24.1,yaw:0},
  start:{x:3.6,z:-18.4,yaw:0},shelf:{x:4,z:-12,yaw:Math.PI},
  courier:{x:2.33,z:-19.32,yaw:-2.35},machine:{x:-1.76,z:-23.56,yaw:.74},
  truck:st[0],approach:st[1],array:st[2],return:t.returnCrossing(k,s)};"""

SHAPES = GEOMETRY + """
  const guard=s.meshes.find(m=>m.id==='frontline-screen-5');
  if(guard){
    const pose=s.instances.find(i=>i.mesh===guard.id),b=s.frontline.cover[7];
    if(pose.position[0]!==b.x || pose.position[2]!==b.z || pose.position[1]!==0 ||
       pose.rotationY!==Math.PI/2 || pose.scale.some((v,i)=>v!==[b.d,b.h,b.w][i]))
      throw Error('Rack guard detached from server cover');
    const bounds=[0,1,2].map(j=>[Math.min(...guard.vertices.map(v=>v[j])),Math.max(...guard.vertices.map(v=>v[j]))]);
    if(bounds.some(([lo,hi],i)=>Math.abs(lo-(i===1?0:-.5))>1e-9 || Math.abs(hi-(i===1?1:.5))>1e-9))
      throw Error('Rack guard extends outside the frame');
    shapes[guard.id]={bounds,position:pose.position,scale:pose.scale};
  }
"""
TAGS = """const tags=['wing','seal','stub','optic','teeth','print','guard'];"""
SELECT = """if(!['frontline-screen-0','frontline-screen-4','frontline-screen-5'].includes(m.id))return m;
      const names={mailFlight:'wing',mailFoil:'seal',mailStub:'stub',mailOptic:'optic',mailTooth:'teeth'};
      const faces=m.faces.map(f=>{
        let tag=names[f.material];
        if(m.id==='frontline-screen-5')tag='guard';
        if(m.id==='frontline-screen-4' &&
           f.indices.every(i=>Math.abs(Math.abs(m.vertices[i][2])*.65-.2991)<1e-7))tag='print';
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    check_parcel(mode, row, issues)
    tag = {'crane': 'print', 'sorter': 'print', 'guard': 'guard'}.get(row['name'])
    if tag and row[tag] < 4:
        issues.append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check_damage(path, views):
    """Reject either a missed crouching case or any unplanned change of victim."""
    damage = json.loads(path.read_bytes())
    assert damage['world'] == 'tokyo' and damage['comparison']['passed']
    assert [a['metres'] for a in damage['aims'][100:105]] == [.39, .40, .41, .42, .43]
    assert abs(damage['aims'][16]['metres'] - .432) < 1e-9

    def outcomes(edition):
        data = damage[edition]
        assert data['mapRevision'] == views[edition] and data['acceptedShots'] == 137776
        assert all(f['interveningHits'] == 0 for f in data['fixtures'])
        return {(row['fixture'], tuple(sorted(row['pose'].items())), row['victim'], i)
                for row in data['damage'] for i in row['aimIndices']}

    old, new = outcomes('before'), outcomes('after')
    assert not new - old
    removed = old - new
    assert Counter(shot[0] for shot in removed) == {
        'uniformWayfinder': 12, 'uniformFitter': 12, 'mixedMarket': 108, 'isolatedPair': 12}
    for _, pose, victim, index in removed:
        p = dict(pose)
        assert (p['shooter'], p['target'], victim) == ('a2', 'c2', 'c2')
        assert p['targetCrouched'] and index in (16, 100, 101, 102, 103, 104)


def check(before_url, after_url, output, damage=None):
    compare_equipment(before_url, after_url, output, world='tokyo', title='Coil Market', weather='rain',
                      cameras=CAMERAS, geometry=SHAPES, tags=TAGS, select=SELECT,
                      pairs=[(), (), ('start', 'shelf'), (), (), (), ('door', 'back')],
                      edges={}, validate=validate, filename='winder.json', added_cover=[GUARD],
                      method='Check the crane and sorter print against the original drawer, the winged seal, '
                             'scanner, return slip and rack guard. Compare both sides to a solid guard control.')
    if damage:
        check_damage(damage, json.loads((output / 'winder.json').read_bytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--damage', type=Path, help='Output from BotNavigationChecks --winder-damage')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, args.damage)
