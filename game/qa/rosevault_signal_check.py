"""Compare the porters’ rewired receiver, stalled sorting arm and platform relay."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-1.9,z:-14.6,yaw:-1.473},
    machine:t.machineLog(k,s),opposite:{x:-13.65,z:11,yaw:-1.17},
    cover:{x:1.05,z:2.6,yaw:-Math.PI/2},rear:{x:-7.25,z:2.6,yaw:Math.PI/2},
    radio:{x:.86,z:-15,yaw:-Math.PI/2,lowPanel:true},
    sorter:{x:-25.45,z:13,yaw:Math.PI/2,lowPanel:true},
    outpost:st[0],approach:st[1],signal:st[2],return:t.returnCrossing(k,s),
    station:t.districtView(k),relay:t.coverView(k,s)};"""

GEOMETRY = """const shapes={};
  const bounds=m=>[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  const triangles=m=>m.faces.reduce((n,f)=>n+f.indices.length-2,0);
  for(const [id,key] of [['frontline-salvage','radio'],['frontline-foundry','sorter'],['frontline-screen-4','relay']]){
    const m=s.meshes.find(m=>m.id===id);
    const data=shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    if(key==='relay')continue;
    const overlay=s.meshes.find(m=>m.id==='rosevault-'+key);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id),parent=s.instances.find(i=>i.mesh===m.id);
    if(['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Displaced mount '+key);
    data.fixtureTriangles=triangles(overlay);
    data.fixtureBounds=bounds(overlay);
    for(const pt of overlay.vertices)for(const [j,v] of pt.entries()){
      if(v<data.bounds[j][0]-.00001 || v>data.bounds[j][1]+.00001)
        throw Error('Outside mount '+key+' '+pt);
    }
    const hands=overlay.faces.filter(f=>f.material==='flLamp' && f.indices.every(i=>Math.abs(overlay.vertices[i][2])>.44));
    if(hands.length!==2)throw Error('Missing four o’clock hand on '+key);
    for(const f of hands){
      const [a,b,c,d]=f.indices.map(i=>overlay.vertices[i]);
      const dx=(a[0]+d[0]-b[0]-c[0])*pose.scale[0];
      const dy=(a[1]+d[1]-b[1]-c[1])*pose.scale[1];
      if(Math.abs(Math.sign(a[2])*dy/dx-.266/.46)>.0001)throw Error('Reversed clock '+key);
    }
  }
"""

TAGS = """const tags=['lead','sender','token','gap','bands','trace','splice'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='rosevault-radio'){
          if(f.material==='flCopper' && f.indices.length===4 && Math.abs(m.vertices[f.indices[0]][2])===.455)tag='lead';
          if(f.material==='flChalk' && f.indices.length===12)tag='sender';
        }
        if(m.id==='rosevault-sorter'){
          if(f.material==='flChalk' && f.indices.length===12)tag='token';
          if(f.material==='flGlow' && Math.abs(m.vertices[f.indices[0]][2])===.415)tag='gap';
        }
        if(m.id==='frontline-salvage' && ['flSignal','flLamp'].includes(f.material) &&
           f.indices.every(i=>m.vertices[i][1]>.69))tag='bands';
        if(m.id==='frontline-foundry' && f.material==='flLamp' &&
           f.indices.every(i=>m.vertices[i][1]<.35))tag='trace';
        if(m.id==='frontline-screen-4' && f.material==='flCopper' &&
           f.indices.every(i=>Math.abs(m.vertices[i][2])===.432))tag='splice';
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name == 'crew' and row['zoom'] == 2:
        # Station clock frames the terminals at 2×. The wider Radio link stop
        # keeps the token and the repair together at both magnifications.
        expected = {'lead': 2, 'bands': 1}
    elif name in ('crew', 'back', 'radio', 'signal'):
        expected = {'lead': 1, 'sender': 1, 'bands': 1}
    elif name in ('machine', 'opposite', 'sorter', 'outpost'):
        expected = {'token': 1, 'gap': 2, 'trace': 1}
    elif name in ('cover', 'rear'):
        expected = {'splice': 1}
    else:
        return
    for tag, count in expected.items():
        if row[tag] < 4 or row['groups'][tag] < count:
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='yerevan',
                      title='Rosevault', weather='dust',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite')],
                      walls={(-2.8, 2.6): ('cover', 'rear')}, edges={'cover': -.5, 'rear': -.5},
                      validate=validate, filename='rosevault.json',
                      method='Check the radio lead, both clock tokens, the dropped pulse, original radio bands, '
                             'sorter trace and copper splice on the relay. Check hand direction on both faces.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
