"""Compare the sailmakers' patches, the dock scanner and the load hanging from the gantry."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-4.37,y:0,z:-12.3,yaw:Math.PI},
    machine:{...t.machineLog(k,s),lowPanel:true},west:{x:7.9,y:0,z:-.5,yaw:Math.PI/2,lowPanel:true},
    cover:{...t.coverView(k,s),lowPanel:true},packs:st[2],
    patches:{x:-2.65,y:0,z:-13.8,yaw:-2.666},
    sling:{x:31,y:0,z:-23,yaw:2.495,detailHeight:7.8},
    relay:{...st[0],lowPanel:true},approach:st[1],return:t.returnCrossing(k,s),
    line:t.districtView(k),crane:{x:20,y:0,z:-24,yaw:2.247,detailHeight:7.8},
    quay:{x:3,y:0,z:-19,yaw:1.14}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-horizon','frontline-relay']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['belt','cotton','thread','sling','display','sails','tick'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-horizon'].includes(m.id))return m;
      const names={svCotton:'cotton',svThread:'thread',svRope:'sling'};
      if(m.id==='frontline-horizon')names.svCanvas='belt';
      const faces=m.faces.map(f=>{
        const tag=f.material==='svIvory' && f.indices.length===3?'sails':f.material==='svReadout'?(f.indices.length===3?'display':'tick'):names[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'patches', 'packs'):
        tags = ['cotton', 'thread']
    elif name in ('machine', 'west', 'cover', 'relay'):
        tags = ['display', 'tick']
    elif name in ('sling', 'crane'):
        tags = ['sails', 'sling', 'belt']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        groups = {'cotton': 6, 'display': 2}
        if tag in groups and row['groups'][tag] != groups[tag]:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the {tag} sails")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='cape-town', title='Spindle Quay', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back', 'packs'), ('machine', 'west', 'cover')],
                      edges={}, validate=validate, filename='spindle.json',
                      method='Count the stitched sail pairs across the three water sacks, read the same pair '
                             'on the scanner and inspect the suspended load on the gantry.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
