"""Follow the five unequal pins and four level teeth across the two radio installations."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from resonance_check import GEOMETRY as ORIGINAL_GEOMETRY


CAMERAS = """const crew=t.crewView(k,s),machine=t.machineLog(k,s);
  const poses={
    crew:{...crew,lowPanel:true},back:st[2],lane:crew.alternate,
    barrel:{x:-3.896,z:-8.706,yaw:0,detailHeight:-.50},
    comb:{x:6,z:4.4,yaw:0,detailHeight:-.53},
    bank:t.coverView(k,s),machine:{...machine,lowPanel:true},
    reverse:{x:6.75,z:11.55,yaw:Math.atan2(-.75,-4.05)},strip:machine.alternate
  };"""

GEOMETRY = ORIGINAL_GEOMETRY + """
  if(s.materials.dbPeg){
    const cart=s.meshes.find(m=>m.id==='frontline-salvage');
    const pins=cart.faces.filter(f=>f.material==='dbPeg').map(f=>{
      const vertices=f.indices.map(i=>cart.vertices[i]);
      return [0,1,2].map(j=>vertices.reduce((sum,p)=>sum+p[j],0)/vertices.length);
    });
    const sequence=[.43,.81,.59,1,.47];
    for(const side of [-1,1]){
      const cy=.397,scale=.267;
      const found=pins.filter(p=>side*p[2]>0&&Math.abs(p[1]-cy)<scale*.27)
        .sort((a,b)=>(a[0]-b[0])*-side);
      if(found.length!==5||found.some((p,i)=>Math.abs(
        p[1]-cy-scale*(-.167+.417*(sequence[i]-.43)+.048))>1e-6))
        throw Error('Incorrect five-beat winding');
    }
    shapes['frontline-salvage'].pinHeights=sequence;
    for(const id of ['frontline-foundry','downbeat-speaker']){
      const m=s.meshes.find(v=>v.id===id);
      for(const side of [-1,1]){
        const tooth=m.faces.filter(f=>f.material==='dbTooth'&&
          side*(m.vertices[f.indices[0]][2]-(id==='downbeat-speaker'?21:0))>0);
        if(tooth.length!==4)throw Error('Missing level teeth');
        const heights=tooth.map(f=>m.vertices[f.indices[0]][1]);
        if(Math.max(...heights)-Math.min(...heights)>1e-8)throw Error('Unequal machine teeth');
        const sockets=m.faces.filter(f=>f.material==='dbSocket'&&
          side*(m.vertices[f.indices[0]][2]-(id==='downbeat-speaker'?21:0))>0);
        if(sockets.length!==1)throw Error('Missing fifth seat');
      }
    }
    const box=s.frontline.cover[6],speaker=s.meshes.find(m=>m.id==='downbeat-speaker');
    if(speaker.vertices.some(([x,y,z])=>Math.abs(x-box.x)>box.w/2||Math.abs(z-box.z)>box.d/2||
      y<0||y>box.h))throw Error('Speaker comb extends beyond the cabinet');
  }"""

TAGS = """const tags=['pins','crank','teeth','socket','speaker','vacancy'];"""
SELECT = """const faces=m.faces.map(f=>{
  let tag;
  if(m.id==='frontline-salvage'&&f.material==='dbPeg')
    tag='pins';
  if(m.id==='frontline-salvage'&&f.material==='dbCrank')tag='crank';
  if(m.id==='frontline-foundry')tag=({dbTooth:'teeth',dbSocket:'socket'})[f.material];
  if(m.id==='downbeat-speaker')tag=({dbTooth:'speaker',dbSocket:'vacancy'})[f.material];
  return tag?{...f,material:'mask'+tag}:f;
});"""

REQUIRED = {'crew': ('pins','crank'), 'back': ('pins','crank'), 'lane': ('pins','crank'),
            'barrel': ('pins','crank'), 'comb': ('teeth','socket'),
            'machine': ('teeth','socket'), 'reverse': ('teeth','socket'),
            'bank': ('speaker','vacancy'), 'strip': ('speaker','vacancy')}


def validate(mode, row, issues):
    # Count the five brass heads on the field set and the four level teeth on
    # the speaker independently against both signed camera directions.
    count_tag = REQUIRED[row['name']][0]
    if count_tag in ('pins', 'speaker'):
        count = 5 if count_tag == 'pins' else 4
        if row['groups'][count_tag] != count:
            issues.append(f"{mode} {row['name']} lost a distinct {count_tag} column")
    for tag in REQUIRED[row['name']]:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='rio-de-janeiro', title='Downbeat',
                      weather='pollen', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew','back'),('machine','reverse'),(),(),(),(),('strip','bank')],
                      edges={}, validate=validate, filename='downbeat.json',
                      method='Read the brass winding pins against the recorded heights. Verify the '
                             'four matching scanner teeth and empty fifth socket at both machines.')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    check(args.before_url,args.after_url,args.output)
