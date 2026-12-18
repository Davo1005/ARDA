"""Verify the Cerulean Lift brake, porter insignia and locked car in both renderers."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    relay:st[0],steps:t.crewView(k,s),chest:t.coverView(k,s),brake:t.machineLog(k,s),
    aid:st[2],approach:st[1],return:t.returnCrossing(k,s),
    pulleys:{x:21.75,y:0,z:-30,yaw:-.76093,detailHeight:4.45},
    drum:{x:22.6,y:0,z:20.3,yaw:-2.38743},
    mural:{x:22.3,y:0,z:13.35,yaw:Math.atan2(-5.4,.57)},
    grille:{x:22.5,y:0,z:20.875,yaw:-Math.PI/2},
    straps:{x:-7.5,y:0,z:-21.04,yaw:Math.atan2(.57,-1.46)},
    pin:{x:17.5,y:0,z:17.3,yaw:Math.atan2(1.49,-1.06)}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','hoist-clinic','hoist-bay','hoist-incline']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='hoist-incline' && (bounds[0][1]>=17 || bounds[2][0]<-.07))
      throw Error('Mural projects outside stair cheek');
    if(id==='hoist-bay' && (bounds[1][1]>=3.6 || bounds[2][0]<-.07))
      throw Error('Car projects outside terrace');
  }
"""

TAGS = """const tags=['cross','stairs','shoe','drum','car','stop','gate'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','hoist-clinic','hoist-bay','hoist-incline'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y,z]=m.vertices[f.indices[0]],mat=f.material;
        let label;
        if(m.id==='frontline-salvage'||m.id==='hoist-clinic'){
          if(mat==='hoistRed')label='cross';
          if(m.id==='frontline-salvage'&&mat==='hoistBrass'&&Math.abs(Math.abs(z)*1.15-.5)<.0001&&x>.128&&x<.244&&y<.75)label='stairs';
        }else if(m.id==='frontline-foundry'){
          if(mat==='hoistRed')label='shoe';
          if(mat==='hoistBrass'&&x>.064)label='drum';
        }else{
          if(mat==='hoistRed'&&f.indices.length>=10)label='stop';
          if(mat==='hoistBrass'&&x>12.5)label='car';
          if(m.id==='hoist-bay'&&mat==='hoistBrass'&&Math.abs(x)<2.2)label='gate';
        }
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = []
    if name in ('aid', 'chest', 'steps', 'straps'):
        required += ['cross', 'stairs']
    if name in ('relay', 'brake', 'drum', 'pin'):
        required += ['shoe', 'drum']
    if name=='mural':
        required += ['car', 'stop']
    if name=='grille':
        required += ['gate', 'stop']
    if name=='drum' and row['zoom']==1:
        required += ['stop']
    for tag in required:
        if row[tag]<4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='lisbon', title='Cerulean Lift', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('steps', 'straps'), ('brake', 'pin')], edges={},
                      validate=validate, filename='cerulean.json',
                      method='Check the cross, step insignia and drum from both sides, plus the car, grille '
                             'and stop signs. Pulleys use the same raised inspection lens at 2× in both builds.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
