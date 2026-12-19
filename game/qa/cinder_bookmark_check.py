"""Follow the hidden broadcast schedule past the binders and the machine index."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    stamp:t.crewView(k,s),back:{x:-11.739,y:0,z:-11.44,yaw:Math.PI,lowPanel:true},
    index:{...t.machineLog(k,s),lowPanel:true},west:{x:9.07,y:0,z:8,yaw:Math.PI/2,lowPanel:true},
    case:t.coverView(k,s),shelf:{x:4,y:0,z:-26.4,yaw:0},
    window:{x:-1.3,y:0,z:-17,yaw:.43,lowPanel:true},
    mast:{x:-9.1,y:0,z:-34,yaw:.134,detailHeight:5.14},
    relay:{...st[0],lowPanel:true},approach:st[1],radio:st[2],return:t.returnCrossing(k,s),
    court:{x:-6,y:0,z:-25.2,yaw:0},hall:t.districtView(k)};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-folio']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['ribbon','spines','scanned','gap','window','braces','aerial'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-folio'].includes(m.id))return m;
      const names={bmRibbon:m.id==='frontline-salvage'?'ribbon':'window',bmCloth:'spines',
                   bmLive:'scanned',bmRepair:'braces',bmSplice:'aerial'};
      if(m.id==='frontline-foundry')names.bmGap='gap';
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);
"""


def validate(mode, row, issues):
    name = row['name']
    required = {
        'stamp': ['ribbon'] if row['zoom'] == 1 else [], 'back': ['ribbon'], 'radio': ['ribbon'],
        'index': ['scanned', 'gap'], 'west': ['scanned', 'gap'], 'relay': ['scanned', 'gap'],
        'case': ['spines'], 'shelf': ['spines'], 'window': ['window', 'braces'],
        'mast': ['aerial']
    }
    for tag in required.get(name, []):
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if tag in ('spines', 'scanned') and row['groups'][tag] != 4:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the four {tag}")


BOOKS = dict(x=4, z=-19, w=3.8, d=.75, h=1.85)
INDEX = dict(x=6.9, z=-20.9, w=1.15, d=.72, h=1.85)
WIDE_BOOKS = dict(BOOKS, z=-19.0725, d=.895)
WIDE_INDEX = dict(INDEX, z=-20.982, d=.884)
ERRATA_CAMERAS = CAMERAS + """
  poses.moth={x:6.9,z:-24.1,yaw:0,lowPanel:true};
  poses.reader={x:6.9,z:-17.7,yaw:Math.PI,lowPanel:true};
  poses.fold={x:6.9,z:-23.3,yaw:0};
  poses.aperture={x:6.9,z:-18.54,yaw:Math.PI};
  poses.cord={x:4,z:-23.4,yaw:0,lowPanel:true};
  poses.box={x:4,z:-14.55,yaw:Math.PI,lowPanel:true};
  poses.mitre={x:9.71,z:-23.56,yaw:Math.atan2(-2.81,2.66),lowPanel:true};
  poses.corner={x:9.91,z:-18.43,yaw:Math.atan2(-3.01,-2.47),lowPanel:true};
"""
ERRATA_GEOMETRY = GEOMETRY.replace("'frontline-screen-1','frontline-folio'",
                                   "'frontline-screen-1','frontline-screen-2','frontline-folio'") + """
  for(const i of [1,2]){
    const id='frontline-screen-'+i,pose=s.instances.find(a=>a.mesh===id),b=s.frontline.cover[i+2];
    if(!pose || pose.rotationY!==0 || pose.position.some((v,j)=>v!==[b.x,0,b.z][j]) ||
       pose.scale.some((v,j)=>v!==[b.w,b.h,b.d][j]) ||
       shapes[id].bounds.some(([lo,hi],j)=>Math.abs(lo-(j===1?0:-.5))>1e-6 ||
                                             Math.abs(hi-(j===1?1:.5))>1e-6))
      throw Error("Shelf outside cover "+id);
  }
"""
ERRATA_SELECT = """
      if(!['frontline-screen-1','frontline-screen-2'].includes(m.id))return m;
      const names={erEyes:'eyes',erLens:'lens',erBar:'bars',erFault:'rejected',erTie:'ties'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);
"""


def check_errata(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', ERRATA_CAMERAS).replace('/* GEOMETRY */', ERRATA_GEOMETRY)
    # Each of the two wax seals divides the linen into left and right groups.
    counts = dict(eyes=2, lens=1, bars=4, rejected=1, ties=4)
    machine = ('lens', 'bars', 'rejected')
    required = dict(moth=('eyes',), reader=machine, mitre=('eyes',), corner=machine,
                    cord=('ties',), shelf=('ties',))
    capture = CAPTURE.replace('/* TAGS */', 'const tags='+json.dumps(list(counts))+';')
    capture = capture.replace('/* SELECT */', ERRATA_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='cinder-library', weather='ash'))
            assert info['revision'] == report['after'] and info['cover'][3] == WIDE_BOOKS and info['cover'][4] == WIDE_INDEX
            poses = {k: report['poses'][k] for k in required}
            result = page.evaluate(capture, dict(world='cinder-library', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['errata'] = result['features']
            assert len(rows) == len(required)*6
            for row in rows:
                for tag in required[row['name']]:
                    if row[tag] < 4 or row['groups'][tag] != counts[tag]:
                        label = f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']}"
                        report['issues'].append(f"{label} cannot distinguish {counts[tag]} {tag} groups")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, errata=False):
    filename = 'errata.json' if errata else 'cinder.json'
    pairs = [('stamp', 'back'), ('index', 'west'), (), ('case', 'shelf')]
    # The east-edge projection from the hall would stand inside the
    # smaller index cabinet. The south approach still tests that edge.
    edges = {'case': -.5} if errata else {}
    if errata:
        pairs.append(('moth', 'reader'))
    compare_equipment(before_url, after_url, output, world='cinder-library', title='Cinder Library', weather='ash',
                      cameras=ERRATA_CAMERAS if errata else CAMERAS,
                      geometry=ERRATA_GEOMETRY if errata else GEOMETRY, tags=TAGS, select=SELECT,
                      south_extensions=[(BOOKS, WIDE_BOOKS), (INDEX, WIDE_INDEX)] if errata else (),
                      pairs=pairs, edges=edges, validate=validate, filename=filename,
                      method='Follow the ribbon from the radio to the sill. Resolve the four spines and '
                             'four electronic entries with the fifth slot vacant. Inspect the mast repairs.')
    if errata:
        check_errata(after_url, output / filename)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--errata', action='store_true', help='check the two new shelf fronts')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, errata=args.errata)
