"""Check the repaired bowl and the growers’ kiln tiles on both faces of the crossing."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, write


CAMERAS = """const poses={};
  const stops=t.platformViews(k,s,t.coverView(k,s),false);
  for(const [id,name,index] of [['split','Split rim',4],['brush','Gold brush',4],
                               ['bird','Seed bird',3],['gold','Gold repair',3]]){
    const stop=stops.find(v=>v.name===name);
    if(!stop)throw Error('Missing '+name);
    const {x,z}=s.frontline.cover[index];
    poses[id]={...stop,featureColumns:[224,576]};
    // The firing plant wall leaves less room behind the second grille.
    const back=index===3 ? -13.94 : 2*z-stop.z;
    poses[id+'Return']={...poses[id],x:2*x-stop.x,z:back,yaw:stop.yaw+Math.PI};
  }
  // The workshop wall blocks the straight view of the brush. Step out
  // past the corner and look diagonally across the open lane.
  Object.assign(poses.brushReturn,{x:2.2,z:-3.65,yaw:Math.atan2(-.087-2.2,-6.16+3.65)});
"""

GEOMETRY = """const shapes={};
  for(const [id,index] of [['seedling-sorter',4],['seedling-growers',3]]){
    const {x,z,w,d,h}=s.frontline.cover[index],mesh=s.meshes.find(m=>m.id===id);
    const mounts=s.instances.filter(i=>i.mesh===id);
    if(mounts.length!==1)throw Error('Unexpected tile count for '+id);
    const {position:[cx,cy,cz],rotationY,scale}=mounts[0];
    // Check both halves against the server bounds and the centre grille.
    if(rotationY || scale.some(v=>v!==1) || !mesh?.vertices.length ||
       mesh.vertices.some(([u,v,r])=>Math.abs(cx+u-x)>w/2 || Math.abs(cz+r-z)>d/2 ||
         cy+v<0 || cy+v>h || Math.abs(cx+u-x)<.59))
      throw Error('Tile outside its field '+id);
    shapes[id]={index,points:mesh.vertices.length,faces:mesh.faces.length};
  }
"""

SELECT = """
      if(!['seedling-sorter','seedling-growers'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,,z]=m.vertices[f.indices[0]];
        const bowl=(x*z>0)===(m.id==='seedling-sorter');
        let tag;
        if(bowl){
          tag={seedClay:'split',seedLacquer:'gold',seedFault:'reject',seedVein:'leaves'}[f.material];
        }else if(m.id==='seedling-sorter'){
          if(f.material==='seedLacquer')tag='brush';
        }else if(f.material==='seedLacquer' && f.indices.length===6)tag='seeds';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    load = LOAD.replace('/* CAMERAS */', CAMERAS).replace('/* GEOMETRY */', GEOMETRY)
    capture = CAPTURE.replace('/* SELECT */', SELECT).replace(
        '/* TAGS */', "const tags=['split','gold','reject','leaves','brush','seeds'];")
    report = {'renders': {}, 'issues': []}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(args.url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            setup = page.evaluate(load, dict(world='seoul', weather='ash'))
            for field in ('revision', 'poses', 'shapes'):
                assert report.setdefault(field, setup[field]) == setup[field]
            rows = page.evaluate(capture, dict(world='seoul', poses=setup['poses'],
                                               canvas=mode == 'Canvas', updated=True))['features']
            page.close()
            report['renders'][mode] = rows
            assert len(rows) == 48
            for row in rows:
                subject = row['name'].removesuffix('Return')
                marks = {'split': ('split', 'reject'), 'brush': ('brush',),
                         'bird': ('seeds',), 'gold': ('gold', 'leaves')}
                if not all(row[k] >= 12 for k in marks[subject]):
                    report['issues'].append([mode, row])
    write(args.output, report)
    assert not report['issues'], report['issues'][:2]
    print('PASS 96 kiln tile views, both sides, both magnifications and three detail levels.')


if __name__ == '__main__':
    main()
