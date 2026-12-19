"""Check the working bell and the severed wire over Rosevault’s luggage."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from rosevault_signal_check import WAYBILL_GEOMETRY


CAMERAS = """const poses={};
 for(const reverse of [false,true]){
  const views=t.platformViews(k,s,t.coverView(k,s),reverse);
  const luggage=views[4],slot=views[5];
  if(luggage.name!=="Left luggage"||slot.name!=="Platform 02")throw Error("Unexpected station walk");
  poses[reverse?"clamp":"bell"]=luggage;
  poses[reverse?"sort":"letter"]=slot;
 }"""
TAGS = "const tags=['bell','striker','pull','coil','jaws','scan','ends'];"
SELECT = """
      if(m.id!=='frontline-screen-2')return m;
      const faces=m.faces.map(f=>{
        const vertices=f.indices.map(i=>m.vertices[i]),z=Math.abs(vertices[0][2]),mat=f.material;
        let tag;
        if(mat==='districtBrass' && vertices.length===4 &&
           vertices.every(([x,y,d])=>50-100*x*Math.sign(d)>65 && y>.666 && Math.abs(d)<=.441) &&
           vertices.some(v=>Math.abs(v[2])!==z))tag='bell';
        if(z===.444 && ['districtBrass','flCopper'].includes(mat))tag='striker';
        if(z===.439 && mat==='clock-lacquer')tag='pull';
        if(z===.424 && mat==='flCopper')tag='coil';
        if(z===.443 && mat==='clock-deepgreen')tag='jaws';
        if(z===.445 && mat==='flGlow')tag='scan';
        if(z===.424 && mat==='flChalk' && vertices.every(([x,y,d])=>50-100*x*Math.sign(d)>55 && y>.84))tag='ends';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'bell': ('bell', 'striker', 'pull', 'coil'),
                'clamp': ('bell', 'striker', 'jaws', 'scan', 'ends')}
    groups = {'jaws': 2, 'ends': 2}
    for label in required.get(row['name'], ()):
        if row[label] < 4 or row['groups'][label] < groups.get(label, 1):
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} missing {label}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='yerevan', title='Rosevault',
                      weather='dust', cameras=CAMERAS, geometry=WAYBILL_GEOMETRY, tags=TAGS,
                      # The relay occupies the east edge behind the return slot.
                      select=SELECT, pairs=[], edges={'sort': -.5},
                      walls={(-4.5, 9.5): ('bell', 'clamp'), (-5.5, 4): ('letter', 'sort')},
                      validate=validate, filename='postbell.json',
                      method='Read the bell and radio from the south and the clamps and split wire from the north. '
                             'Retain both neighbouring Platform 02 views as controls.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
