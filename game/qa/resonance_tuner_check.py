"""Inspect the crew's reel deck, the matching tape clamp and the radio approaches."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """const poses={
    spools:{x:-5.86,z:-9.65,yaw:0,lowPanel:true},reader:{x:-.125,z:17.3,yaw:0,lowPanel:true},
    reverse:{x:-5.86,z:-2.43,yaw:Math.PI,lowPanel:true},strip:{x:-.125,z:24.7,yaw:Math.PI,lowPanel:true},
    field:{x:-5,z:-9.9,yaw:0,lowPanel:true},centre:{x:-.125,z:16.75,yaw:0,lowPanel:true},
    start:{x:5.25,z:-13.5,yaw:0},old:{x:1,z:-14,yaw:0},lane:{x:-7,z:-13.5,yaw:.22},
    notes:t.crewView(k,s),loop:t.machineLog(k,s),bank:t.coverView(k,s),
    approach:st[1],return:t.returnCrossing(k,s)};"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['reel','splice','oxide','jaws','wire'];"""
SELECT = """if(!['frontline-salvage','tape-reader'].includes(m.id))return m;
      const names={tapeReel:'reel',tapeJoin:'splice',tapeTrack:'oxide',tapeClamp:'jaws',tapeWire:'wire'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('spools', 'field', 'reverse'):
        tags = ['reel', 'splice', 'oxide']
    elif name in ('reader', 'strip', 'centre'):
        tags = ['reel', 'splice', 'jaws', 'wire']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='rio-de-janeiro', title='Resonance', weather='pollen',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('spools', 'reverse'), (), (), (), (), (), ('reader', 'strip')],
                      edges={}, validate=validate,
                      filename='tuner.json', method='Compare fixed camera poses on both releases. Read the '
                      'crew reels, the splice on both decks and the automatic reader contacts.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
