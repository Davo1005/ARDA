"""Compare Coalclay at fixed times on two published builds. Use Chrome and Playwright."""
import argparse
from pathlib import Path

from equipment_comparison import compare_equipment


CAMERAS = """  const poses={van:st[0],jars:t.crewView(k,s),charger:t.coverView(k,s),display:t.machineLog(k,s),
    bank:st[2],approach:st[1],return:t.returnCrossing(k,s),kilns:{x:16.78,y:1.4,z:-23,yaw:1.577}};
"""

GEOMETRY = """  const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','outer-works-E']){
    const m=s.meshes.find(m=>m.id===id),i=s.instances.find(i=>i.mesh===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='outer-works-E' && i.position[0]-bounds[2][1]*i.scale[2]<=a.halfSize)
      throw Error('Kilns intrude on the playfield');
  }
"""

TAGS = """const tags=['cream','teal','gold','left','middle','right','cells'];"""
SELECT = """      if(!['frontline-salvage','frontline-foundry','outer-works-E'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const x=m.vertices[f.indices[0]][0];let label;
        if(m.id==='frontline-salvage'){
          if(f.material==='clayGold')label='gold';
          else if(f.material==='claySlip'||f.material==='clayCeladon')label=x<-.2?'cream':'teal';
        }
        if(f.material==='clayShutter')label=x< -8?'left':x<1?'middle':'right';
        // The reel lamp below the rack shares the strip's material.
        // Keep the five-fuse check confined to the row above the cells.
        if(m.id==='frontline-foundry' && f.material==='clayFuse' &&
           f.indices.every(i=>m.vertices[i][1]>.9))label='cells';
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('van', 'jars') and min(row[k] for k in ('cream','teal','gold'))<4:
        issues.append(f'{mode} {name} missing jar or seam')
    if name in ('return', 'kilns') and min(row[k] for k in ('left','middle','right'))<12:
        issues.append(f'{mode} {name} missing shutter')
    if name in ('display','charger','bank') and row['zoom']==1 and row['bars']!=5:
        issues.append(f'{mode} {name} fuse count {row["bars"]}')


def check(before_url, after_url, output):
    # The van is seen obliquely. Aim along its rear corner.
    compare_equipment(before_url, after_url, output, world='gyumri', title='Coalclay', weather='snow',
                      cameras=CAMERAS, geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('jars', 'van'), ('charger', 'display')], edges={'van': .694},
                      validate=validate, filename='coalclay.json',
                      method='Count separate lit columns on the fuse strip at normal zoom.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
