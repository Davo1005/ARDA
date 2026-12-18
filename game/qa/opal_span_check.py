"""Verify the detour under the arches, instrument forecast and stranded carriage."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-10,z:-8.4,yaw:Math.PI},
    machine:t.machineLog(k,s),opposite:{x:5.27,z:6.28,yaw:Math.atan2(-2.27,3.22),lowPanel:true},
    cover:t.coverView(k,s),rear:{x:4.602,z:-8.05,yaw:Math.PI},
    chart:{x:4.602,z:-20.26,yaw:0},
    span:{x:14.45,z:22,yaw:Math.PI+.095,detailHeight:11.5},
    van:st[0],approach:st[1],scanner:st[2],return:t.returnCrossing(k,s),
    iris:t.districtView(k),plan:{x:2.7,z:-18.92,yaw:Math.atan2(1.9,4.65)}};"""

GEOMETRY = """const shapes={};
  const bounds=m=>[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  const triangles=m=>m.faces.reduce((n,f)=>n+f.indices.length-2,0);
  for(const [id,key] of [['frontline-salvage','van'],['frontline-foundry','scanner'],
                          ['outer-works-S','arcade'],['frontline-workbench','chart']]){
    const m=s.meshes.find(m=>m.id===id);
    const data=shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    const overlay=s.meshes.find(m=>m.id==='survey-'+key);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id),parent=s.instances.find(i=>i.mesh===m.id);
    if(['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Fixture lost its parent '+key);
    data.fixtureTriangles=triangles(overlay);
    data.fixtureBounds=bounds(overlay);
    // The chart carries paint and pin heads up to 14 mm proud of the old lettering.
    for(const pt of overlay.vertices)for(const [j,v] of pt.entries()){
      const relief=key==='chart'&&j===2?.014:0;
      if(v<data.bounds[j][0]-relief-.00001 || v>data.bounds[j][1]+.00001)
        throw Error('Outside mount '+key+' '+pt+' '+JSON.stringify(data.bounds));
    }
  }"""

TAGS = """const tags=['path','pins','prediction','windows','signal','loop','walk'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id.startsWith('survey-')){
          if(f.material==='opTrail')tag='path';
          if(f.material==='opScan')tag='prediction';
          if(f.material==='opPin')tag='pins';
          if(m.id==='survey-arcade'){
            if(f.material==='opTrail')tag='walk';
            if(f.material==='opPennant')tag='signal';
            if(f.material==='opFlame' && m.vertices[f.indices[0]][1]>13)tag='windows';
            if(f.material==='opPin' && m.vertices[f.indices[0]][0]>15)tag='loop';
          }
        }
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    if row['name'] in ('crew', 'back', 'van'):
        expected = {'path': 1}
    elif row['name'] in ('machine', 'opposite', 'scanner'):
        expected = {'prediction': 1}
    elif row['name'] in ('chart', 'plan'):
        expected = {'path': 1, 'pins': 3, 'prediction': 1}
    elif row['name'] == 'span':
        expected = {'windows': 5, 'prediction': 1, 'loop': 1}
        if row['zoom'] == 2:
            expected.update(signal=2, walk=1)
    else:
        return
    for tag, count in expected.items():
        if row[tag] < 4 or row['groups'][tag] < count:
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='opal-viaduct',
                      title='Opal Viaduct', weather='dust',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite')],
                      walls={(4, -14): ('chart', 'rear')},
                      edges={'chart': -.5, 'rear': -.5, 'opposite': -.665}, validate=validate, filename='opal.json',
                      method='Compare the survey route and pins with the vehicle badge. '
                             'Check the forecast, five windows and cable end on the damaged line. '
                             'At 2× check the lower crossing and flags below the track.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
