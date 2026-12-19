"""Measure both sides of the umbrella locker in the game renderers."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from foldline_check import GEOMETRY as BANK_GEOMETRY

CAMERAS = """const poses={
  umbrella:{x:-1.375,z:-7.4,yaw:0,lowPanel:true},
  ribs:{x:-1.375,z:.4,yaw:Math.PI,lowPanel:true},
  pleats:{x:.125,z:-7,yaw:Math.atan2(-1.5,3.5),lowPanel:true},
  grip:{x:.125,z:0,yaw:Math.atan2(-1.5,-3.5),lowPanel:true}
};
const loop=t.platformViews(k,s,t.coverView(k,s),false);
const installed=loop.some(p=>p.name==='Paper umbrella');
if(installed){
  for(const [key,name] of [['umbrella','Paper umbrella'],['ribs','Rib scan']]){
    const stop=loop.find(p=>p.name===name);
    if(!stop||Object.entries(poses[key]).some(([id,v])=>stop[id]!==v))
      throw Error('Wrong umbrella stop '+key);
  }
}"""

GEOMETRY = BANK_GEOMETRY + """
const id='frontline-screen-2';
const model=s.meshes.find(m=>m.id===id),stand=s.instances.find(p=>p.mesh===id);
const b=s.frontline.cover[4];
if(!stand || stand.rotationY!==0 || stand.position.some((v,i)=>v!==[b.x,0,b.z][i]) ||
   stand.scale.some((v,i)=>v!==[b.w,b.h,b.d][i]))throw Error('Unexpected locker transform');
const bounds=[0,1,2].map(j=>[Math.min(...model.vertices.map(v=>v[j])),Math.max(...model.vertices.map(v=>v[j]))]);
if(bounds.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))throw Error('Changed dimensions');
const relief=model.faces.filter(f=>f.material==='postBlue'||f.material==='postClear');
if(!!relief.length!==installed)throw Error('Locker art does not match the route');
const first=installed?model.faces.findIndex(f=>f.material==='postWax'):model.faces.length;
const additions=model.faces.slice(first);
if(additions.some(f=>f.indices.some(i=>{
  const [x,y,z]=model.vertices[i];
  return x*.9<-.36 || x*.9>.156 || y*1.85<.30 || y*1.85>1.57 || Math.abs(z)*.65>.3155;
})))throw Error('A fitting crosses the handle or trim');
const triangles=f=>f.indices.length-2;
shapes[id]={bounds,originalFaces:first,triangles:model.faces.reduce((n,f)=>n+triangles(f),0),
   newTriangles:additions.reduce((n,f)=>n+triangles(f),0)};
"""

TAGS = "const tags=['paper','crown','hook','letter','beam','sector','jaws'];"
SELECT = """
      if(m.id!=='frontline-screen-2')return m;
      const faces=m.faces.map(f=>{
        const [,v,w]=m.vertices[f.indices[0]];
        const y=v*1.85,z=w*.65,mat=f.material,at=d=>Math.abs(Math.abs(z)-d)<1e-6;
        let tag;
        if(z<0){
          if(mat==='postReject')tag='paper';
          if(mat==='postGold' && y>1.16)tag='crown';
          if(at(.310) && mat==='postLeather' && y<.7)tag='hook';
        }else{
          if(mat==='postClear' && (at(.313)||at(.314)))tag='beam';
          if(mat==='postGold' && y<.72)tag='sector';
          if((mat==='flAluminium' && at(.312))||(mat==='postReject' && at(.314)))tag='jaws';
        }
        if(mat==='postIvory' && y>.76 && y<1.04)tag='letter';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    south = row['name'] in ('umbrella', 'pleats')
    required = ('paper', 'crown', 'hook', 'letter') if south else ('beam', 'sector', 'jaws', 'letter')
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} missing {tag}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare_equipment(args.before_url, args.after_url, args.output, world='tokyo', title='Coil Market',
                      weather='rain', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT, pairs=[],
                      edges={}, walls={(-1.375, -3.5): ('umbrella', 'ribs', 'pleats', 'grip')},
                      validate=validate, filename='hemside.json',
                      method='Check both faces from straight ahead and at an angle. '
                             'All targets retain their original depth and standing or crouching pose.')
