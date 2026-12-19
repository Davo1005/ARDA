"""Read the paired ceramic inlays from the grower's rack, sorter and firing stamp."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from glaze_check import GEOMETRY as ORIGINAL_GEOMETRY

CAMERAS = """const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={sprout:{...crew,lowPanel:true},tray:crew.alternate,
    reject:{...machine,lowPanel:true},belt:machine.alternate,
    vents:t.coverView(k,s),back:{x:-8.1,z:-18.5,yaw:Math.PI/2}};"""

GEOMETRY = ORIGINAL_GEOMETRY + """
  if(s.materials.glLeaf){
    for(const [id,required] of [['frontline-salvage',['glLeaf','glVein']],
      ['frontline-foundry',['glLeaf','glSocket','glClamp']],['goldleaf-firing-stamp',['glVent']]]){
      const m=s.meshes.find(x=>x.id===id);
      for(const side of [-1,1])for(const material of required){
        if(!m.faces.some(f=>f.material===material && m.vertices[f.indices[0]][2]*side>0))
          throw Error('Missing '+material+' at '+id+' '+side);
      }
    }
    const stamp=s.meshes.find(x=>x.id==='goldleaf-firing-stamp'),b=s.frontline.cover[2];
    if(stamp.vertices.some(([x,y,z])=>Math.abs(x)>b.d/2 || Math.abs(z)>b.w/2 ||
      y<0 || y>b.h))throw Error('Firing stamp projects past the original kiln');
  }"""

TAGS = """const tags=['petals','gold','retained','socket','shard','jaws','stamp'];"""
SELECT = """const faces=m.faces.map(f=>{
  let tag;
  if(m.id==='frontline-salvage')tag=({glLeaf:'petals',glVein:'gold'})[f.material];
  if(m.id==='frontline-foundry'){
    if(f.material==='glLeaf')tag=m.vertices[f.indices[0]][1]>1.5/1.9?'shard':'retained';
    else tag=({glSocket:'socket',glClamp:'jaws'})[f.material];
  }
  if(m.id==='goldleaf-firing-stamp'&&f.material==='glVent')tag='stamp';
  return tag?{...f,material:'mask'+tag}:f;
});"""
REQUIRED = {'sprout':('petals','gold'),'tray':('petals','gold'),
            'reject':('retained','socket','shard','jaws'),'belt':('retained','socket','shard','jaws'),
            'vents':('stamp',),'back':('stamp',)}


def validate(mode,row,issues):
    name = row['name']
    if name in ('sprout','tray','vents','back'):
        tag = 'petals' if name in ('sprout','tray') else 'stamp'
        if row['groups'][tag] != 2:
            issues.append(f"{mode} {name} {row['zoom']}x tier {row['tier']} lost a leaf")
    for tag in REQUIRED[name]:
        if row[tag]<4:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} missing {tag}")


def check(before, after, output):
    compare_equipment(before,after,output,world='seoul',title='Goldleaf',weather='ash',
                      cameras=CAMERAS,geometry=GEOMETRY,tags=TAGS,select=SELECT,
                      pairs=[('sprout','tray'),('reject','belt'),('vents','back')],
                      edges={'vents':-.5,'back':-.5},validate=validate,filename='goldleaf.json',
                      method='Read both joined leaves, the empty leaf impression and the lifted '
                             'jade shard held beside the reject light. Compare the two-leaf firing stamp.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    check(args.before,args.after,args.output)
