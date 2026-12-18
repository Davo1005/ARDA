"""Follow the hidden broadcast schedule past the binders and the machine index."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    stamp:t.crewView(k,s),back:{x:-11.739,y:0,z:-11.44,yaw:Math.PI,lowPanel:true},
    index:{...t.machineLog(k,s),lowPanel:true},west:{x:9.07,y:0,z:8,yaw:Math.PI/2,lowPanel:true},
    case:t.coverView(k,s),shelf:{x:4,y:0,z:-26.4,yaw:0},
    window:{x:-1.3,y:0,z:-17,yaw:.43,lowPanel:true},
    mast:{x:-9.1,y:0,z:-34,yaw:.134,detailHeight:5.14},
    relay:{...st[0],lowPanel:true},approach:st[1],radio:st[2],return:t.returnCrossing(k,s),
    court:{x:-6,y:0,z:-25.2,yaw:0},hall:t.districtView(k)};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-folio']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['ribbon','spines','scanned','gap','window','braces','aerial'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-folio'].includes(m.id))return m;
      const names={bmRibbon:m.id==='frontline-salvage'?'ribbon':'window',bmCloth:'spines',
                   bmLive:'scanned',bmRepair:'braces',bmSplice:'aerial'};
      if(m.id==='frontline-foundry')names.bmGap='gap';
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);
"""


def validate(mode, row, issues):
    name = row['name']
    required = {
        'stamp': ['ribbon'] if row['zoom'] == 1 else [], 'back': ['ribbon'], 'radio': ['ribbon'],
        'index': ['scanned', 'gap'], 'west': ['scanned', 'gap'], 'relay': ['scanned', 'gap'],
        'case': ['spines'], 'shelf': ['spines'], 'window': ['window', 'braces'],
        'mast': ['aerial']
    }
    for tag in required.get(name, []):
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if tag in ('spines', 'scanned') and row['groups'][tag] != 4:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the four {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='cinder-library', title='Cinder Library', weather='ash',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('stamp', 'back'), ('index', 'west'), (), ('case', 'shelf')],
                      edges={}, validate=validate, filename='cinder.json',
                      method='Follow the ribbon from the radio to the sill. Resolve the four spines and '
                             'four electronic entries with the fifth slot vacant. Inspect the mast repairs.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
