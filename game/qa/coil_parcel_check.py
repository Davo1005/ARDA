"""Follow the winged locker seal through both faces of the return slot."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    door:{x:.125,z:-18.9,yaw:Math.PI},back:{x:.125,z:-24.1,yaw:0},
    courier:{x:2.33,z:-19.32,yaw:-2.35},machine:{x:-1.76,z:-23.56,yaw:.74},
    start:{x:3.6,z:-18.4,yaw:0},old:{x:0,z:-19,yaw:0},shelf:{x:4,z:-12,yaw:Math.PI},
    view:{x:.125,z:-17.7,yaw:Math.PI},rear:{x:.125,z:-25.45,yaw:0},
    turn:{x:3.6,z:-18.4,yaw:-2.3},truck:st[0],approach:st[1],array:st[2],return:t.returnCrossing(k,s)};"""

GEOMETRY = """const shapes={};
  for(const m of s.meshes){
    if(!['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-screen-4'].includes(m.id))continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[m.id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(m.id.startsWith('frontline-screen') && bounds.some(([lo,hi],i)=>lo<(i===1?0:-.5)||hi>(i===1?1:.5)))throw Error('Moved panel '+m.id);
  }
  if(Object.keys(shapes).length!==4)throw Error('Missing bank or return box');
"""

TAGS = """const tags=['wing','seal','stub','optic','teeth'];"""
SELECT = """if(!['frontline-screen-0','frontline-screen-4'].includes(m.id))return m;
      const names={mailFlight:'wing',mailFoil:'seal',mailStub:'stub',mailOptic:'optic',mailTooth:'teeth'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('start', 'shelf'):
        tags = ['wing', 'seal']
    elif name in ('door', 'view', 'courier', 'turn'):
        tags = ['wing', 'seal', 'stub']
    elif name in ('back', 'rear', 'machine'):
        tags = ['optic', 'teeth', 'stub']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='tokyo', title='Coil Market', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[(), (), ('start', 'shelf'), (), (), (), ('door', 'back')],
                      edges={}, validate=validate, filename='parcel.json',
                      method='Use identical poses on both releases. Read the winged stamp on the bank '
                             'and return slot, the torn receipt and the opposing sorter lens and teeth.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
