"""Compare the musicians' call, machine response and guarded speaker bank in Resonance."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    relay:st[0],notes:t.crewView(k,s),bank:t.coverView(k,s),loop:t.machineLog(k,s),
    radio:st[2],approach:st[1],return:t.returnCrossing(k,s),
    broadside:{x:8.5,y:0,z:-20,yaw:Math.atan2(45,-5)},
    quay:{x:8.5,y:0,z:3,yaw:Math.atan2(45,-28)},
    lane:{x:-7,y:0,z:-13.5,yaw:.22},centre:{x:-.125,y:0,z:16.75,yaw:0},
    reverse:{x:6.75,y:0,z:11.55,yaw:Math.atan2(-.75,-4.05)}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-4','cadence-trawler','cadence-mast']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='cadence-trawler'&&bounds[0][0]<=a.halfSize)throw Error('Trawler crosses boundary');
    if(id==='frontline-screen-4'&&s.meshes.some(m=>m.id==='cadence-mast')){
      const bars=m.faces.filter(f=>f.material==='flGlow').map(f=>m.vertices[f.indices[0]]);
      if(bars.length!==8 || bars.some(([x])=>Math.abs(x)>.142) || bars.filter(v=>v[2]>0).length!==4)
        throw Error('Speaker strip outside middle bay or missing on one side');
    }
  }
"""

TAGS = """const tags=['notes','keys','pulses','centre','blanks','hull','mast'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-screen-4','cadence-trawler','cadence-mast'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y]=m.vertices[f.indices[0]],mat=f.material;
        let label;
        if(m.id==='frontline-salvage'&&mat==='beatAmber')label=f.indices.length>4?'keys':'notes';
        if(m.id==='frontline-foundry'&&mat==='flGlow'&&y>.78&&Math.abs(x)<.3)label='pulses';
        if(m.id==='frontline-screen-4'){
          if(mat==='flGlow')label='centre';
          if(mat==='sgVermilion')label='blanks';
        }
        if(mat==='beatAmber'&&f.indices.length===4){
          if(m.id==='cadence-trawler')label='hull';
          if(m.id==='cadence-mast')label='mast';
        }
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = {}
    if name in ('notes', 'radio', 'lane'):
        required.update(notes=5, keys=5)
    if name in ('loop', 'reverse'):
        required.update(pulses=4)
    if name in ('bank', 'centre'):
        required.update(centre=4)
        if row['zoom']==1:
            required.update(blanks=2)
    if name in ('broadside', 'quay'):
        required.update(hull=5)
    if name=='lane' and row['zoom']==1:
        required.update(mast=5)
    for label, expected in required.items():
        actual = row['groups'][label]
        if actual != expected:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} saw {actual}/{expected} {label}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='rio-de-janeiro', title='Resonance', weather='pollen',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('notes', 'radio'), ('loop', 'reverse'), (), (), (), (), ('centre', 'bank')], edges={},
                      validate=validate, filename='resonance.json',
                      method='Count distinct columns of lit notes, keys, square wave tops and centre lights. '
                             'Test both sides of the radio, relay and speaker bank.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
