"""Compare the hill crew's dial, the machine sweep and the mirrors leading to the dome."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:8.35,y:0,z:-4.02,yaw:Math.PI},
    machine:{...t.machineLog(k,s),lowPanel:true},south:{x:.5,y:0,z:3.8,yaw:0,lowPanel:true},
    cover:t.coverView(k,s),west:{x:-3.95,y:0,z:-5.6,yaw:.396},
    lane:{x:-4.4,y:0,z:-7.1,yaw:.42},dial:{x:4.15,y:0,z:-10.25,yaw:.375,detailHeight:.56},
    array:{...st[0],lowPanel:true},approach:st[1],radio:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),chart:{x:5.5,y:0,z:-7.1,yaw:0}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-2','frontline-dispatch']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['pointer','dial','sweep','beams','chart','facets','triangles'];"""
SELECT = """const rings={'frontline-salvage':'dial','frontline-foundry':'sweep','parallax-alignment':'chart'};
      if(!rings[m.id] && m.id!=='frontline-screen-2')return m;
      const names={apMarker:'triangles',apFacet:'facets',apBrass:rings[m.id]};
      if(m.id==='frontline-foundry')names.apBeam='beams';
      const faces=m.faces.map(f=>{
        const tag=f.material==='apNeedle' && f.indices.length===3 && m.id==='frontline-salvage'?
          'pointer':names[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'radio'):
        tags = ['dial', 'pointer']
    elif name in ('machine', 'south', 'array'):
        tags = ['sweep', 'beams']
    elif name in ('lane', 'cover', 'west'):
        tags = ['triangles', 'facets']
    elif name in ('dial', 'chart'):
        tags = ['chart']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if tag == 'triangles' and row['groups'][tag] != 3:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the three mirror markers")


HOOD = """
  const id='parallax-baffle',hood=s.meshes.find(m=>m.id===id);
  if(hood){
    const b=s.frontline.cover[1],pose=s.instances.find(i=>i.mesh===id);
    if(!pose || pose.position[0]!==b.x || pose.position[1]!==0 || pose.position[2]!==b.z ||
       pose.rotationY!==0 || pose.scale.some(t=>t!==1))throw Error('Misaligned receiver');
    const bounds=[0,1,2].map(j=>[Math.min(...hood.vertices.map(v=>v[j])),Math.max(...hood.vertices.map(v=>v[j]))]);
    const expected=[[-b.w/2,b.w/2],[0,b.h],[-b.d/2,b.d/2]];
    if(bounds.flat().some((v,i)=>Math.abs(v-expected.flat()[i])>1e-8))throw Error('Receiver envelope');
    shapes[id]={bounds,triangles:hood.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""
# The original survey already uses all seven non-black RGB bit patterns.
# Measure the new two details in their own pass, keeping the same cameras.
# The historic south 2× crop frames only the lens. Keep that close-up
# and step back 1.2 m for a second angle that includes both end panels.
HOOD_CAMERAS = CAMERAS + "poses.across={x:.5,y:0,z:2.6,yaw:0,lowPanel:true};"
HOOD_TAGS = "const tags=['shunt','live'];"
HOOD_SELECT = """
      if(m.id!=='parallax-baffle')return m;
      const labels={apBrass:'maskshunt',apBeam:'masklive'};
      const faces=m.faces.map(f=>labels[f.material]?{...f,material:labels[f.material]}:f);
"""


def check_hood(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', HOOD_CAMERAS).replace('/* GEOMETRY */', GEOMETRY + HOOD)
    capture = CAPTURE.replace('/* TAGS */', HOOD_TAGS).replace('/* SELECT */', HOOD_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='observatory', weather='snow'))
            assert info['revision'] == report['after'] and 'parallax-baffle' in info['shapes']
            poses = {k: report['poses'][k] for k in ('machine', 'across')}
            result = page.evaluate(capture, dict(world='observatory', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['housing'] = result['features']
            assert len(rows) == 12
            for row in rows:
                for tag in ('shunt', 'live'):
                    if row[tag] < 4:
                        report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])
    print('Both receiver faces passed at two zooms and three tiers on both renderers.')


def check(before_url, after_url, output, *, baffle=False):
    # At a shallow angle the near corner points straight through the end cap.
    # Project the visible south corner (x=-1.75, z=-3.6675) to the near plane.
    near_z = -5.6 + (-3.6675 + 5.6) * (3.95 - 2.5) / (3.95 - 1.75)
    west_edge = (near_z + 1.875) / 3.585
    compare_equipment(before_url, after_url, output, world='observatory', title='Parallax', weather='snow',
                      cameras=HOOD_CAMERAS if baffle else CAMERAS, geometry=GEOMETRY + (HOOD if baffle else ''),
                      tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'south'), (), (), ('cover', 'west')],
                      edges={'west': west_edge}, validate=validate,
                      solid_index=1 if baffle else None, filename='baffle.json' if baffle else 'parallax.json',
                      method='Follow the short gap in the brass scales on both faces of the field set and '
                             'sensor to the large star dial. Check the three marked mirrors from the service lane.' +
                             (' Compare against a solid the size of the receiver and keep the original masks.'
                              if baffle else ''))
    if baffle:
        check_hood(after_url, output / 'baffle.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--baffle', action='store_true', help='Require the fitted housing and compare to solid cover')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, baffle=args.baffle)
