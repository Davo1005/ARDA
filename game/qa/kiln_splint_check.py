"""Compare the night shift's splints, three cast hands and the firing signal."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-8,y:0,z:-15.1,yaw:Math.PI},
    machine:t.machineLog(k,s),opposite:{x:7.12,y:0,z:9.66,yaw:Math.atan2(-1.58,-1.44),lowPanel:true},
    cover:{...t.coverView(k,s),lowPanel:true},rear:{x:3.55,y:0,z:18.7,yaw:.425,lowPanel:true},
    signal:{x:-15.5,y:0,z:-34.5,yaw:.39,detailHeight:7.9},
    yard:{x:-7,y:0,z:-31,yaw:.14,detailHeight:7.9},
    arm:st[0],approach:st[1],aid:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),pan:{x:5.4,y:0,z:19.25,yaw:0,lowPanel:true}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-3','frontline-canopy']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['hands','tape','die','brace','spark','pan','joints'];"""
SELECT = """const braces={'frontline-salvage':'brace','frontline-foundry':'die','frontline-screen-3':'pan'};
      if(!braces[m.id] && m.id!=='kiln-shift-signal')return m;
      const names={fyTape:'tape',fyBone:braces[m.id],fyCast:'hands',fyJoint:'joints',fyFire:'spark'};
      const faces=m.faces.map(f=>{
        const tag=names[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'aid'):
        tags = ['brace', 'tape']
    elif name in ('machine', 'opposite', 'arm'):
        tags = ['hands', 'joints', 'die', 'tape']
    elif name in ('pan', 'cover', 'rear'):
        tags = ['pan', 'tape']
    elif name in ('signal', 'yard'):
        tags = ['spark']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if tag == 'joints' and row['groups'][tag] != 3:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the three castings")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='kiln-arcade', title='Kiln Arcade', weather='ash',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), (), (), (), ('cover', 'rear')],
                      edges={}, validate=validate, filename='kiln.json',
                      method='Follow the two gold ties on the aid station brace to the stopped fourth '
                             'mould and the trolley. Check the shift signal between the two stacks.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
