"""Compare Rosevault's lever keys, locking clamps and two faces of the mail slot."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from rosevault_signal_check import WAYBILL_GEOMETRY


CAMERAS = """const poses={};
 for(const reverse of [false,true]){
  const views=t.platformViews(k,s,t.coverView(k,s),reverse);
  const points=views[3],slot=views[5];
  if(points.name!=="Points levers"||slot.name!=="Platform 02")throw Error("Unexpected station walk");
  poses[reverse?"lock":"lever"]=points;
  poses[reverse?"sort":"letter"]=slot;
 }"""
TAGS = "const tags=['key','post','clamp','eye','seal','scan','punch'];"
SELECT = """
      if(!['frontline-screen-0','frontline-screen-6'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const z=m.vertices[f.indices[0]][2],mat=f.material;
        let tag;
        if(m.id==='frontline-screen-6'){
          if((z===-.43||z===-.431)&&mat==='flChalk')tag='key';
          if(z===-.43&&mat==='flLamp')tag='post';
          if(z===.431&&mat==='flLamp')tag='clamp';
          if(z===.429&&mat==='flGlow')tag='eye';
        }else{
          if(z===-.44&&mat==='clock-lacquer'&&f.indices.length===16)tag='seal';
          if(z===.442&&mat==='flGlow')tag='scan';
          if(Math.abs(z)===.429&&mat==='flRubber')tag='punch';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'lever': ('key', 'post'), 'lock': ('clamp', 'eye'),
                'letter': ('seal', 'punch'), 'sort': ('scan', 'punch')}
    groups = {'key': 2, 'post': 2, 'clamp': 2, 'eye': 2, 'punch': 4}
    for label in required[row['name']]:
        if row[label] < 4 or row['groups'][label] < groups.get(label, 1):
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} missing {label}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='yerevan', title='Rosevault',
                      weather='dust', cameras=CAMERAS, geometry=WAYBILL_GEOMETRY, tags=TAGS,
                      # The relay occupies the east edge behind the return slot.
                      select=SELECT, pairs=[], edges={'sort': -.5},
                      walls={(-.4, 14): ('lever', 'lock'), (-5.5, 4): ('letter', 'sort')},
                      validate=validate, filename='lastpost.json',
                      method='Follow the guided points and Platform 02 views from both sides. '
                             'Test the seals, terminals, clamps, scanner and ticket perforations.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
