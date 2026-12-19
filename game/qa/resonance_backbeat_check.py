"""Read the musicians' five marks and the machine counter through both renderers."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, write


CAMERAS = """const poses={};
  const stops=t.platformViews(k,s,t.coverView(k,s),false);
  for(const [id,name,z] of [['tubes','Five chimes',-3.28],['chart','Boat plate',9.07],
                             ['wire','Patch cord',26.28]]){
    const stop=stops.find(v=>v.name===name);
    if(!stop)throw Error('Missing '+name);
    poses[id]={...stop};
    poses[id+'Return']={...stop,z,yaw:stop.yaw+Math.PI};
  }
"""

GEOMETRY = """const shapes={};
  // These mounts must stay inside the server's solid cover volume.
  for(const [id,index] of [['backbeat-chimes',4],['backbeat-chart',3],['tape-reader',6]]){
    const {x,z,w,d,h}=s.frontline.cover[index], mesh=s.meshes.find(m=>m.id===id);
    if(!mesh || !mesh.vertices.length || mesh.vertices.some(([u,v,r])=>
        Math.abs(u-x)>w/2 || Math.abs(r-z)>d/2 || v<0 || v>h))
      throw Error('Panel outside cabinet '+id);
    shapes[id]={index,points:mesh.vertices.length,faces:mesh.faces.length};
  }
"""

SELECT = """
      if(!['backbeat-chimes','backbeat-chart','tape-reader'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y]=m.vertices[f.indices[0]];
        let tag;
        // Each brass tube has a lengthwise ivory reflection. Count that
        // highlight with the tube so it cannot split a single column in two.
        if(m.id==='backbeat-chimes' && (f.material==='beatAmber' ||
           (f.material==='beatIvory' && f.indices.length===4)))tag='tubes';
        if(m.id==='backbeat-chart' && f.material==='beatAmber' && f.indices.length===4)tag='chart';
        if(m.id==='tape-reader'){
          if(f.material==='beatHull')tag='splice';
          if(f.material==='flCopper' && y<.6)tag='cord';
          if(f.material==='beatAmber' && y>.6 && f.indices.length>4)tag='note';
          if(f.material==='beatIvory' && y>.6 && Math.abs(x+.125)>.75)tag='aerial';
        }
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
        '/* TAGS */', "const tags=['tubes','chart','note','aerial','cord','splice'];")
    report = {'renders': {}, 'issues': []}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(args.url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            setup = page.evaluate(load, dict(world='rio-de-janeiro', weather='pollen'))
            for field in ('revision', 'poses', 'shapes'):
                assert report.setdefault(field, setup[field]) == setup[field]
            rows = page.evaluate(capture, dict(world='rio-de-janeiro', poses=setup['poses'],
                                               canvas=mode == 'Canvas', updated=True))['features']
            page.close()
            report['renders'][mode] = rows
            assert len(rows) == 36
            for row in rows:
                subject = row['name'].removesuffix('Return')
                if subject == 'wire':
                    visible = all(row[k] >= 4 for k in ('note', 'aerial', 'cord', 'splice'))
                else:
                    visible = row['groups'][subject] == 5 and row[subject] >= 20
                if not visible:
                    report['issues'].append([mode, row])
    write(args.output, report)
    assert not report['issues'], report['issues'][:2]
    print('PASS 72 cabinet views, both sides, both magnifications and three detail levels.')


if __name__ == '__main__':
    main()
