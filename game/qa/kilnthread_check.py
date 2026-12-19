"""Verify the joined hoopoe on the potters’ jar and the matching split stamp at the charger."""
import argparse
from pathlib import Path

from coalclay_check import GEOMETRY
from equipment_comparison import compare_equipment


CAMERAS = """const poses={van:st[0],jars:t.crewView(k,s),charger:t.coverView(k,s),
    display:t.machineLog(k,s),bank:st[2],approach:st[1]};
if(poses.jars.name!=='Mended jar'||poses.display.name!=='Power diversion')
  throw Error('Unexpected potters’ route');
"""
TAGS = "const tags=['bird','crest','staples','jaws','thread','turns','shards'];"
SELECT = """
      if(!['frontline-salvage','frontline-foundry'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const points=f.indices.map(i=>m.vertices[i]),mat=f.material;
        const at=d=>points.every(v=>Math.abs(Math.abs(v[2])-d)<1e-6);
        let tag;
        if(mat==='kilnWing')tag='bird';
        if(mat==='kilnCrest')tag='crest';
        if(m.id==='frontline-salvage'){
          if(mat==='clayWire'&&points.every(([x,y])=>x>=-.365&&x<=-.24&&y>.70))tag='staples';
        }else{
          if(mat==='flSteel'&&at(.486))tag='jaws';
          if(mat==='clayWire'&&at(.487))tag='thread';
          if(mat==='clayWire'&&at(.489))tag='turns';
          if(mat==='claySlip'&&at(.481))tag='shards';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'jars': ('bird', 'crest', 'staples'),
                'charger': ('bird', 'crest', 'jaws', 'thread', 'turns', 'shards'),
                'display': ('bird', 'crest', 'jaws', 'thread', 'turns', 'shards')}
    for tag in required.get(row['name'], ()):
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare_equipment(args.before_url, args.after_url, args.output, world='gyumri', title='Coalclay',
                      weather='snow', cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('jars', 'van'), ('charger', 'display')], edges={'van': .694},
                      validate=validate, filename='kilnthread.json',
                      method='Count the painted feathers, crest and three staples at the van. Check the two '
                             'ceramic fragments, jaws, thread and winding reel on both approaches to the bank.')
