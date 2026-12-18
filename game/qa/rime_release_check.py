"""Check the missing tool and manual release on both sides of the winter crossing."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={release:{x:12.1,z:-8.15,yaw:Math.atan2(-3.1,1.15)+.017,lowPanel:true},
    lock:t.machineLog(k,s),reverse:{x:6.55,z:-7,yaw:Math.PI/2,lowPanel:true},
    crew:t.crewView(k,s),market:{x:-17.15,z:-8.4,yaw:Math.atan2(-2.35,-2.1)},
    banks:{x:-22.5,z:-9,yaw:1.77092},receiver:t.coverView(k,s),
    gate:{x:0,z:-22.25,yaw:Math.PI},ferry:{x:6,z:-27,yaw:Math.atan2(-6.35,-19)},
    station:st[0],approach:st[1],nursery:st[2],return:t.returnCrossing(k,s),clips:{x:-22.5,z:-9.83,yaw:Math.PI/2,lowPanel:true}};"""

GEOMETRY = """const shapes={};
  for(const m of s.meshes){
    if(!['frontline-salvage','frontline-foundry'].includes(m.id))continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    const parts=[-1,1].map(side=>{
      const faces=m.faces.filter(f=>side*m.vertices[f.indices[0]][2]>0);
      const count=material=>faces.filter(f=>f.material===material).length;
      const tall=material=>faces.filter(f=>f.material===material &&
        Math.abs(m.vertices[f.indices[2]][1]-m.vertices[f.indices[0]][1])>.15).length;
      if(m.id==='frontline-foundry' && (count('rimePulse')!==3 || count('rimeFunnel')!==2 ||
        tall('rimeGate')!==2 || count('rimeLatch')!==3))throw Error('Wrong lock diagram');
      if(m.id==='frontline-salvage' && count('rimeTray')!==3)throw Error('Missing nursery trays');
      return {side,brass:count('rimeBrass'),binding:count('rimeTwine')};
    });
    shapes[m.id]={bounds,parts,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }"""

TAGS = """const tags=['brass','binding','latch','pulse','funnels','trays','shutters'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry'].includes(m.id))return m;
      const ids={rimeBrass:'brass',rimeTwine:'binding',rimeLatch:'latch',rimePulse:'pulse',
        rimeFunnel:'funnels',rimeTray:'trays',rimeGate:'shutters'};
      const faces=m.faces.map(f=>{
        const tag=ids[f.material];
        if(tag==='shutters' && Math.abs(m.vertices[f.indices[2]][1]-m.vertices[f.indices[0]][1])<.15)
          return f;
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('release', 'reverse', 'lock', 'receiver'):
        tags = ['brass', 'binding', 'shutters', 'latch', 'pulse', 'funnels']
    elif name == 'clips':
        tags = ['brass', 'binding']
    elif name in ('crew', 'market', 'banks'):
        # The close lens follows the trays or the far bank, above the clips.
        tags = ['trays']
        if row['zoom'] == 1:
            tags.extend(['brass', 'binding'])
    else:
        return
    if name == 'release':
        for tag, count in [('pulse', 3), ('funnels', 2), ('shutters', 2)]:
            if row['groups'][tag] != count:
                issues.append(f"{mode} {name} {row['zoom']}× {tag} count {row['groups'][tag]}")
    for tag in tags:
        if row[tag] < 3:
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} {tag} has {row[tag]} pixels")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='stockholm', title='Rime Ferry', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'market'), ('lock', 'release')], edges={'market': .59},
                      validate=validate, filename='rime.json',
                      method='Mask the brass and torn binding at the nursery and the lever, shutters, '
                             'latch, pulses and twin funnels on the receiver.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
