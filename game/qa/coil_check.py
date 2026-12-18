"""Trace a sealed consignment from the survey array through both faces of gate 07."""
import argparse
import json
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    truck:st[0],letter:{...t.crewView(k,s),lowPanel:true},lockers:t.coverView(k,s),
    hold:{...t.machineLog(k,s),lowPanel:true},array:st[2],approach:st[1],return:t.returnCrossing(k,s),
    row:{x:5,y:0,z:-24,yaw:-.255},tray:{x:6,y:0,z:21.1,yaw:Math.PI},
    wallet:{x:-4.65,y:0,z:-11.35,yaw:Math.PI},reverse:{x:4,y:0,z:-12,yaw:Math.PI},
    entry:{x:-1.75,y:0,z:-24.1,yaw:Math.atan2(1.75,23.285)},exit:{x:0,y:0,z:30.1,yaw:Math.PI},
    carriage:{x:4.337,y:0,z:-22.61,yaw:0}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-dispatch']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id!=='frontline-dispatch')continue;
    const gate=[];
    for(const side of [-1,1]){
      const z=3+side*(3.57+.245);
      const strokes=m.faces.filter(f=>f.material==='dyEnamel')
        .map(f=>f.indices.map(i=>m.vertices[i]))
        .filter(v=>v.every(p=>Math.abs(p[2]-z)<.0001));
      const centre=(v)=>-side*v.reduce((n,p)=>n+p[0],0)/v.length;
      const wide=strokes.filter(v=>Math.abs(v[1][0]-v[0][0])>.65);
      const zero=wide.find(v=>Math.abs(v[2][1]-v[0][1])>.8);
      const seven=wide.find(v=>Math.abs(v[2][1]-v[0][1])<.2);
      if(!zero||!seven)throw Error('Gate number missing');
      gate.push({side,zero:centre(zero),seven:centre(seven),reads07:centre(zero)<centre(seven)});
    }
    shapes[id].gate=gate;
  }
"""

TAGS = """const tags=['seal','drawers','paper','clamp','zero','seven','carrier'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-dispatch'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y,z]=m.vertices[f.indices[0]],mat=f.material;
        let label;
        if(m.id==='frontline-dispatch'){
          if(mat==='dyEnamel' && Math.abs(Math.abs(z-3)-3.815)<.0011 && Math.abs(x)<1.25){
            label=f.indices.every(i=>Math.abs(m.vertices[i][0])<.45)?'zero':'seven';
          }
          if(mat==='postIvory'||mat==='postFlap')label='carrier';
        }else if(mat==='postGold')label='seal';
        else if(m.id==='frontline-screen-0' && (mat==='postIvory'||mat==='postFlap'))label='drawers';
        else if(m.id==='frontline-foundry'){
          if(mat==='postReject'&&y<.35)label='clamp';
          if(mat==='postIvory'||mat==='postFlap')label='paper';
        }
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = []
    if name in ('truck', 'letter', 'wallet'):
        required += ['seal']
    if name in ('hold', 'array', 'tray'):
        required += ['clamp', 'paper']
    if name in ('lockers', 'row', 'reverse'):
        required += ['drawers', 'seal']
        if row['groups']['drawers'] != 2:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate both drawers")
    if name in ('entry', 'exit'):
        required += ['zero', 'seven', 'carrier']
    if name == 'carriage':
        required += ['carrier']
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='tokyo', title='Coil Market', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('letter', 'wallet'), ('hold', 'tray'), ('lockers', 'reverse')], edges={},
                      validate=validate, filename='coil.json',
                      method='Read the zero and seven in viewer order. Verify the courier seal, two drawer '
                             'envelopes, retained letter, clamp and raised mail carriers from both sides.')
    old, new = json.loads((output / 'coil.json').read_bytes())['models']
    assert old['frontline-screen-0']['bounds'] == new['frontline-screen-0']['bounds']
    assert all(face['reads07'] for face in new['frontline-dispatch']['gate']), 'Mirrored gate number'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
