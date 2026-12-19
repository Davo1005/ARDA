"""Follow the sunflower and spruce from the nursery cart to the empty ferry frames."""
import argparse
import json
from pathlib import Path

from equipment_comparison import compare_equipment
from rime_catkin_check import CAMERAS as RIME_CAMERAS, GEOMETRY as RIME_GEOMETRY

# Keep the historical lever crop. Look a little further right from that same
# stance for the two pins on the far end of the receiver.
CAMERAS = RIME_CAMERAS + """poses.pins={...poses.back,yaw:poses.back.yaw+.175};"""

GEOMETRY = RIME_GEOMETRY + """
  for(const [id,bounds] of Object.entries(shapes)){
    const m=s.meshes.find(m=>m.id===id);
    const added=m.faces.filter(f=>f.material.startsWith('sw'));
    const source=m.faces.filter(f=>!f.material.startsWith('sw'));
    const original=source.map(f=>[f.material,...f.indices.map(i=>m.vertices[i])]);
    const bytes=new TextEncoder().encode(JSON.stringify(original));
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    const originalFingerprint=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
    const shape=shapes[id]={bounds,originalFingerprint,originalFaces:source.length,addedFaces:added.length,
      addedTriangles:added.reduce((n,f)=>n+f.indices.length-2,0)};
    for(const f of added){
      if(!s.materials[f.material])throw Error('Unknown finish '+f.material);
      if(f.material!=='swSeed' && f.material!=='swPine')continue;
      const [x,y,z]=m.vertices[f.indices[0]],sun=f.material==='swSeed';
      if(id==='rime-ferry'){
        if(y<=2.44 || sun!==(x>-.35))throw Error('Wrong ferry sling');
      }else if(id==='frontline-salvage'){
        if(x>0 && sun!==(y<.69))throw Error('Wrong nursery pull');
        if(x<0 && sun!==(Math.sign(z)*(x+.124)>0))throw Error('Wrong plant pocket');
      }else if(sun!==(-Math.sign(z)*x*3.1<.73))throw Error('Receiver order');
    }
  }
"""

TAGS = """const tags=['lower','upper','flowers','trees','sealSun','sealPine','notches'];"""
SELECT = """const faces=m.faces.map(f=>{
    let tag;
    const [x,y,z]=m.vertices[f.indices[0]];
    if(f.material==='swSeed' || f.material==='swSun' || f.material==='swRay' ||
       f.material==='swPine'){
      const pine=f.material==='swPine';
      if(m.id==='frontline-salvage'){
        tag=x>0?(pine?'upper':'lower'):(pine?'trees':'flowers');
      }else tag=pine?'sealPine':'sealSun';
    }
    if(m.id==='rime-ferry' && f.material==='rimeInsulation' &&
       Math.abs(z+41.72)<.001 && Math.abs(y-2.301)<.09)tag='notches';
    return tag?{...f,material:'mask'+tag}:f;
  });"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('trays', 'market'):
        required = ('lower', 'upper', 'flowers', 'trees')
    elif name == 'back' and row['zoom'] == 2:
        required = ('sealSun',)
    else:
        required = ('sealSun', 'sealPine')
    if name in ('gate', 'ship'):
        required += ('notches',)
        if row['zoom'] == 2 and row['groups']['notches'] != 3:
            issues.append(f"{mode} {name} lost the one and two notch pattern")
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {name} {row['zoom']}x tier {row['tier']} lost {tag}")


def check(before, after, out):
    compare_equipment(before, after, out, world='stockholm', title='Seedwake', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('trays', 'market'), ('tag', 'back')], edges={'market': .59},
                      validate=validate, filename='seedwake.json',
                      method='Track both plant shapes from the finger pulls to the receiver and bow. '
                             'Compare original fixture materials, positions, bounds and winding.')
    earlier, later = json.loads((out / 'seedwake.json').read_bytes())['models']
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
