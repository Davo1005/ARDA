"""Compare hill crew letters, mirror sights, AI bypass and both photographic plates."""
import argparse
import json
from pathlib import Path

from equipment_comparison import compare_equipment
from parallax_sweep_check import HOOD_CAMERAS as CAMERAS, GEOMETRY as DIAL_GEOMETRY


GEOMETRY = DIAL_GEOMETRY + """
  const {plateComparisonScene}=await import('/assets/worlds/observatory/scene.js');
  const models=new Map(s.meshes.map(m=>[m.id,m]));
  for(const exposure of [1,2]){
    const exhibit=plateComparisonScene(exposure);
    const plate=exhibit.meshes.find(m=>m.id==='observatory-photographic-plates');
    if(exhibit.plateComparisonScene!==plateComparisonScene || exhibit.viewFaces!==plateComparisonScene(1).viewFaces)
      throw Error('Display hooks changed between exposures');
    models.set('exposure-'+exposure,plate);
  }
  for(const id of ['parallax-alignment','parallax-baffle','observatory-plate-cabinet','exposure-1','exposure-2']){
    const m=models.get(id);
    shapes[id]={bounds:[0,1,2].map(j=>m.vertices.reduce(([a,b],v)=>[Math.min(a,v[j]),Math.max(b,v[j])],[Infinity,-Infinity]))};
  }
  for(const [id,shape] of Object.entries(shapes)){
    const m=models.get(id);
    const added=m.faces.filter(f=>/^sl[A-Z]/.test(f.material));
    const source=m.faces.filter(f=>!/^sl[A-Z]/.test(f.material));
    const original=source.map(f=>[f.material,...f.indices.map(i=>m.vertices[i])]);
    const bytes=new TextEncoder().encode(JSON.stringify(original));
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    shape.originalFingerprint=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
    shape.originalFaces=source.length;
    shape.addedFaces=added.length;
    shape.addedTriangles=added.reduce((n,f)=>n+f.indices.length-2,0);
    if(id==='frontline-screen-2' && added.length){
      const pointers=added.filter(f=>f.material==='slGold' && f.indices.length===3);
      shape.mirrorHours=[];
      for(const side of [-1,1]){
        const angles=[];
        for(const f of pointers){
          const [x,y,z]=f.indices.map(i=>m.vertices[i]).sort((a,b)=>b[1]-a[1])[0];
          if(Math.sign(z)!==side)continue;
          const bay=Math.round(x*3/.91);
          const radians=Math.atan2(-side*(x-bay*.91/3)*3.585,(y-.516)*1.85);
          const hour=(12+Math.round(radians*6/Math.PI))%12;
          if(Math.abs(radians-(bay?2*bay:1)*Math.PI/6)>1e-6)throw Error('Shifted sight');
          angles.push(hour);
        }
        if(angles.length!==3 || angles[1]!==1)throw Error('Missing centre sight');
        shape.mirrorHours.push(angles);
      }
    }
    for(const f of added){
      if(!s.materials[f.material])throw Error('Unknown fixture material '+f.material);
      for(const i of f.indices){
        const [x,y,z]=m.vertices[i];
        if(id==='parallax-alignment'){
          if(Math.hypot(x-5.5,y-1.77)>.5 || y>=1.77 || z< -3.873)
            throw Error('Letter outside the lower half of the chart');
        }else if(Math.abs(x)>.5 || y<0 || y>1 || Math.abs(z)>.5)
          throw Error('Mark outside the cover '+id);
      }
    }
  }
"""

TAGS = """const tags=['radio','mirror','chart','tips','terminals','signal','cord'];"""
SELECT = """const faces=m.faces.map(f=>{
    let tag;
    if(f.material==='slWax'){
      tag={'frontline-salvage':'radio','frontline-screen-2':'mirror','parallax-alignment':'chart'}[m.id];
    }
    if(f.material==='slGold' && f.indices.length===3)tag='tips';
    if(f.material==='slGold' && m.id==='frontline-foundry')tag='terminals';
    if(f.material==='slBeam')tag='signal';
    if(f.material==='slCord' && m.id==='frontline-screen-2')tag='cord';
    return tag?{...f,material:'mask'+tag}:f;
  });"""


def validate(mode, row, issues):
    if row['name'] in ('crew', 'back', 'radio'):
        required = ('radio',)
    elif row['name'] in ('dial', 'chart'):
        required = ('chart',)
    elif row['name'] in ('cover', 'west', 'lane'):
        required = ('mirror', 'tips', 'cord')
    elif row['name'] in ('machine', 'across'):
        required = ('terminals', 'signal')
    else:
        return
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} lost {tag}")


def check(before, after, out):
    near_z = -5.6 + (-3.6675 + 5.6) * (3.95 - 2.5) / (3.95 - 1.75)
    compare_equipment(before, after, out, world='observatory', title='Sunletter', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'south'), (), (), ('cover', 'west')],
                      edges={'west': (near_z + 1.875) / 3.585}, validate=validate, filename='sunletter.json',
                      method='Locate the red wax seal at both dials and the centre mirror, the repaired '
                             'mirror frames and the two ends of the interrupted sweep. Check original '
                             'geometry and winding including both photographic plates.')
    earlier, later = json.loads((out / 'sunletter.json').read_bytes())['models']
    marked = {'frontline-salvage', 'frontline-foundry', 'frontline-screen-2', 'parallax-alignment'}
    for fixture, shape in earlier.items():
        assert shape['addedFaces'] == 0 and (later[fixture]['addedFaces'] > 0) == (fixture in marked), fixture
        for key in ('bounds', 'originalFaces', 'originalFingerprint'):
            assert shape[key] == later[fixture][key], (fixture, key)
    assert later['exposure-1']['originalFingerprint'] != later['exposure-2']['originalFingerprint']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    check(args.before, args.after, args.out)
