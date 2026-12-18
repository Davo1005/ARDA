"""Check the emergency nursery lamp, its cuttings and the severed greenhouse feed."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-20,z:-5.4,yaw:Math.PI},
    machine:t.machineLog(k,s),opposite:{x:-4,z:15.73,yaw:0},
    cover:t.coverView(k,s),rear:{x:-11.7,z:10.3,yaw:0},
    lamp:{x:-20,z:-2.4,yaw:Math.PI},
    shed:{x:-26,z:15,yaw:-Math.PI/2,detailHeight:2.98},
    outpost:st[0],approach:st[1],signal:st[2],return:t.returnCrossing(k,s),
    garden:t.districtView(k),arches:{x:-33,z:15,yaw:-Math.PI/2,detailHeight:2.45}};"""

GEOMETRY = """const shapes={};
  const bounds=m=>[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  const triangles=m=>m.faces.reduce((n,f)=>n+f.indices.length-2,0);
  for(const [id,key] of [['frontline-salvage','bed'],['frontline-foundry','bank'],
                          ['outer-works-W','shed'],['frontline-screen-0','freight']]){
    const m=s.meshes.find(m=>m.id===id);
    const data=shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    const overlay=s.meshes.find(m=>m.id==='reed-'+key);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id),parent=s.instances.find(i=>i.mesh===m.id);
    if(['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Fixture lost its parent '+key);
    data.fixtureTriangles=triangles(overlay);
    data.fixtureBounds=bounds(overlay);
    if(key==='bed'){
      for(const material of ['rlLamp','rlClay','rlShoot']){
        const faces=overlay.faces.filter(f=>f.material===material && f.indices.length===4);
        data[material]=[...new Set(faces.map(f=>+((Math.min(...f.indices.map(i=>overlay.vertices[i][0]))+
          Math.max(...f.indices.map(i=>overlay.vertices[i][0])))/2).toFixed(3)))];
      }
      if(data.rlClay.length!==3 || data.rlLamp.length!==1 || data.rlLamp[0]!==data.rlClay[1])
        throw Error('Expected only the middle hood to be lit');
    }
    for(const pt of overlay.vertices)for(const [j,v] of pt.entries()){
      if(v<data.bounds[j][0]-.00001 || v>data.bounds[j][1]+.00001)
        throw Error('Outside mount '+key+' '+pt+' '+JSON.stringify(data.bounds));
    }
  }
"""

TAGS = """const tags=['shoots','lamp','pulse','clips','cable','arcs','cells'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='reed-bed' && f.material==='rlShoot')tag='shoots';
        if(m.id==='reed-bed' && f.material==='rlLamp')tag='lamp';
        if(m.id==='reed-freight' && f.material==='rlBrass')tag='clips';
        if(m.id==='reed-bank' && (f.material==='rlCream'||f.material==='rlGlass') && m.vertices[f.indices[0]][2]**2<.16)tag='cells';
        if(m.id.startsWith('reed-') && f.material==='rlPulse')tag='pulse';
        if(m.id==='reed-shed'){
          if(f.material==='rlWire')tag='cable';
          if(f.material==='rlFrame' && f.indices.length===4)tag='arcs';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'lamp', 'signal'):
        expected = {'shoots': 3, 'lamp': 1}
    elif name == 'opposite' and row['zoom'] == 2:
        # The wall behind this camera leaves only the three central cells in the crop.
        expected = {'pulse': 1, 'cells': 3}
    elif name in ('machine', 'opposite', 'outpost'):
        expected = {'pulse': 1, 'cells': 5}
    elif name in ('cover', 'rear'):
        expected = {'clips': 2}
    elif name in ('shed', 'arches'):
        expected = {'cable': 2, 'arcs': 3, 'pulse': 1}
    else:
        return
    for tag, count in expected.items():
        if row[tag] < 4 or row['groups'][tag] < count:
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='reedline-conservatory',
                      title='Reedline Conservatory', weather='pollen',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      edges={'cover': -.5}, validate=validate, filename='reedline.json',
                      method='Check three shoots, one lit hood, the five-cell trace and the freight straps. '
                             'Check the split feed, the inner fan arcs and the amber signal at the nursery.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
