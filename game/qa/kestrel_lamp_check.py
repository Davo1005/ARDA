"""Follow a stranded passenger's light from the rescue radio to the machine reader."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),west:{x:-11.65,y:0,z:-17.47,yaw:Math.PI/2},
    lens:t.machineLog(k,s),east:{x:24.45,y:0,z:10,yaw:-Math.PI/2},
    cases:t.coverView(k,s),reverse:{x:10.36,y:0,z:-27,yaw:0},
    watch:{x:7,y:0,z:-30.5,yaw:.708,detailHeight:6.1},
    flash:{x:29.5,y:0,z:6.75,yaw:-2.791,detailHeight:6.1},
    radio:st[0],approach:st[1],array:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),cabin:{x:21.375,y:0,z:-33.5,yaw:0,detailHeight:6.1}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-relay']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['lamp','glove','belt','ridge','radio','lens','case'];"""
SELECT = """const equipment={'frontline-salvage':'radio','frontline-foundry':'lens','frontline-screen-1':'case'};
      if(!equipment[m.id] && m.id!=='frontline-relay' && m.id!=='kestrel-snow-ridges')return m;
      const faces=m.faces.map(f=>{
        let tag;
        if(f.material==='ltAmber')tag=equipment[m.id] || (m.vertices[f.indices[0]][1]>7.25?'lamp':'belt');
        if(f.material==='ltGlove')tag='glove';
        if(f.material==='ltShade')tag='ridge';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = {
        'crew': ['radio'], 'west': ['radio'], 'radio': ['radio'],
        'lens': ['lens'], 'east': ['lens'], 'array': ['lens'],
        'cases': ['case'], 'reverse': ['case'],
        'watch': ['lamp', 'glove', 'belt'], 'flash': ['lamp', 'glove', 'belt'],
        'cabin': ['lamp', 'glove', 'belt'], 'return': ['ridge']
    }
    for tag in required.get(name, []):
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if tag == 'lens' and row['groups'][tag] != 6:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate both sets of marks on the lens")
        if tag in ('radio', 'case') and row['groups'][tag] != 3:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the three marks on the {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='kestrel-cableway', title='Kestrel Cableway', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'west'), ('lens', 'east'), (), ('cases', 'reverse')],
                      edges={'reverse': -.5}, validate=validate, filename='kestrel.json',
                      method='Trace the amber marks on both sides of the rescue radio, cargo case and machine lens. '
                             'Look back to the lamp in the gondola against the snow.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
