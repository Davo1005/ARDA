"""Check the Glaze Circuit bowls, split kiln grilles and growing shed from both lanes."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    nursery:st[0],sprout:{...t.crewView(k,s),lowPanel:true},vents:t.coverView(k,s),reject:{...t.machineLog(k,s),lowPanel:true},
    arm:st[2],approach:st[1],return:t.returnCrossing(k,s),
    tray:{x:-10.82,y:0,z:-19.85,yaw:Math.PI,lowPanel:true},
    belt:{x:7.15,y:0,z:7.75,yaw:-1.36122},
    shed:{x:-12.8,y:0,z:-25.21,yaw:0},
    jaws:{x:6.6,y:0,z:8.43,yaw:-Math.PI/2},
    tiles:{x:-1,y:0,z:-23,yaw:Math.atan2(-4.6,5.25)},
    reverse:{x:-4,y:0,z:-13.62,yaw:Math.atan2(-1.4,-4.2)}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','glaze-propagation']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='glaze-propagation'&&(bounds[2][0]<-.35||bounds[0][0]<-4||bounds[0][1]>4))
      throw Error('Shed projects past the gable');
  }
"""

TAGS = """const tags=['rim','seam','shoot','reject','fracture','vent','shed'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','glaze-propagation','frontline-screen-0','frontline-screen-3'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const mat=f.material;
        let label;
        if(m.id==='glaze-propagation'){
          if(mat==='seedGlass')label='shed';
        }else if(m.id.startsWith('frontline-screen-')){
          if(mat==='flLamp'||mat==='flSignal')label='vent';
        }else{
          if(mat==='seedCobalt')label='rim';
          if(mat==='seedLacquer')label='seam';
          if(mat==='seedLeaf')label='shoot';
          if(mat==='seedFault')label='reject';
          if(mat==='seedClay')label='fracture';
        }
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = []
    if name in ('sprout', 'tray'):
        required += ['rim', 'seam', 'shoot']
    if name in ('reject', 'belt', 'jaws'):
        required += ['rim', 'reject', 'fracture']
    if name == 'shed':
        required += ['shed']
    if name in ('vents', 'tiles', 'reverse'):
        required += ['vent']
    if (name in ('tiles', 'reverse') or (name == 'vents' and row['zoom'] == 1)) and row['groups']['vent'] < 2:
        issues.append(f"{mode} {name} at {row['zoom']}× cannot separate kiln vents")
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='seoul', title='Glaze Circuit', weather='ash',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('sprout', 'tray'), ('reject', 'belt')], edges={},
                      validate=validate, filename='glaze.json',
                      method='Trace the blue lip, forked repair and folded shoots, grip, reject signal, '
                             'split furnace vents and the propagation shed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
