"""Read the Cloudbell fill marks, paired needles, pressure peaks and roof stay."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-15.72,y:0,z:-6.6,yaw:-1.77},
    machine:t.machineLog(k,s),opposite:{x:14.21,y:0,z:-1,yaw:Math.PI/2},
    cover:t.coverView(k,s),rear:{x:12.83,y:0,z:7.15,yaw:2.2,lowPanel:true},
    gauges:{x:20.05,y:0,z:4.875,yaw:-1.5,lowPanel:true},
    vent:{x:33,y:0,z:32,yaw:-2.37314201999875,detailHeight:9.8},
    relay:st[0],approach:st[1],pump:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),brace:{x:34,y:0,z:17,yaw:Math.atan2(-29,-17),detailHeight:9.8}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-canopy']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['peaks','fill','limit','cool','hot','threshold','prop'];"""
SELECT = """const names={vtLimit:'limit',vtWater:'fill',vtProp:'prop'};
      // A relay is visible behind the reverse cabinet. Count its limit separately.
      if(m.id==='frontline-foundry')Object.assign(names,{vtPeak:'peaks',vtCool:'fill',vtLimit:'threshold'});
      const faces=m.faces.map(f=>{
        let tag=names[f.material];
        if(m.id==='frontline-screen-0' && f.indices.length===3){
          if(f.material==='vtCool')tag='cool';
          if(f.material==='vtPeak')tag='hot';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'pump'):
        marks = {'fill': 3, 'limit': 3}
    elif name in ('machine', 'opposite', 'relay'):
        marks = {'peaks': 2, 'fill': None, 'threshold': None}
    elif name in ('gauges', 'cover', 'rear'):
        marks = {'cool': 1, 'hot': 1, 'limit': 2}
    elif name in ('vent', 'brace', 'line'):
        marks = {'prop': None}
    else:
        return
    for tag, count in marks.items():
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if count and row['groups'][tag] != count:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate {count} marks in {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='cloudbell-conservatory',
                      title='Cloudbell Conservatory', weather='pollen',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      edges={}, validate=validate, filename='cloudbell.json',
                      method='Follow the three levels from the tanks to the paired needles and '
                             'two peaks above the safe line. Check the gold prop from the roof views.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
