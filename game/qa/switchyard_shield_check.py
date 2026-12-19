"""Check the two workshop shields, opposing lenses and shared boarding marks."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from switchyard_tram_check import BELLCRANK, FITTINGS


CAMERAS = """const poses={south:{x:2.15,z:-6,yaw:0},north:{x:2.15,z:8.5,yaw:Math.PI},
    cyan:{x:2.15,z:-8,yaw:0},amber:{x:2.15,z:8,yaw:Math.PI},
    cyanRear:{x:2.15,z:-13,yaw:0},amberRear:{x:2.15,z:13,yaw:Math.PI},
    innerSouth:{x:2.36,z:-.4,yaw:Math.PI},innerNorth:{x:1.745,z:3.15,yaw:0},
    centre:{x:0,z:-8,yaw:0},return:t.returnCrossing(k,s),approach:st[1],
    crew:t.crewView(k,s),arm:t.machineLog(k,s),yard:t.districtView(k)};"""

GEOMETRY = """const shapes={};
  for(const m of s.meshes){
    if(!['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-screen-3','platform-paint'].includes(m.id))continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[m.id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(m.id.startsWith("frontline-screen") && bounds.some(([lo,hi],i)=>lo<(i===1?0:-.5)||hi>(i===1?1:.5)))
      throw Error('Moved panel '+m.id);
    if(m.id==='platform-paint'){
      const stripe=await(await fetch('/assets/depot/boarding.json')).json();
      const [left,right]=bounds[0];
      if(stripe.x!==poses.cyan.x || Math.abs((left+right)/2-stripe.x)>1e-6 || left<1 || bounds[1][1]>0)
        throw Error("Boarding mark no longer follows the platform");
    }
  }
"""

TAGS = """const tags=['guard','clips','tool','sensor','leads','stripe'];"""
SELECT = """if(!['frontline-screen-0','frontline-screen-3','platform-paint'].includes(m.id))return m;
      const names={yardGuard:'guard',yardClip:'clips',yardWrench:'tool',yardSensor:'sensor',
                   yardLead:'leads',yardStripe:'stripe'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('south', 'north', 'cyan', 'amber', 'cyanRear', 'amberRear'):
        tags = ['guard', 'clips', 'tool']
        if name in ('cyanRear', 'amberRear') and row['zoom'] == 1:
            tags.append('stripe')
    elif name in ('innerSouth', 'innerNorth'):
        tags = ['guard', 'clips', 'sensor', 'leads']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output, *, lockplate=False, bellcrank=False):
    compare_equipment(before_url, after_url, output, world='depot', title='Switchyard', weather='ash',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      added_cover=[BELLCRANK] if bellcrank else FITTINGS if lockplate else (),
                      pairs=[(), (), ('south', 'innerSouth'), (), (), ('north', 'innerNorth')],
                      edges={'north': -.5, 'innerNorth': -.5}, validate=validate, filename='shields.json',
                      method='Compare the same viewpoints on both builds. Test the tool on each platform, '
                             'the two cut leads and lens facing the yard, and floor paint from the rear marks.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--lockplate', action='store_true')
    mode.add_argument('--bellcrank', action='store_true')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, lockplate=args.lockplate, bellcrank=args.bellcrank)
