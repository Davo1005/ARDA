"""Compare both pontoon faces, the ferry deck and the original landing controls."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment
from rime_release_check import GEOMETRY as LOCK_GEOMETRY


CAMERAS = """const poses={
    sail:{x:-7.5,z:-18.15,yaw:Math.atan2(7.5,1.07)},signal:{x:7.5,z:-16.02,yaw:-Math.PI/2},
    cyan:{x:-10,z:-17,yaw:Math.atan2(18,-2)},amber:{x:8,z:-19,yaw:Math.atan2(-18,2)},
    seventh:{x:-12,z:-19.5,yaw:Math.atan2(22.5,6.5)},fifth:{x:10.5,z:-13,yaw:Math.atan2(-22.5,-6.5)},
    gate:{x:0,z:-22.25,yaw:Math.PI},deck:{x:-.75,z:-20.9,y:1.1,yaw:0},
    crew:t.crewView(k,s),market:{x:-17.15,z:-8.4,yaw:Math.atan2(-2.35,-2.1)},
    lock:t.machineLog(k,s),release:{x:12.1,z:-8.15,yaw:Math.atan2(-3.1,1.15)+.017,lowPanel:true},
    approach:st[1],return:t.returnCrossing(k,s)};"""

GEOMETRY = LOCK_GEOMETRY + """
  const boom=s.meshes.find(m=>m.id==='ferry-boom');
  if(boom){
    const canal=a.blocks.find(b=>b.x===0 && b.z===-7.45);
    if(!canal)throw Error('Missing central canal');
    const bounds=[0,1,2].map(j=>[Math.min(...boom.vertices.map(v=>v[j])),Math.max(...boom.vertices.map(v=>v[j]))]);
    for(const [x,y,z] of boom.vertices){
      if(Math.abs(x-canal.x)>=canal.w/2 || Math.abs(z-canal.z)>=canal.d/2)
        throw Error('Ferry screen left its canal');
    }
    shapes[boom.id]={bounds,triangles:boom.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['float','sail','signal','cord','stripe'];"""
SELECT = """if(m.id!=='ferry-boom')return m;
      const names={boomFloat:'float',boomSail:'sail',boomSignal:'signal',boomCord:'cord',boomLinen:'stripe'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);"""


def validate(mode, row, issues):
    if row['name'] in ('sail', 'cyan', 'seventh'):
        required = ['sail', 'cord', 'stripe']
        if row['name'] == 'sail':
            required.append('float')
    elif row['name'] in ('signal', 'amber', 'fifth'):
        required = ['signal', 'stripe']
    else:
        return
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {row['name']} {row['zoom']}× tier {row['tier']} lost {tag}")


def check(before_url, after_url, output):
    compare_equipment(before_url, after_url, output, world='stockholm', title='Rime Ferry', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'market'), ('lock', 'release')], edges={'market': .59},
                      validate=validate, filename='boom.json',
                      method='Compare the same bank and deck viewpoints. Check the mooring cords, '
                             'float, sail stitching and interlock pulses. Keep the nursery and lock masks.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
