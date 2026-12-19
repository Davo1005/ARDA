"""Check the potters' three-feather key and the severed feeder at Coalclay."""
import argparse
from pathlib import Path

from coalclay_yard_check import GEOMETRY as YARD_GEOMETRY
from equipment_comparison import compare_equipment


CAMERAS = """const crew=t.crewView(k,s),display=t.machineLog(k,s);
  const poses={jars:crew,yard:crew.alternate,charger:t.coverView(k,s),display,
    kilns:display.alternate,van:st[0],bank:st[2],return:t.returnCrossing(k,s)};
"""
GEOMETRY = YARD_GEOMETRY + """
  const kiln=s.meshes.find(m=>m.id==='rekindle-firebox');
  if(kiln){
    if(kiln.vertices.some(([x,y,z])=>x<=a.halfSize || z>=-28.9 || z<=-31.6))
      throw Error('Mark away from the right-hand kiln shoulder');
    for(const id of ['coalclay-rack','rekindle-firebox']){
      const m=s.meshes.find(m=>m.id===id);
      if(m.faces.filter(f=>f.material==='rkNick').length!==3)
        throw Error('Expected three feather shafts per key');
    }
  }
"""
TAGS = """const tags=['vanFeathers','eye','rack','cable','jaw','firebox','shafts'];"""
SELECT = """const labels={
  'frontline-salvage':{rkFeather:'vanFeathers',rkEye:'eye'},
  'coalclay-rack':{rkFeather:'rack'},'rekindle-firebox':{rkFeather:'firebox',rkNick:'shafts'},
  'frontline-foundry':{rkCable:'cable',rkJaw:'jaw'}
}[m.id];
if(!labels)return m;
const faces=m.faces.map(f=>labels[f.material]?{...f,material:'mask'+labels[f.material]}:f);"""
REQUIRED = {
    'jars': ('vanFeathers','eye'), 'van': ('vanFeathers',), 'yard': ('rack',),
    'charger': ('cable','jaw'), 'display': ('cable','jaw'), 'bank': ('cable',),
    'kilns': ('firebox','shafts'), 'return': ('firebox',),
}


def validate(mode, row, issues):
    for tag in REQUIRED[row['name']]:
        if row[tag] < 3:
            issues.append(f"{mode} {row['name']} {row['zoom']}x tier {row['tier']} lost {tag}")


def check(before, after, out):
    compare_equipment(before, after, out, world='gyumri', title='Rekindle', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('jars','van'), ('charger','display')], edges={'van': .694},
                      validate=validate, filename='rekindle.json',
                      method='Locate the three copper feathers, the cut ends and jaws, and the marked '
                             'outer firebox with the kiln puzzle dormant.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    check(args.before, args.after, args.out)
