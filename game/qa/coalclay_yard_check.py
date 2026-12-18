"""Verify the two empty shelf positions, kiln feeder and street extension."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={van:st[0],jars:t.crewView(k,s),charger:t.coverView(k,s),display:t.machineLog(k,s),
    bank:st[2],approach:st[1],return:t.returnCrossing(k,s),kilns:{x:16.78,y:1.4,z:-23,yaw:1.577},
    yard:{x:-24.55,z:-18.39,yaw:4.023461,lowPanel:true},
    west:{...st[0],yaw:4.023461,lowPanel:true},north:{...st[0],yaw:5.603461,lowPanel:true},
    street:{x:-24.17,z:-8.1,yaw:-1.68},racks:{x:-22.78,z:-19.76,yaw:4.25},
    district:t.districtView(k)};
  // Project each separate repair and terminal. Snow can split a thin line
  // into several runs of pixels, particularly at the middle detail setting.
  const rack=(u,v)=>[-30.21+u*Math.cos(.882)+v*Math.sin(.882),-23.052+v*Math.cos(.882)-u*Math.sin(.882)];
  poses.west.witnesses=poses.yard.witnesses={
    upper:[-1.31,-.58,.52,1.22].map(x=>rack(x,.315)),
    lower:[-1.59,-.41,.365,1.45].map(x=>rack(x,.315)),
    pads:[-.94,.82].map(x=>rack(x,.218))};
  poses.north.witnesses=poses.street.witnesses={
    breaks:[-2.34,-1.48,-.62].map(x=>[-33.5+.797,-8.91-x-.09]),
    cells:[.51,1.01,1.51,2.01,2.51].map(x=>[-33.5+.838,-8.91-x])};"""

GEOMETRY = """const shapes={};
  for(const m of s.meshes){
    const outside=m.id.startsWith('coalclay-');
    if(!outside&&!['frontline-salvage','frontline-foundry','outer-works-E'].includes(m.id))continue;
    const i=s.instances.find(i=>i.mesh===m.id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    const shape=shapes[m.id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(!outside)continue;
    if(i.position.some(x=>x!==0)||i.rotationY||i.scale.some(x=>x!==1))throw Error('Moved boundary '+m.id);
    // All corners of each polygon must be beyond the SAME boundary plane.
    // The two pieces of cobbled ground can meet the existing paving exactly.
    for(const f of m.faces){
      const limit=m.id==='coalclay-setts'?a.halfSize:a.halfSize+.001;
      if(![0,2].some(k=>f.indices.every(j=>m.vertices[j][k]<=-limit)))
        throw Error('Inside the playing area '+m.id+' '+f.material);
    }
    const count=material=>m.faces.filter(f=>f.material===material).length;
    if(m.id==='coalclay-rack'){
      shape.seams=count('clayGold')/7;
      shape.emptyPads=count('ochreWood')/12;
      if(shape.seams!==8||shape.emptyPads!==2)throw Error('Wrong pottery count');
    }
    if(m.id==='coalclay-feeder' && (count('clayFuse')!==5 || count('clayShutter')!==3))
      throw Error('Expected five powered lines and three disconnected leads');
  }
"""

TAGS = """const tags=['upper','lower','pads','breaks','rail','snow','cells'];"""
SELECT = """if(!m.id.startsWith('coalclay-'))return m;
      const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='coalclay-rack'){
          if(f.material==='clayGold')tag=m.vertices[f.indices[0]][1]>1.3?'upper':'lower';
          if(f.material==='ochreWood')tag='pads';
        }
        if(m.id==='coalclay-feeder'){
          if(f.material==='claySlip')tag='breaks';
          if(f.material==='clayFuse')tag='cells';
        }
        if(m.id.startsWith('coalclay-fence') && f.material==='walnut')tag='rail';
        if(m.id.startsWith('coalclay-row') && f.material==='flFrost')tag='snow';
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('yard', 'west'):
        expected = {'upper': 4, 'lower': 4, 'pads': 2, 'rail': 1}
    elif name in ('north', 'street'):
        expected = {'cells': 5, 'breaks': 3}
    elif name in ('van', 'jars') and row['zoom'] == 1:
        expected = {'snow': 1}
    else:
        return
    for tag, count in expected.items():
        samples = row.get('witnesses', {}).get(tag, [])
        if row[tag] < 4 or (count > 1 and (len(samples) != count or min(samples) < 2)):
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} {tag} "
                          f"has {samples} projected hits and {row[tag]} pixels")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='gyumri', title='Coalclay', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('jars', 'van'), ('charger', 'display')], edges={'van': .694},
                      validate=validate, filename='coalclay.json',
                      method='Count repaired vessels on each shelf and two empty pads. Verify the five '
                             'lit feeder bars and three broken leads. Check every new face against the boundary.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
