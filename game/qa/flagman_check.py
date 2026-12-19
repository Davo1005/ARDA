"""Verify the two east workbenches and the manual and automatic switches in Switchyard."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from switchyard_tram_check import LOCK_GEOMETRY


# Fixed coordinates let the earlier game render the same views without the detour.
CAMERAS = """const poses={
  lever:{x:-10.47,z:0,yaw:Math.PI/2,lowPanel:true},
  locker:{x:10.5,z:-.31,yaw:Math.PI,lowPanel:true},
  reader:{x:10.47,z:0,yaw:-Math.PI/2,lowPanel:true},
  scan:{x:10.5,z:.31,yaw:0,lowPanel:true}
};
const fittings=['crew-pennant','sorting-camera'];
const fitted=s.meshes.some(m=>fittings.includes(m.id));
for(const reverse of [false,true]){
  const loop=t.platformViews(k,s,t.coverView(k,s),reverse);
  if(!fitted && !loop.length)continue;
  const names=['Hand switch','Flag locker','Track reader','Flag scan'];
  const keys=Object.keys(poses);
  if(reverse){names.reverse();keys.reverse();}
  const oldStops=loop.filter(p=>!['Ticket punch','Fare scan'].includes(p.name));
  if(oldStops.length!==5 || oldStops[0].name!=='Tram interlock')throw Error('Incomplete bench tour');
  for(const [i,key] of keys.entries()){
    const p=oldStops[i+1];
    if(p.name!==names[i] || Object.entries(poses[key]).some(([k,v])=>v!==p[k]))
      throw Error('Unexpected '+key+' view');
  }
}"""

GEOMETRY = LOCK_GEOMETRY + """
if(fitted)for(const [index,id] of fittings.entries()){
  const z=index?5:-5, sign=index?-1:1;
  const model=s.meshes.find(m=>m.id===id);
  const stands=s.instances.filter(p=>p.mesh===id);
  const bench=s.instances.find(p=>p.mesh==='service-bench'&&p.position[0]===10.5&&p.position[2]===z);
  if(!model || !bench || stands.length!==1 ||
     JSON.stringify(stands[0])!==JSON.stringify({...bench,mesh:id}))
    throw Error('Unmatched workbench '+id);
  if(model.vertices.some(([x,y,d])=>Math.abs(x)>1.5 || y<.32 || y>.95 || d*sign<.77 || d*sign>.8045))
    throw Error('Panel projects beyond the drawer '+id);
  shapes[id]={position:bench.position,triangles:model.faces.reduce((n,f)=>n+f.indices.length-2,0)};
}
"""

TAGS = "const tags=['lamp','flag','stitches','rails','eye','beam','cross'];"
SELECT = """
      if(!['crew-pennant','sorting-camera'].includes(m.id))return m;
      const crew=m.id==='crew-pennant';
      const faces=m.faces.map(f=>{
        const d=Math.abs(m.vertices[f.indices[0]][2]);
        const key=crew?{
          semLock:d===.786?'lamp':null, semArm:'flag', foIvory:d===.791?'stitches':null, semRails:'rails'
        }:{
          flGlow:d===.785?'eye':d===.792?'beam':null, semArm:'cross'
        };
        const tag=key[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'locker': ('lamp', 'flag', 'stitches', 'rails'), 'scan': ('eye', 'beam', 'cross')}
    for tag in required.get(row['name'], ()):
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before, after, output):
    compare_equipment(before, after, output, world='depot', title='Switchyard', weather='ash',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT, pairs=[],
                      walls={(-6, 0): ('lever',), (10.5, -5): ('locker',),
                             (6, 0): ('reader',), (10.5, 5): ('scan',)},
                      edges={'reader': .535, 'lever': .535}, validate=validate, filename='flagman.json',
                      method='Compare the opposing drawers with both switches as controls. '
                             'Only faces on the two new panels contribute to feature masks.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
