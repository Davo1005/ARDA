"""Trace the porters' braided handline, suspended parcel and machine cleat."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from cerulean_check import GEOMETRY as INHERITED

CAMERAS = """const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={steps:crew,chest:t.coverView(k,s),pulleys:crew.alternate,brake:machine,
    drum:machine.alternate,straps:{x:-7.5,z:-21.04,yaw:Math.atan2(.57,-1.46)},
    pin:{x:17.5,z:17.3,yaw:Math.atan2(1.49,-1.06),lowPanel:true}};"""
GEOMETRY = INHERITED + """
  if(s.materials.hlKnot){
    const m=s.meshes.find(m=>m.id==='handline-lintel');
    if(!m||m.vertices.some(([x,y,z])=>x<6.21||x>6.23||y<4.78||y>5.57||z< -14.45||z> -9.55))
      throw Error('Handline parcel left the solid market lintel');
    for(const [id,materials] of [['frontline-salvage',['hlSling','hlKnot','hlWhip']],
      ['frontline-foundry',['hlLock','hlCut','hlSling']]]){
      const model=s.meshes.find(v=>v.id===id);
      for(const side of [-1,1])for(const material of materials){
        if(!model.faces.some(f=>f.material===material && model.vertices[f.indices[0]][2]*side>0))
          throw Error('Missing '+material+' '+id+' '+side);
      }
    }
  }"""
TAGS = """const tags=['braid','knot','paper','parcelSling','jaws','cut','cord'];"""
SELECT = """const ids={
      'frontline-salvage':{hlSling:'braid',hlKnot:'knot'},
      'handline-lintel':{hlParcel:'paper',hlSling:'parcelSling'},
      'frontline-foundry':{hlLock:'jaws',hlCut:'cut',hlSling:'cord'}}[m.id];
    if(!ids)return m;
    const faces=m.faces.map(f=>ids[f.material]?{...f,material:'mask'+ids[f.material]}:f);"""
REQUIRED = {'steps':('braid','knot'),'chest':('braid','knot'),'straps':('braid','knot'),
            'pulleys':('paper','parcelSling'),'brake':('jaws','cut','cord'),
            'drum':('jaws','cut','cord'),'pin':('jaws','cut','cord')}


def validate(mode,row,issues):
    for tag in REQUIRED[row['name']]:
        if row[tag]<4:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} missing {tag}")


def check(before,after,out):
    compare_equipment(before,after,out,world='lisbon',title='Handline',weather='rain',
                      cameras=CAMERAS,geometry=GEOMETRY,tags=TAGS,select=SELECT,
                      pairs=[('steps','straps'),('brake','pin')],edges={},validate=validate,
                      filename='handline.json',method='Follow the double bight, the cross-marked parcel '
                      'on the solid lintel and the cleat holding its whipped and severed end.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('before');p.add_argument('after')
    p.add_argument('out',type=Path);args=p.parse_args();check(args.before,args.after,args.out)
