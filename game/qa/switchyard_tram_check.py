"""Follow the last tram from the cab board past the interlock to the machine siding."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:{...t.crewView(k,s),lowPanel:true},rear:{x:-8.25,y:0,z:-4.83,yaw:Math.PI/2,lowPanel:true},
    lock:{...t.machineLog(k,s),lowPanel:true},east:{x:8.24,y:0,z:4.6,yaw:-Math.PI/2,lowPanel:true},
    scanner:t.coverView(k,s),tape:{x:-5.8,y:0,z:-2.5,yaw:1.39},
    signal:{x:1.3,y:0,z:-13.75,yaw:-.17,detailHeight:2.85},
    clock:{x:-2.1,y:0,z:-14.32,yaw:.065,detailHeight:3.1},
    van:st[0],approach:st[1],arm:st[2],return:t.returnCrossing(k,s),
    north:{x:0,y:0,z:14.32,yaw:Math.PI+.093,detailHeight:3.1},yard:t.districtView(k)};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-5','frontline-folio']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['rails','lock','tape','lens','arm','rim','badge'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-screen-5','frontline-folio'].includes(m.id))return m;
      const names={semLock:'lock',semTape:'tape',semArm:'arm',semClock:'rim',
                   semRails:m.id==='frontline-salvage'?'rails':'badge'};
      if(m.id==='frontline-screen-5')names.flGlow='lens';
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);
"""


def validate(mode, row, issues):
    name = row['name']
    required = {
        'crew': ['rails'], 'rear': ['rails'], 'van': ['rails'],
        'lock': ['lock'], 'east': ['lock'], 'arm': ['lock'],
        'scanner': ['lens'], 'tape': ['tape'],
        'signal': ['arm', 'rim'], 'clock': ['arm', 'rim', 'badge'],
        'north': ['arm', 'rim', 'badge']
    }
    for tag in required.get(name, []):
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    # The two interlocking panels share the north seam. Use the free south
    # edge. From the oblique scanner view, project the far corner through
    # the near face, so the actor stands beyond it, partly in view.
    compare_equipment(before_url, after_url, output, world='depot', title='Switchyard', weather='ash',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'rear'), ('lock', 'east'), (), (), (), (), (), ('scanner', 'tape')],
                      edges={'scanner': -1.09, 'tape': -.5, 'lock': -.5},
                      validate=validate, filename='switchyard.json',
                      method='Inspect the paired gold rails and lock from both sides. Check the ramp tape '
                             'opposite the live scanner. Read both sides of the clock under the crane.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
