"""Check the matching three-drop plates, interrupted gripper lead and clear float sockets."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from tideglass_flasks_check import GEOMETRY as FLASK_GEOMETRY


CAMERAS = """const poses={
  crew:t.crewView(k,s),back:{x:-1.5,z:-10.82,yaw:Math.PI},
  machine:t.machineLog(k,s),opposite:{x:27.5,z:-3.5,yaw:-Math.PI/2},
  cover:t.coverView(k,s),rear:{x:27.65,z:-8.3,yaw:-Math.PI/2},
  arm:st[2],gates:{x:3,z:-37,yaw:Math.PI+.146,detailHeight:4.55}
};"""

GEOMETRY = FLASK_GEOMETRY + """
  const {withFlasks}=await import('/assets/worlds/tideglass-works/flask.js');
  const original=withFlasks({meshes:[],instances:[],materials:{}});
  for(const source of original.meshes){
    const m=s.meshes.find(m=>m.id===source.id);
    for(const field of ['vertices','faces']){
      const prefix=m[field].slice(0,source[field].length);
      if(JSON.stringify(prefix)!==JSON.stringify(source[field]))throw Error('Changed '+m.id+' '+field);
    }
    const vertices=m.vertices.slice(source.vertices.length);
    if(m.id==='tideglass-passage' && vertices.some(([x,y])=>x<=0 || x>=8 || y<2.11 || y>6.34))
      throw Error('Mark outside the raised leaf');
    const added=m.faces.slice(source.faces.length);
    if(added.some(f=>!s.materials[f.material] || f.indices.some(i=>i<source.vertices.length)))
      throw Error('Unbound fixture detail '+m.id);
    shapes[m.id]={originalFaces:source.faces.length,addedFaces:added.length,
      addedTriangles:added.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['wheelDrops','gateDrops','lead','wireEnds','clawTag','ties','hub'];"""
SELECT = """const faces=m.faces.map(f=>{
    let tag;
    const [x,y]=m.vertices[f.indices[0]];
    if(m.id==='tideglass-wheel' && f.material==='twTally')tag='wheelDrops';
    if(m.id==='tideglass-passage'){
      if(f.material==='twTally')tag='gateDrops';
      if(f.material==='twSplice' && y>3 && y<5.4)tag='ties';
    }
    if(m.id==='tideglass-arm'){
      if(f.material==='twTally')tag='clawTag';
      if(f.material==='twBrass')tag='wireEnds';
      if(f.material==='twLevel' && y>.67)tag=x<-.14?'hub':'lead';
    }
    return tag?{...f,material:'mask'+tag}:f;
  });"""


def validate(mode, row, issues):
    if row['name'] in ('cover', 'rear'):
        counts = {'wheelDrops': 3}
    elif row['name'] in ('machine', 'opposite', 'arm'):
        counts = {'lead': 2, 'wireEnds': 2, 'clawTag': 1, 'hub': 1}
    elif row['name'] == 'gates':
        counts = {'gateDrops': 3, 'ties': 2}
    else:
        return
    for tag, minimum in counts.items():
        groups = row['groups'][tag]
        if row[tag] < 3 * minimum or groups < minimum or (tag.endswith('Drops') and groups != minimum):
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} lost {tag}")


def check(before, after, out):
    compare_equipment(before, after, out, world='tideglass-works', title='Ferryman', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      edges={}, validate=validate, filename='ferryman.json',
                      method='Identify three separate drops on the wheel and the raised leaf, both '
                             'hoist ties, two cut ends and the tag under the stalled claw. Preserve '
                             'the original fixture faces and the opening under the leaf.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    check(args.before, args.after, args.out)
