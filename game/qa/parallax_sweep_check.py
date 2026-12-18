"""Compare the hill crew's dial, the machine sweep and the mirrors leading to the dome."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:8.35,y:0,z:-4.02,yaw:Math.PI},
    machine:{...t.machineLog(k,s),lowPanel:true},south:{x:.5,y:0,z:3.8,yaw:0,lowPanel:true},
    cover:t.coverView(k,s),west:{x:-3.95,y:0,z:-5.6,yaw:.396},
    lane:{x:-4.4,y:0,z:-7.1,yaw:.42},dial:{x:4.15,y:0,z:-10.25,yaw:.375,detailHeight:.56},
    array:{...st[0],lowPanel:true},approach:st[1],radio:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),chart:{x:5.5,y:0,z:-7.1,yaw:0}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-2','frontline-dispatch']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['pointer','dial','sweep','beams','chart','facets','triangles'];"""
SELECT = """const rings={'frontline-salvage':'dial','frontline-foundry':'sweep','parallax-alignment':'chart'};
      if(!rings[m.id] && m.id!=='frontline-screen-2')return m;
      const names={apMarker:'triangles',apFacet:'facets',apBrass:rings[m.id]};
      if(m.id==='frontline-foundry')names.apBeam='beams';
      const faces=m.faces.map(f=>{
        const tag=f.material==='apNeedle' && f.indices.length===3 && m.id==='frontline-salvage'?
          'pointer':names[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'radio'):
        tags = ['dial', 'pointer']
    elif name in ('machine', 'south', 'array'):
        tags = ['sweep', 'beams']
    elif name in ('lane', 'cover', 'west'):
        tags = ['triangles', 'facets']
    elif name in ('dial', 'chart'):
        tags = ['chart']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if tag == 'triangles' and row['groups'][tag] != 3:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the three mirror markers")


def check(before_url, after_url, output):
    # At a shallow angle the near corner points straight through the end cap.
    # Project the visible south corner (x=-1.75, z=-3.6675) to the near plane.
    near_z = -5.6 + (-3.6675 + 5.6) * (3.95 - 2.5) / (3.95 - 1.75)
    west_edge = (near_z + 1.875) / 3.585
    compare_equipment(before_url, after_url, output, world='observatory', title='Parallax', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'south'), (), (), ('cover', 'west')],
                      edges={'west': west_edge}, validate=validate, filename='parallax.json',
                      method='Follow the short gap in the brass scales on both faces of the field set and '
                             'sensor to the large star dial. Check the three marked mirrors from the service lane.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
