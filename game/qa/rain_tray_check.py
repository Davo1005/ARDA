"""Match eight surveyed beds to the rainwater seal on the covered ninth tray."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-14.82,y:0,z:-5.6,yaw:-2.14,lowPanel:true},
    machine:t.machineLog(k,s),opposite:{x:12,y:0,z:9.05,yaw:-.12},
    cover:{...t.coverView(k,s),lowPanel:true},rear:{x:-1.32,y:0,z:8.86,yaw:-1.17,lowPanel:true},
    gauge:{x:-7.8,y:0,z:-34,yaw:.29,detailHeight:5.85},
    bowl:{x:-3.3,y:0,z:-25,yaw:0,detailHeight:5.85},
    nursery:st[0],approach:st[1],survey:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),stitch:{x:-5.5,y:0,z:15.2,yaw:Math.PI,lowPanel:true}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-canopy']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['upper','middle','canvas','lower','bowl','drop','gap'];"""
SELECT = """const names={rgWater:'drop'};
      if(m.id==='frontline-screen-0')names.rgCloth='canvas';
      if(m.id==='frontline-canopy')names.rgCopper='bowl';
      const faces=m.faces.map(f=>{
        let tag=names[f.material];
        if(m.id==='frontline-foundry'){
          const [x]=m.vertices[f.indices[0]];
          const y=f.indices.reduce((sum,i)=>sum+m.vertices[i][1],0)*1.9/f.indices.length;
          if(f.material==='rgBlank' && x<0)tag='gap';
          if(f.material==='rgScan')tag=y>1.43?'upper':y>1.29?'middle':'lower';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'nursery'):
        tags = ['drop']
    elif name in ('machine', 'opposite', 'survey'):
        tags = ['upper', 'middle', 'lower', 'gap']
    elif name in ('stitch', 'cover', 'rear'):
        tags = ['canvas', 'drop']
    elif name in ('gauge', 'bowl', 'line'):
        tags = ['bowl', 'drop']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        count = {'upper': 3, 'middle': 3, 'lower': 2, 'gap': 1}.get(tag)
        if count and row['groups'][tag] != count:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate {count} marks in {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='rain-gardens', title='Rain Gardens', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      edges={'rear': -.5}, validate=validate, filename='rain.json',
                      method='Compare the seal, blue gauge and tarp on both sides. Resolve three green '
                             'marks in each upper row and two beside the amber gap on the bottom row.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
