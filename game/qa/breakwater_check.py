"""Trace the tug's last load of water from the stern pump to the battery bank."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-4.05,y:0,z:-3.125,yaw:Math.PI,lowPanel:true},
    reserve:t.machineLog(k,s),south:{x:-2.62,y:0,z:-.63,yaw:0,lowPanel:true},
    locker:t.coverView(k,s),rear:{x:-4.85,y:0,z:.6,yaw:Math.PI},
    departure:st[0],approach:st[1],bank:st[2],return:t.returnCrossing(k,s),
    pump:{x:-9.1,y:0,z:-5,yaw:-2.95},feed:{x:5,y:0,z:-10.1,yaw:-.8,detailHeight:2.1},
    quay:{x:13.5,y:0,z:-14.1,yaw:-1.57,detailHeight:3.25},
    tank:{x:-10,y:0,z:13.4,yaw:Math.PI,detailHeight:4.35}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-folio']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['needle','charge','cord','wheel','stack','hose','water'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-folio'].includes(m.id))return m;
      const names={ddNeedle:'needle',ddCord:'cord',ddPump:'wheel',ddGold:'stack',ddHose:'hose',
                   flLamp:m.id==='frontline-foundry'?'charge':'water'};
      const faces=m.faces.map(f=>{
        const label=names[f.material];
        if(!label)return f;
        if(f.material==='flLamp'){
          const z=Math.abs(m.vertices[f.indices[0]][2]);
          const target={water:1.843,charge:.434/.95}[label];
          if(Math.abs(z-target)>.0001)return f;
        }
        return {...f,material:'mask'+label};
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = {
        'crew': ['needle'] if row['zoom'] == 1 else [], 'back': ['needle'],
        'reserve': ['charge'], 'south': ['charge'],
        'locker': ['cord'], 'rear': ['cord'],
        'pump': ['wheel', 'stack'], 'feed': ['charge', 'water'],
        'quay': ['hose'], 'tank': ['water']
    }
    for tag in required.get(name, []):
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='harbor', title='Breakwater', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('reserve', 'south'), (), ('locker', 'rear')], edges={},
                      validate=validate, filename='breakwater.json',
                      method='Check the gold stack, wheel, overhead hose, tank and the matching charge '
                             'readout. Inspect the pressure dial and ring lashings on both faces.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
