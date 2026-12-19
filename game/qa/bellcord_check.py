"""Track two gold rules and the punched fares on both faces of the evacuation cab."""
import argparse
import json
from pathlib import Path

from equipment_comparison import compare_equipment
from switchyard_tram_check import CAMERAS as DEPOT_CAMERAS, GEOMETRY as DEPOT_GEOMETRY

# The historical rear 2× crop frames the rail board. Keep that control and
# step around the workshop bench to include the cord socket and stripes.
CAMERAS = DEPOT_CAMERAS + """poses.rearWide={...poses.rear,x:-9.9,z:-6.55,yaw:Math.atan2(3.4,1.65)};"""


GEOMETRY = DEPOT_GEOMETRY + """
  for(const [id,shape] of Object.entries(shapes)){
    const m=s.meshes.find(m=>m.id===id);
    const added=m.faces.filter(f=>f.material.startsWith('bc'));
    const source=m.faces.filter(f=>!f.material.startsWith('bc'));
    const original=source.map(f=>[f.material,...f.indices.map(i=>m.vertices[i])]);
    const bytes=new TextEncoder().encode(JSON.stringify(original));
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    shape.originalFingerprint=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
    shape.originalFaces=source.length;
    shape.addedFaces=added.length;
    shape.addedTriangles=added.reduce((n,f)=>n+f.indices.length-2,0);
    shape.punches=added.filter(f=>f.material==='bcPunch').length;
    shape.stripes=added.filter(f=>f.material==='bcStripe').length;
    if(added.length && (shape.punches!==4 || shape.stripes!==4))
      throw Error('Expected two double-punched transfers at '+id);
    for(const f of added){
      if(!s.materials[f.material])throw Error('Unknown fixture material '+f.material);
      for(const i of f.indices){
        const [x,y,z]=m.vertices[i];
        if(id==='frontline-folio'){
          const cross=(1.28*(x+.81)+1.89*(y-3.82))/Math.hypot(1.28,1.89);
          if(Math.abs(cross)>.1335 || Math.abs(z)>.18 || y<3.82 || y>5.1)
            throw Error('Mark outside the raised arm');
        }else if(Math.abs(x)>.5 || y<0 || y>1 || Math.abs(z)>.5)
          throw Error('Mark outside the cover '+id);
      }
    }
  }
"""

TAGS = """const tags=['cab','seized','handle','tape','signal','eye','gold'];"""
SELECT = """const faces=m.faces.map(f=>{
    let tag;
    if(f.material==='bcPunch'){
      if(m.id==='frontline-screen-5')tag=m.vertices[f.indices[0]][0]>.49?'handle':'tape';
      else tag={'frontline-salvage':'cab','frontline-foundry':'seized','frontline-folio':'signal'}[m.id];
    }
    if(f.material==='bcEye' && m.id==='frontline-salvage')tag='eye';
    if(f.material==='bcStripe')tag='gold';
    return tag?{...f,material:'mask'+tag}:f;
  });"""


def validate(mode, row, issues):
    if row['name'] == 'rear' and row['zoom'] == 2:
        if row['cab'] < 4:
            issues.append(f"{mode} rail-board crop missing the edge of the transfer")
        return
    if row['name'] in ('crew', 'rear', 'rearWide', 'van'):
        required = ('cab', 'eye')
    elif row['name'] in ('lock', 'east', 'arm'):
        required = ('seized',)
    elif row['name'] in ('scanner', 'tape'):
        required = ('handle' if row['name'] == 'scanner' else 'tape',)
    elif row['name'] in ('clock', 'signal', 'north'):
        required = ('signal',)
    else:
        return
    for tag in (*required, 'gold'):
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} lost {tag}")
    if required[0] != 'signal' and row['groups'][required[0]] != 2:
        issues.append(f"{mode} {row['name']} {row['zoom']}x cannot separate both punches")


def check(before, after, out):
    compare_equipment(before, after, out, world='depot', title='Bellcord', weather='ash',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'rear'), ('lock', 'east'), (), (), (), (), (), ('scanner', 'tape')],
                      edge_clearances={'crew': 1.11}, edges={'scanner': -1.09, 'tape': -.5, 'lock': -.5},
                      validate=validate, filename='bellcord.json',
                      method='Trace the double fare from the cab to the interlock, lock and raised signal. '
                             'Compare the original fixture materials, vertex positions, bounds and winding.')
    earlier, later = json.loads((out / 'bellcord.json').read_bytes())['models']
    for fixture, shape in earlier.items():
        assert shape['addedFaces'] == 0 and later[fixture]['addedFaces'] > 0, fixture
        for key in ('bounds', 'originalFaces', 'originalFingerprint'):
            assert shape[key] == later[fixture][key], (fixture, key)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    check(args.before, args.after, args.out)
