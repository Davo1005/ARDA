"""Follow the last tram from the cab board past the interlock to the machine siding."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:{...t.crewView(k,s),lowPanel:true},rear:{x:-8.25,y:0,z:-4.83,yaw:Math.PI/2,lowPanel:true},
    lock:{...t.machineLog(k,s),lowPanel:true},east:{x:8.24,y:0,z:4.6,yaw:-Math.PI/2,lowPanel:true},
    scanner:t.coverView(k,s),tape:{x:-5.8,y:0,z:-2.5,yaw:1.39},
    signal:{x:1.3,y:0,z:-13.75,yaw:-.17,detailHeight:2.85},
    clock:{x:-2.1,y:0,z:-14.32,yaw:.065,detailHeight:3.1},
    van:st[0],approach:st[1],arm:st[2],return:t.returnCrossing(k,s),
    north:{x:0,y:0,z:14.32,yaw:Math.PI+.093,detailHeight:3.1},yard:t.districtView(k)};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-5','frontline-folio']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['rails','lock','tape','lens','arm','rim','badge'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','frontline-screen-5','frontline-folio'].includes(m.id))return m;
      const names={semLock:'lock',semTape:'tape',semArm:'arm',semClock:'rim',
                   semRails:m.id==='frontline-salvage'?'rails':'badge'};
      if(m.id==='frontline-screen-5')names.flGlow='lens';
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);
"""


def validate(mode, row, issues):
    name = row['name']
    required = {
        'crew': ['rails'], 'rear': ['rails'], 'van': ['rails'],
        'lock': ['lock'], 'east': ['lock'], 'arm': ['lock'],
        'scanner': ['lens'], 'tape': ['tape'],
        'signal': ['arm', 'rim'], 'clock': ['arm', 'rim', 'badge'],
        'north': ['arm', 'rim', 'badge']
    }
    for tag in required.get(name, []):
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


PLATES = [dict(x=x, z=0, w=.149, d=3, h=1.85) for x in (-7.0745, 7.0745)]
POST = dict(x=.557, z=-6.55, w=.2, d=.28, h=1.85)
FITTINGS = [*PLATES, POST]
# Turnback extended the east reader on both ends. Keep the earlier footprint
# for replaying the original Lockplate and Bellcrank comparisons.
TURNBACK_FITTINGS = [PLATES[0], dict(x=7.075, z=0, w=.15, d=3.1, h=1.85), POST]
LOCK_CAMERAS = CAMERAS + """
  poses.lever={x:-10.47,z:0,yaw:Math.PI/2,lowPanel:true};
  poses.reader={x:10.47,z:0,yaw:-Math.PI/2,lowPanel:true};
  poses.west={x:-8.74,z:-3.58,yaw:Math.atan2(1.665,3.58)};
  poses.eastTurn={x:8.74,z:3.58,yaw:Math.atan2(-1.665,-3.58)};
  poses.fuse={x:-1.53,z:-9.25,yaw:Math.atan2(2.087,2.7),lowPanel:true};
"""
BELLCRANK = dict(x=-7.29, z=-3.75, w=.52, d=.2, h=1.85)
BELL_CAMERAS = LOCK_CAMERAS + """
  poses.crank={x:-7.96,z:-1.67,yaw:Math.atan2(.67,-2.08),lowPanel:true};
  poses.jumper={x:-8.11,z:-6.17,yaw:Math.atan2(.82,2.42),lowPanel:true};
  poses.siding={x:-9.58,z:-2.62,yaw:Math.atan2(2.29,-1.13),lowPanel:true};
  poses.southRun={x:-7,z:-9,yaw:Math.atan2(-.29,5.25)};
"""
LOCK_GEOMETRY = GEOMETRY + """
  for(let i=8;i<s.frontline.cover.length;i++){
    const id='frontline-screen-'+(i-2),m=s.meshes.find(m=>m.id===id);
    const pose=s.instances.find(i=>i.mesh===id),box=s.frontline.cover[i];
    const turned=box.w<box.d;
    const size=turned?[box.d,box.h,box.w]:[box.w,box.h,box.d];
    if(!pose || pose.rotationY!==(turned?Math.PI/2:0) ||
       pose.position.some((v,i)=>v!==[box.x,0,box.z][i]) ||
       pose.scale.some((v,i)=>v!==size[i]))
      throw Error('Signal transform disagrees with cover');
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    if(bounds.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
      throw Error('Unexpected casing bounds');
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

# Isolate the new markings. Colours on the distant signal and the old
# tram switch must never count as a visible rail, lever or reader.
LOCK_SELECT = """
      const labels={
        'frontline-screen-6':{semRails:'maskrail',yardLead:'maskcable',yardSensor:'masklever'},
        'frontline-screen-7':{flGlow:'maskeye',yardSensor:'maskcross'},
        'frontline-screen-8':{semRails:'maskband',yardSensor:'maskcap'}
      }[m.id];
      if(!labels)return m;
      const faces=m.faces.map(f=>labels[f.material]?{...f,material:labels[f.material]}:f);
"""


BELL_SELECT = """
      if(m.id!=='frontline-screen-9')return m;
      const labels={yardSensor:'maskred',flGlow:'maskblue',yardLead:'maskcopper',semRails:'maskgold'};
      const faces=m.faces.map(f=>labels[f.material]?{...f,material:labels[f.material]}:f);
"""


def check_fittings(url, path, *, bellcrank=False, turnback=False):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', BELL_CAMERAS if bellcrank else LOCK_CAMERAS).replace('/* GEOMETRY */', LOCK_GEOMETRY)
    tags = "const tags=['rail','cable','lever','eye','cross','band','cap'];"
    capture = CAPTURE.replace('/* TAGS */', tags)
    capture = capture.replace('/* SELECT */', LOCK_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='depot', weather='ash'))
            expected = TURNBACK_FITTINGS if turnback else FITTINGS
            assert info['revision'] == report['after'] and info['cover'][8:11] == expected
            report['checkedFittings'] = expected
            poses = {k: report['poses'][k] for k in ('lever', 'reader', 'west', 'eastTurn', 'fuse')}
            result = page.evaluate(capture, dict(world='depot', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            rows = report['renders'][mode]['fittings'] = result['features']
            assert len(rows) == 30
            for row in rows:
                required = {'lever': ('rail', 'cable', 'lever'), 'reader': ('eye', 'cross'),
                            'west': ('rail', 'lever'), 'eastTurn': ('eye', 'cross'),
                            'fuse': ('band', 'cap')}[row['name']]
                for tag in required:
                    if row[tag] < 4:
                        report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
            if bellcrank:
                assert info['cover'][11:] == [BELLCRANK]
                tags = "const tags=['red','blue','copper','gold'];"
                identify = CAPTURE.replace('/* TAGS */', tags).replace('/* SELECT */', BELL_SELECT)
                names = {'crank': ('red', 'copper', 'gold'), 'jumper': ('red', 'blue', 'copper', 'gold'),
                         'siding': ('gold',)}
                result = page.evaluate(identify, dict(world='depot', poses={k: report['poses'][k] for k in names},
                                                        canvas=mode=='Canvas', updated=True))
                rows = report['renders'][mode]['bellcrank'] = result['features']
                assert len(rows) == 18
                for row in rows:
                    for tag in names[row['name']]:
                        if row[tag] < 4:
                            report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
            page.close()
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])
    print('Hand switch, machine reader and fuse post passed at both zooms and all three tiers.')


def check(before_url, after_url, output, *, lockplate=False, retained=False, bellcrank=False, turnback=False):
    if turnback:
        retained = bellcrank = True
    lockplate = lockplate or retained or bellcrank
    filename = 'bellcrank.json' if bellcrank else 'lockplate.json' if lockplate else 'switchyard.json'
    added = () if retained else [BELLCRANK] if bellcrank else FITTINGS if lockplate else ()
    # The two interlocking panels share the north seam. Use the free south
    # edge. From the oblique scanner view, project the far corner through
    # the near face, so the actor stands beyond it, partly in view.
    compare_equipment(before_url, after_url, output, world='depot', title='Switchyard', weather='ash',
                      cameras=BELL_CAMERAS if bellcrank else LOCK_CAMERAS if lockplate else CAMERAS,
                      geometry=LOCK_GEOMETRY if lockplate else GEOMETRY,
                      added_cover=added, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'rear'), ('lock', 'east'), (), (), (), (), (), ('scanner', 'tape')],
                      # Bellcrank occupies the old synthetic crew edge stance. Keep
                      # the sight ray and stand 52 cm farther west in both builds.
                      edge_clearances={'crew': 1.11} if bellcrank else None,
                      edges={'scanner': -1.09, 'tape': -.5, 'lock': -.5},
                      validate=validate, filename=filename,
                      method='Inspect the paired gold rails and lock from both sides. Check the ramp tape '
                             'opposite the live scanner. Read both sides of the clock under the crane.')
    if lockplate:
        check_fittings(after_url, output / filename, bellcrank=bellcrank, turnback=turnback)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--retained-turnback', action='store_true', help='Both builds include the extended east reader')
    mode.add_argument('--retained-bellcrank', action='store_true', help='Both builds include the crank and jumper')
    mode.add_argument('--bellcrank', action='store_true')
    mode.add_argument('--lockplate', action='store_true')
    mode.add_argument('--retained', action='store_true', help='Both builds already have the three fittings')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, lockplate=args.lockplate, retained=args.retained or args.retained_bellcrank,
          bellcrank=args.bellcrank or args.retained_bellcrank, turnback=args.retained_turnback)
