"""Compare the Ink Junction press, warning sheets and AI broadcasts across two builds."""
import argparse
from pathlib import Path

from ink_press_check import GEOMETRY as PRESS_MODELS
from paired_inspection import inspect_views


CAMERAS = """
  const press=t.crewView(k,s),relay=t.machineLog(k,s);
  const poses={press:{...press,lowPanel:true},relay:{...relay,lowPanel:true},
    delivery:press.alternate,broadcast:relay.alternate,wall:t.coverView(k,s),bridge:st[1]};
  if(poses.delivery.name!=='Delivery lane'||poses.broadcast.name!=='On air')
    throw Error('Missing press or radio detour');
  for(const p of Object.values(poses)){
    p.closeup={crouching:!!p.lowPanel,y:p.detailHeight??p.y??0};
  }
"""

GEOMETRY = PRESS_MODELS + """
  for(const id of ['frontline-screen-2','broadsheet-posters']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='broadsheet-posters'){
      const wall=s.frontline.cover[4];
      if(m.vertices.some(([x,y,z])=>Math.abs(x-wall.x)>wall.w/2 || y<0 || y>wall.h || Math.abs(z-wall.z)>wall.d/2))
        throw Error('Quill outside the poster case');
    }
  }
"""
MATERIALS = {'quill': 'bsQuill', 'barb': 'bsBarb', 'sample': 'bsSample', 'pulse': 'bsPulse'}
SELECT = """
    if(!['frontline-salvage','frontline-foundry','press-clock-broadcast','broadsheet-posters'].includes(m.id))return m;
    const faces=m.faces.map(f=>f.material==='MATERIAL' ? {...f,material:'mask'+tags[0]} : f);
"""


def compare(before_url, after_url, output):
    report, materials, old, new = inspect_views(
        before_url, after_url, output, world='melbourne', weather='rain', cameras=CAMERAS,
        geometry=GEOMETRY, shaders=MATERIALS, selection=SELECT, editions=('lampline', 'broadsheet'))
    assert len(old) == 5 and new.keys() - old.keys() == {'broadsheet-posters'}
    for mesh in old:
        assert old[mesh]['bounds'] == new[mesh]['bounds'], mesh
    for row in report:
        if row['camera'] != 'bridge':
            assert row['changed'] > 0, row
    for rows in materials.values():
        for row in rows:
            if row['name'] in ('press', 'delivery', 'wall'):
                assert min(row['quill'], row['barb']) > 0, row
            if row['name'] in ('relay', 'broadcast'):
                assert min(row['sample'], row['pulse']) > 0, row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
