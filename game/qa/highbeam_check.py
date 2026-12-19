"""Compare the three shared rescue badges and the survey lens's two sets of equal pulses."""
import argparse
import json
from pathlib import Path

from equipment_comparison import compare_equipment
from kestrel_lamp_check import CAMERAS, GEOMETRY as LAMP_GEOMETRY


GEOMETRY = LAMP_GEOMETRY + """
  for(const [id,shape] of Object.entries(shapes)){
    const m=s.meshes.find(m=>m.id===id);
    const added=m.faces.filter(f=>f.material.startsWith('hb'));
    const source=m.faces.filter(f=>!f.material.startsWith('hb'));
    const original=source.map(f=>[f.material,...f.indices.map(i=>m.vertices[i])]);
    const bytes=new TextEncoder().encode(JSON.stringify(original));
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    shape.originalFingerprint=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
    shape.originalFaces=source.length;
    shape.addedFaces=added.length;
    shape.addedTriangles=added.reduce((n,f)=>n+f.indices.length-2,0);
    for(const f of added){
      if(!s.materials[f.material])throw Error('Unknown fixture material '+f.material);
      for(const i of f.indices){
        const [x,y,z]=m.vertices[i];
        if(id==='frontline-relay'){
          if(Math.abs(x-21.375)>1.865 || y<6.45 || y>8.16 || Math.abs(z+13.45)>1.20)
            throw Error('Mark outside the gondola');
        }else if(Math.abs(x)>.5 || y<0 || y>1 || Math.abs(z)>.5)
          throw Error('Mark outside the cover '+id);
      }
    }
  }
"""

TAGS = """const tags=['radioStar','caseStar','cabinStar','even','cord','rays','focus'];"""
SELECT = """const faces=m.faces.map(f=>{
    let tag;
    if(f.material==='hbStar'){
      tag={'frontline-salvage':'radioStar','frontline-screen-1':'caseStar','frontline-relay':'cabinStar'}[m.id];
    }
    if(f.material==='hbCold')tag='even';
    if(f.material==='hbFocus')tag='focus';
    if(f.material==='hbRay')tag='rays';
    if(f.material==='hbBell' && m.id==='frontline-relay' && m.vertices[f.indices[0]][1]>7.15)tag='cord';
    return tag?{...f,material:'mask'+tag}:f;
  });"""


def validate(mode, row, issues):
    if row['name'] in ('crew', 'west', 'radio'):
        required = ('radioStar', 'rays')
    elif row['name'] in ('cases', 'reverse'):
        required = ('caseStar', 'rays')
    elif row['name'] in ('lens', 'east', 'array'):
        required = ('even', 'focus')
        if row['groups']['even'] != 6:
            issues.append(f"{mode} {row['name']} {row['zoom']}x lost the six even pulses")
    elif row['name'] in ('watch', 'flash', 'cabin'):
        required = ('cabinStar', 'cord')
    else:
        return
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} lost {tag}")


def check(before, after, out):
    compare_equipment(before, after, out, world='kestrel-cableway', title='Highbeam', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'west'), ('lens', 'east'), (), ('cases', 'reverse')],
                      edges={'reverse': -.5}, validate=validate, filename='highbeam.json',
                      method='Identify the star between two peaks, the lead at the passenger window '
                             'and two groups of three equal blue pulses below the original amber code. '
                             'Compare original face materials, winding and positions without the new details.')
    earlier, later = json.loads((out / 'highbeam.json').read_bytes())['models']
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
