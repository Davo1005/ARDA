"""Compare the dyers' water jars with the pump, the suspended reader and both meters."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-10.5,z:-15.1,yaw:Math.PI-.174},
    machine:t.machineLog(k,s),opposite:{x:1,z:11.3,yaw:0},
    cover:t.coverView(k,s),rear:{x:4,z:-15.2,yaw:Math.atan2(3.4,-4),lowPanel:true},
    jars:{x:7.4,z:-14.25,yaw:Math.PI,lowPanel:true},
    lens:{x:-8.64,z:-27.54,yaw:.659,detailHeight:4.55},
    pump:st[0],approach:st[1],array:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),roller:{x:1,z:-27,yaw:.081,detailHeight:4.55}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-canopy','frontline-meter']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['cart','jar','found','empty','levels','scanned','gap'];"""
SELECT = """const names={dcWater:'cart',dcBlue:'found',dcEmpty:'empty',dcGlaze:'levels'};
      if(m.id==='frontline-screen-0')names.dcWater='jar';
      if(m.id==='frontline-canopy')Object.assign(names,{dcBlue:'scanned',dcEmpty:'gap'});
      const faces=m.faces.map(f=>{
        const tag=names[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'pump'):
        marks = {'cart': 3}
    elif name in ('machine', 'opposite', 'array'):
        marks = {'found': 2, 'empty': 1, 'levels': 2}
    elif name in ('jars', 'rear'):
        marks = {'jar': 3}
    elif name == 'line' and row['zoom'] == 2:
        # The original ground zoom frames the gateway below the cable.
        # Only Census lens raises the eye to inspect the tally at 2×.
        if row['scanned'] or row['gap']:
            issues.append(f'{mode} the overhead panel has entered the gateway sightline')
        return
    elif name in ('lens', 'roller', 'line'):
        marks = {'scanned': 2, 'gap': 1}
    elif name == 'return':
        marks = {'found': 2, 'empty': 1}
    elif name == 'cover':
        if row['jar']:
            issues.append(f"{mode} the closed side exposes a jar")
        return
    else:
        return
    for tag, count in marks.items():
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if count and row['groups'][tag] != count:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate {count} marks in {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='marrakesh',
                      title='Dyer’s Cut', weather='dust',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      edges={'back': -.5}, validate=validate, filename='dyer.json',
                      method='Follow three water marks to three jars hidden behind a screen. '
                             'Read two blue returns and one missing drop on the lens and the meters.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
