"""Inspect the crew hose repair, its matching cell and both ends of the pier."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    union:{x:-4.122,z:-8.55,yaw:0,lowPanel:true},cell:{x:-3.5,z:5.5,yaw:Math.PI},
    back:{x:-2.19,z:-1.16,yaw:Math.atan2(-1.932,-3.84),lowPanel:true},inner:{x:-3.5,z:-.61,yaw:0},
    cyan:{x:-2.35,z:-7.2,yaw:0},amber:{x:-4.5,z:5.6,yaw:Math.PI},
    patch:{x:-2.35,z:-7.2,yaw:-.76,lowPanel:true},catch:{x:-4.5,z:5.6,yaw:2.865},
    tug:{x:-3.5,z:-8.73,yaw:0,lowPanel:true},bank:t.machineLog(k,s),hold:t.coverView(k,s),
    approach:st[1],return:t.returnCrossing(k,s),lane:{x:0,z:-8,yaw:0}};"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['water','tape','line','teeth','wire'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry'].includes(m.id))return m;
      const names={dockWater:'water',dockWrap:'tape',dockLine:'line',dockJaw:'teeth',dockWire:'wire'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('union', 'tug', 'patch', 'back'):
        tags = ['water', 'tape', 'line']
    elif name in ('cell', 'inner', 'catch', 'bank'):
        tags = ['water', 'teeth', 'wire']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='harbor', title='Breakwater', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('union', 'back'), ('cell', 'inner')], edges={}, validate=validate,
                      sealed_centres=('cell', 'inner'),
                      filename='dock.json', method='Compare fixed camera poses on both releases. Read the '
                      'crew ties and repaired hose, the matching water drop and both machine contacts.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
