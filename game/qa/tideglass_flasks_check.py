"""Compare the three sealed flasks, manual gauge and stalled lifting mechanism."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-1.5,z:-10.82,yaw:Math.PI},
    machine:t.machineLog(k,s),opposite:{x:27.5,z:-3.5,yaw:-Math.PI/2},
    cover:t.coverView(k,s),rear:{x:27.65,z:-8.3,yaw:-Math.PI/2},
    jugs:{x:-1.5,z:-19.25,yaw:0,lowPanel:true},
    gates:{x:3,z:-37,yaw:Math.PI+.146,detailHeight:4.55},
    pump:st[0],approach:st[1],arm:st[2],return:t.returnCrossing(k,s),
    crane:t.districtView(k),seals:{x:-.713,z:-10.67,yaw:Math.PI}};"""

GEOMETRY = """const shapes={};
  const bounds=m=>[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  const triangles=m=>m.faces.reduce((n,f)=>n+f.indices.length-2,0);
  for(const [id,key] of [['frontline-salvage','pump'],['frontline-foundry','arm'],
                          ['outer-works-S','passage'],['frontline-screen-0','wheel']]){
    const m=s.meshes.find(m=>m.id===id);
    const data=shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    const overlay=s.meshes.find(m=>m.id==='tideglass-'+key);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id),parent=s.instances.find(i=>i.mesh===m.id);
    if(['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Fixture lost its parent '+key);
    data.fixtureTriangles=triangles(overlay);
    data.fixtureBounds=bounds(overlay);
    if(key==='pump'||key==='passage'){
      const drops=overlay.faces.filter(f=>f.material==='twSeal');
      const x=drops.map(f=>f.indices.reduce((a,i)=>a+overlay.vertices[i][0],0)/f.indices.length);
      data.seals=[...new Set(x.map(n=>+n.toFixed(3)))];
      const expected=key==='pump'?[.056,.228,.394]:[4];
      if(JSON.stringify(data.seals)!==JSON.stringify(expected))throw Error('Displaced seals '+key);
    }
    for(const pt of overlay.vertices)for(const [j,v] of pt.entries()){
      if(v<data.bounds[j][0]-.00001 || v>data.bounds[j][1]+.00001)
        throw Error('Outside mount '+key+' '+pt+' '+JSON.stringify(data.bounds));
    }
  }
  const water=s.meshes.find(m=>m.id==="tideglass-upper-pool");
  if(water && water.vertices.some(([x,y,z])=>z>=-a.halfSize || y>.018 || y<0))
    throw Error("Pool encroaches on the playable quay");
"""

TAGS = """const tags=['seal','cargo','lock','wheel','gauge','level','flag'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='tideglass-pump' && f.material==='twSeal')tag='seal';
        if(m.id==='tideglass-arm' && f.material==='twAlarm')tag='lock';
        if(m.id==='tideglass-wheel' && f.material==='twPaper')tag='wheel';
        if(m.id==='tideglass-wheel' && f.material==='twLevel')tag='level';
        if(m.id==='tideglass-passage'){
          if(f.material==='twSeal')tag='cargo';
          if(f.material==='twAlarm'){
            const x=m.vertices[f.indices[0]][0];
            tag=Math.abs(x)>8?'gauge':'lock';
          }
        }
        if(m.id==='outer-works-S' && f.material==='flLamp')tag='flag';
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('seals', 'jugs', 'crew', 'pump'):
        expected = {'seal': 3}
    elif name == 'back':
        expected = {'seal': 1}
    elif name in ('machine', 'opposite', 'arm'):
        expected = {'lock': 1}
    elif name in ('cover', 'rear'):
        expected = {'wheel': 1, 'level': 1}
    elif name == 'gates':
        expected = {'cargo': 1, 'lock': 1, 'gauge': 2, 'flag': 1}
    else:
        return
    for tag, count in expected.items():
        if row[tag] < 4 or row['groups'][tag] < count:
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='tideglass-works',
                      title='Tideglass Works', weather='rain',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      edges={}, validate=validate, filename='tideglass.json',
                      method='Identify the three seals on both faces of the pump and one on the float. '
                             'Check the amber lift signal, level markers, handwheel wrapping and flag. '
                             'Keep the upper water surface beyond the playable boundary.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
