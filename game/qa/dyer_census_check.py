"""Compare the dyers' water jars with the pump, the suspended reader and both meters."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-10.5,z:-15.1,yaw:Math.PI-.174},
    machine:t.machineLog(k,s),opposite:{x:1,z:11.3,yaw:0},
    cover:t.coverView(k,s),rear:{x:4,z:-15.2,yaw:Math.atan2(3.4,-4),lowPanel:true},
    jars:{x:7.4,z:-14.25,yaw:Math.PI,lowPanel:true},
    lens:{x:-8.64,z:-27.54,yaw:.659,detailHeight:4.55},
    pump:st[0],approach:st[1],array:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),roller:{x:1,z:-27,yaw:.081,detailHeight:4.55}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-canopy','frontline-meter']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['cart','jar','found','empty','levels','scanned','gap'];"""
SELECT = """const names={dcWater:'cart',dcBlue:'found',dcEmpty:'empty',dcGlaze:'levels'};
      if(m.id==='frontline-screen-0')names.dcWater='jar';
      if(m.id==='frontline-canopy')Object.assign(names,{dcBlue:'scanned',dcEmpty:'gap'});
      const faces=m.faces.map(f=>{
        const tag=names[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'pump'):
        marks = {'cart': 3}
    elif name in ('machine', 'opposite', 'array'):
        marks = {'found': 2, 'empty': 1, 'levels': 2}
    elif name in ('jars', 'rear'):
        marks = {'jar': 3}
    elif name == 'line' and row['zoom'] == 2:
        # The original ground zoom frames the gateway below the cable.
        # Only Census lens raises the eye to inspect the tally at 2×.
        if row['scanned'] or row['gap']:
            issues.append(f'{mode} the overhead panel has entered the gateway sightline')
        return
    elif name in ('lens', 'roller', 'line'):
        marks = {'scanned': 2, 'gap': 1}
    elif name == 'return':
        marks = {'found': 2, 'empty': 1}
    elif name == 'cover':
        if row['jar']:
            issues.append(f"{mode} the closed side exposes a jar")
        return
    else:
        return
    for tag, count in marks.items():
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if count and row['groups'][tag] != count:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate {count} marks in {tag}")


MASONRY = [dict(x=8, z=z, width=4.8, depth=depth, axis='z', startY=start, endY=end)
           for z, depth, start, end in [(-8, 12, 0, 3), (2, 8, 3, 3), (11, 10, 3, 0)]]

SELVAGE_CAMERAS = CAMERAS + """
  poses.indigo={x:7.4,z:-22.62,yaw:0,lowPanel:true};
  poses.fringe={x:5.06,z:-21.86,yaw:Math.atan2(2.34,2.66),lowPanel:true};
  poses.hem={x:9.95,z:-22.26,yaw:Math.atan2(-2.55,3.06),lowPanel:true};
  poses.reader={x:8,z:-2.96,y:2.76,yaw:0};
  poses.lead={x:6.24,z:-2.96,y:2.76,yaw:Math.atan2(1.76,7.83)};
  poses.slope={x:8,z:-15,yaw:0};
  poses.stairs={x:8,z:17.6,yaw:Math.PI};
"""

SELVAGE_SELECT = """
      if(m.id!=='frontline-canopy' && m.id!=='frontline-screen-0')return m;
      const faces=m.faces.map(f=>{
        const [,y]=m.vertices[f.indices[0]];
        let tag;
        if(f.material==='svCotton')tag='heron';
        if(f.material==='svPool')tag=y>.4?'drop':'ripples';
        if(f.material==='svScan')tag='ports';
        if(f.material==='svFault')tag='broken';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


# Keep the original masonry transition test available. On a later build the
# terrace already blocks pulses, and both sides of the screen use jade thread.
INDIGO_SELECT = """
      if(m.id!=='frontline-canopy' && m.id!=='frontline-screen-0')return m;
      const faces=m.faces.map(f=>{
        const [,y,z]=m.vertices[f.indices[0]];
        let tag;
        if(m.id==='frontline-canopy'){
          if(f.material==='svScan')tag='ports';
          if(f.material==='svFault')tag='broken';
        }else if(z<0){
          if(f.material==='svCotton' && y>.4)tag='heron';
          if(f.material==='svPool' && y>.5)tag='drop';
          if(f.material==='svPool' && y<.27)tag='ripples';
        }else{
          if(f.material==='svScan')tag='seals';
          if(f.material==='svPool' && z>.41)tag='knots';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def check_ledger(url, path, *, indigo=False):
    report = json.loads(path.read_bytes())
    old, new = report['models']
    assert old['frontline-screen-0']['bounds'] == new['frontline-screen-0']['bounds']
    load = LOAD.replace('/* CAMERAS */', SELVAGE_CAMERAS).replace('/* GEOMETRY */', GEOMETRY)
    counts = dict(heron=None, drop=1, ripples=3, ports=2, broken=1)
    weave, ledger = ('heron', 'drop', 'ripples'), ('ports', 'broken')
    required = dict(indigo=weave, fringe=weave, hem=weave, reader=ledger, lead=ledger)
    if indigo:
        counts.update(seals=2, knots=3)
        required['jars'] = ('seals', 'knots')
    capture = CAPTURE.replace('/* TAGS */', 'const tags='+json.dumps(list(counts))+';')
    capture = capture.replace('/* SELECT */', INDIGO_SELECT if indigo else SELVAGE_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='marrakesh', weather='dust'))
            assert info['revision'] == report['after']
            poses = {k: report['poses'][k] for k in required}
            result = page.evaluate(capture, dict(world='marrakesh', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['ledger'] = result['features']
            assert len(rows) == len(required)*6
            for row in rows:
                for tag in required[row['name']]:
                    if row[tag] < 4 or (counts[tag] and row['groups'][tag] != counts[tag]):
                        label = f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']}"
                        report['issues'].append(f"{label} cannot distinguish {tag}")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, selvage=False, indigo=False):
    filename = 'indigo.json' if indigo else 'selvage.json' if selvage else 'dyer.json'
    compare_equipment(before_url, after_url, output, world='marrakesh',
                      title='Dyer’s Cut', weather='dust',
                      cameras=SELVAGE_CAMERAS if selvage or indigo else CAMERAS,
                      pulse_surfaces=MASONRY if selvage else (),
                      geometry=GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      edges={'back': -.5}, validate=validate, filename=filename,
                      method='Follow three water marks to three jars hidden behind a screen. '
                             'Read two blue returns and one missing drop on the lens and the meters.')
    if selvage or indigo:
        check_ledger(after_url, output / filename, indigo=indigo)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--indigo', action='store_true', help='compare the existing terrace, seals and knotted cloth')
    mode.add_argument('--selvage', action='store_true', help='compare the solid terrace and the woven heron')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, selvage=args.selvage, indigo=args.indigo)
