"""Check both sides of Frostwheel’s rescue chest and jammed press on two published builds."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    station:st[0],wheel:t.crewView(k,s),aid:t.coverView(k,s),die:t.machineLog(k,s),
    press:st[2],approach:st[1],return:t.returnCrossing(k,s),
    dock:{x:15.75,y:1.4,z:-13.5,yaw:Math.PI},market:{x:-9,y:0,z:-24.4,yaw:Math.atan2(16,19.7)},
    steps:{x:13,y:0,z:9.25,yaw:-1.06795},stoops:{x:-13,y:0,z:-16.7,yaw:.77091},
    yard:{x:10.85,y:0,z:19.1,yaw:-2.73172}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frostwheel-market','frostwheel-shutter']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='frostwheel-shutter' && bounds[2][1]>=-a.halfSize)throw Error('Shutter crosses boundary');
  }
"""

TAGS = """const tags=['spokes','clasp','buckles','die','moulds','number','grilles'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frostwheel-market','frostwheel-shutter'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y]=m.vertices[f.indices[0]],mat=f.material;
        let label;
        if(m.id==='frontline-salvage'){
          if(mat==='fwEnamel')label='clasp';
          if(mat==='fwGold'&&x>0)label=x<.11||x>.26?'buckles':'spokes';
        }else if(m.id==='frontline-foundry'){
          if(mat==='fwDie'&&y>.55)label='die';
          if(mat==='fwMould')label='moulds';
        }else if(m.id==='frostwheel-shutter'){
          if(mat==='cream'&&Math.abs(x-15.75)<1.1)label='number';
        }else if(mat==='copper'&&y<2)label='grilles';
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = []
    if name in ('wheel', 'aid', 'stoops'):
        required += ['spokes', 'clasp', 'buckles']
    if name in ('die', 'press', 'steps', 'yard'):
        required += ['die', 'moulds']
    if name in ('dock', 'approach'):
        required += ['number']
    if name=='market':
        required += ['grilles']
    for feature in required:
        if row[feature]<4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {feature}")


def check(before_url, after_url, output):
    # At this oblique angle the near right corner projects inside the far wall.
    # Aim through the far corner for a partially visible actor on the steps.
    compare_equipment(before_url, after_url, output, world='montreal', title='Frostwheel', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('wheel', 'stoops'), ('die', 'steps')], edges={'steps': .751},
                      validate=validate, filename='frostwheel.json',
                      method='Test the marked chest and the jammed press from both sides. '
                             'Verify the loading bay number and market grilles separately.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
