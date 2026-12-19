"""Verify the two west ticket drawers and the steel splice at the east reader."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from flagman_check import CAMERAS as EAST_CAMERAS, GEOMETRY as EAST_GEOMETRY


CAMERAS = EAST_CAMERAS + """
poses.punch={x:-10.5,z:-.31,yaw:Math.PI,lowPanel:true};
poses.fare={x:-10.5,z:.31,yaw:0,lowPanel:true};
const installed=s.meshes.some(m=>m.id==='reader-splice');
if(installed)for(const reverse of [false,true]){
  const loop=t.platformViews(k,s,t.coverView(k,s),reverse);
  const stops=['Hand switch','Ticket punch','Fare scan','Flag locker','Track reader','Flag scan'];
  if(reverse)stops.reverse();
  if(loop.length!==7 || stops.some((name,i)=>loop[i+1].name!==name))
    throw Error('Incorrect ticket walk');
  for(const [key,name] of [['punch','Ticket punch'],['fare','Fare scan']]){
    const point=loop.find(p=>p.name===name);
    if(Object.entries(poses[key]).some(([k,v])=>v!==point[k]))throw Error('Unexpected view '+name);
  }
}
"""

GEOMETRY = EAST_GEOMETRY + """
if(installed){
  function locate(id){
    const model=s.meshes.find(m=>m.id===id),stands=s.instances.filter(p=>p.mesh===id);
    if(!model || stands.length!==1)throw Error('Missing fitting '+id);
    shapes[id]={position:stands[0].position,triangles:model.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    return [model,stands[0]];
  }
  const [plate,splice]=locate('reader-splice');
  const hoist=a.blocks.find(b=>b.x===6&&b.z===0),reader=a.blocks.find(b=>b.x===7.075&&b.z===0);
  if(splice.rotationY || splice.scale.some(k=>k!==1) ||
     hoist.x+hoist.w/2!==reader.x-reader.w/2)throw Error('Unexpected joint');
  const points=plate.vertices.map(v=>v.map((k,i)=>k+splice.position[i]));
  const inside=([x,y,z],b)=>Math.abs(x-b.x)<=b.w/2 && y>=0 && y<=b.h && Math.abs(z-b.z)<=b.d/2;
  if(points.some(p=>!inside(p,hoist)&&!inside(p,reader)) ||
     !points.some(([x])=>x<6.945) || !points.some(([x])=>x>7.011))
    throw Error('Splice fails to join the two backing plates inside the collision envelopes');
  for(const [i,id] of ['waybill-punch','waybill-reader'].entries()){
    const z=i?5:-5, sign=i?-1:1;
    const [model,stand]=locate(id);
    const bench=s.instances.find(p=>p.mesh==='service-bench'&&p.position[0]===-10.5&&p.position[2]===z);
    if(!bench || JSON.stringify(stand)!==JSON.stringify({...bench,mesh:id}) ||
       model.vertices.some(([x,y,d])=>Math.abs(x)>1.5 || y<.32 || y>.95 || d*sign<.77 || d*sign>.8045))
      throw Error('Unsafe ticket drawer '+id);
  }
}
"""

TAGS = "const tags=['press','stock','riders','iris','clamps','grid','child'];"
SELECT = """
      if(!['waybill-punch','waybill-reader'].includes(m.id))return m;
      const manual=m.id==='waybill-punch';
      const faces=m.faces.map(f=>{
        const d=Math.abs(m.vertices[f.indices[0]][2]),mat=f.material;
        const at=v=>Math.abs(d-v)<.00001;
        let tag;
        if(mat==='foInk'&&(at(.787)||at(.789)))tag='riders';
        if(manual){
          if(mat==='foBrass'&&d>=.784&&d<=.788)tag='press';
          if((mat==='semArm'&&at(.780))||(mat==='semRails'&&at(.785))||
              (mat==='foIvory'&&at(.790)))tag='stock';
        }else{
          if(mat==='flGlow')tag=at(.789)?'iris':'grid';
          if(mat==='semArm'&&at(.797))tag='clamps';
          if(mat==='foIvory'&&at(.788))tag='child';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'punch': ('press', 'stock', 'riders'), 'fare': ('iris', 'clamps', 'grid', 'child', 'riders')}
    for tag in required.get(row['name'], ()):
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare_equipment(args.before_url, args.after_url, args.output, world='depot', title='Switchyard',
                      weather='ash', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT, pairs=[],
                      walls={(-10.5, -5): ('punch',), (-10.5, 5): ('fare',), (-6, 0): ('lever',),
                             (10.5, -5): ('locker',), (6, 0): ('reader',), (10.5, 5): ('scan',)},
                      edges={'reader': .535, 'lever': .535}, validate=validate, filename='twinfare.json',
                      method='Compare both ticket drawers and retain the four earlier stations as controls.')
