"""Check Ink Junction's press, relay and clock wall on two published builds."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    relay:st[0],press:t.crewView(k,s),wall:t.coverView(k,s),embargo:t.machineLog(k,s),
    van:st[2],approach:st[1],return:t.returnCrossing(k,s),
    delivery:{x:-2.75,y:0,z:-23.75,yaw:-.25},broadcast:{x:3,y:0,z:17.65,yaw:0},
    back:{x:-5.5,y:0,z:-11.62,yaw:Math.PI},reels:{x:4,y:0,z:18.6,yaw:Math.PI},
    antenna:{x:4,y:0,z:-6.25,yaw:.142}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','press-clock-broadcast','press-radio-studio']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='press-radio-studio' && bounds[2][0]<=a.halfSize)throw Error('Studio crosses boundary');
  }
"""

TAGS = """const tags=['edge','diamond','wheel','reels','letters','west','east'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','press-clock-broadcast'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y]=m.vertices[f.indices[0]];
        let label;
        if(m.id==='frontline-salvage'){
          if(f.material==='pressRed')label='diamond';
          if(f.material==='pressGold'&&f.indices.length===4)label='edge';
          if(f.material==='pressBronze'&&x<-.21)label='wheel';
        }else if(m.id==='frontline-foundry'){
          if(f.material==='pressBronze')label='reels';
        }else{
          if(f.material==='flLamp'&&Math.abs(x-3)<1&&y>1.3)label='letters';
          if(f.material==='pressBell')label=x<3?'west':'east';
        }
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = []
    if name in ('press', 'van', 'back', 'delivery'):
        required += ['edge', 'diamond', 'wheel']
    if name in ('relay', 'embargo', 'reels') and row['zoom']==1:
        required += ['reels']
    if name=='broadcast':
        required += ['letters', 'west', 'east']
    for feature in required:
        if row[feature]<4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {feature}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='melbourne', title='Ink Junction', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('press', 'back'), ('embargo', 'reels')], edges={},
                      validate=validate, filename='ink-press.json',
                      method='Test the printed edge, diamond and flywheel from both sides of the van. '
                             'Check both brass horns and the lettering below the clock independently.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
