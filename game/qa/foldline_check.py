"""Measure the courier kite, ribbon and machine readers at the two locker banks."""
import argparse
from pathlib import Path

from coil_check import GEOMETRY as GATE_GEOMETRY
from equipment_comparison import compare_equipment


# These fixed views can also be drawn by releases without the four stops.
CAMERAS = """const poses={
  kites:{x:-5.5,z:8.5,yaw:0,lowPanel:true},
  teeth:{x:-5.5,z:16.5,yaw:Math.PI,lowPanel:true},
  ribbon:{x:3.125,z:2.5,yaw:0,lowPanel:true},
  cut:{x:3.125,z:10.5,yaw:Math.PI,lowPanel:true}
};
const loop=t.platformViews(k,s,t.coverView(k,s),false);
if(loop.length>5){
  for(const [id,name] of Object.entries({kites:'Kite doors',teeth:'Kite scan',ribbon:'Red ribbon',cut:'Mail clamp'})){
    const eye=loop.find(e=>e.name===name);
    if(!eye||Object.entries(poses[id]).some(([key,v])=>eye[key]!==v))throw Error('Unexpected view '+name);
  }
}"""
GEOMETRY = GATE_GEOMETRY + """
  for(const index of [1,3]){
    const id='frontline-screen-'+index,m=s.meshes.find(m=>m.id===id);
    const pose=s.instances.find(p=>p.mesh===id),box=s.frontline.cover[index+2];
    if(!pose||pose.rotationY!==0||pose.position.some((v,i)=>v!==[box.x,0,box.z][i])||
       pose.scale.some((v,i)=>v!==[box.w,box.h,box.d][i]))throw Error('Displaced bank '+id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    if(bounds.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
      throw Error('Unexpected cabinet dimensions '+id);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = "const tags=['bows','spools','bars','wheels','thread','eyes','clamps'];"
SELECT = """
      if(!['frontline-screen-1','frontline-screen-3'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const z=m.vertices[f.indices[0]][2]*.75,mat=f.material;
        const at=d=>Math.abs(z-d)<1e-6;
        let tag;
        if(m.id==='frontline-screen-1'){
          if(at(-.358)&&mat==='postReject')tag='bows';
          if(at(-.359)&&mat==='postReject'&&f.indices.length===4)tag='spools';
          if(at(.359)&&mat==='postReject')tag='bars';
        }else{
          if(at(-.358)&&mat==='postGold')tag='wheels';
          if(at(-.359)&&mat==='postReject'&&f.indices.length===4)tag='thread';
          if(at(.358)&&mat==='postClear')tag='eyes';
          if(at(.358)&&mat==='postReject')tag='clamps';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'kites': ('bows', 'spools'), 'teeth': ('bars',),
                'ribbon': ('wheels', 'thread'), 'cut': ('eyes', 'clamps')}
    for tag in required[row['name']]:
        if row[tag] < 4 or row['groups'][tag] < 2:
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='tokyo', title='Coil Market',
                      weather='rain', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS,
                      select=SELECT, pairs=[], edges={},
                      walls={(-5.5, 12.5): ('kites', 'teeth'), (3.125, 6.5): ('ribbon', 'cut')},
                      validate=validate, filename='foldline.json',
                      method='Compare both faces of two existing locker banks. Require each feature '
                             'to occupy at least two separate groups of visible columns.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
