"""Measure the ridge stamp, cancelled hole and light in both station gates."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from rosevault_signal_check import WAYBILL_GEOMETRY


CAMERAS = """const poses={};
  for(const reverse of [false,true]){
    const [ticket,gate]=t.platformViews(k,s,t.coverView(k,s),reverse).slice(6);
    if(ticket.name!=='Ticket punch'||gate.name!=='Optical gate')throw Error('Unexpected panel order');
    poses[reverse?'reject':'ticket']=ticket;
    poses[reverse?'scope':'patch']=gate;
  }
"""
TAGS = "const tags=['ridge','hole','cancel','scan','sun','slit','wire'];"
SELECT = """
      const faces=m.faces.map(f=>{
        const z=m.vertices[f.indices[0]][2],mat=f.material;
        let tag;
        if(m.id==='frontline-screen-3'){
          if(z===-.43&&mat==='clock-deepgreen')tag='ridge';
          if(z===-.436&&mat==='flLamp')tag='hole';
          if(z===.436&&mat==='clock-lacquer')tag='cancel';
          if(z===.437&&mat==='flGlow')tag='scan';
        }
        if(m.id==='frontline-screen-5'){
          if(z===-.42&&mat==='flLamp'&&f.indices.length===10)tag='sun';
          if(z===.421&&mat==='flGlow')tag='slit';
          if(Math.abs(z)===.432&&mat==='flCopper')tag='wire';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    required = {'ticket': ['ridge', 'hole'], 'reject': ['cancel', 'scan'],
                'patch': ['sun', 'wire'], 'scope': ['slit', 'wire']}
    for label in required[row['name']]:
        if row[label] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} missing {label}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='yerevan', title='Rosevault',
                      weather='dust', cameras=CAMERAS, geometry=WAYBILL_GEOMETRY, tags=TAGS,
                      select=SELECT, pairs=[], edges={},
                      walls={(-.8, -3.7): ('ticket', 'reject'), (2.1825, -11.5): ('patch', 'scope')},
                      validate=validate, filename='sidelight.json',
                      method='Use the last two guided station poses in each direction. '
                             'Isolate the fourth hole, scan, cancellation and optical cover.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
