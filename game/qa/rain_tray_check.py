"""Match eight surveyed beds to the rainwater seal on the covered ninth tray."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-14.82,y:0,z:-5.6,yaw:-2.14,lowPanel:true},
    machine:t.machineLog(k,s),opposite:{x:12,y:0,z:9.05,yaw:-.12},
    cover:{...t.coverView(k,s),lowPanel:true},rear:{x:-1.32,y:0,z:8.86,yaw:-1.17,lowPanel:true},
    gauge:{x:-7.8,y:0,z:-34,yaw:.29,detailHeight:5.85},
    bowl:{x:-3.3,y:0,z:-25,yaw:0,detailHeight:5.85},
    nursery:st[0],approach:st[1],survey:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),stitch:{x:-5.5,y:0,z:15.2,yaw:Math.PI,lowPanel:true}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-0','frontline-canopy']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['upper','middle','canvas','lower','bowl','drop','gap'];"""
SELECT = """const names={rgWater:'drop'};
      if(m.id==='frontline-screen-0')names.rgCloth='canvas';
      if(m.id==='frontline-canopy')names.rgCopper='bowl';
      const faces=m.faces.map(f=>{
        let tag=names[f.material];
        if(m.id==='frontline-foundry'){
          const [x]=m.vertices[f.indices[0]];
          const y=f.indices.reduce((sum,i)=>sum+m.vertices[i][1],0)*1.9/f.indices.length;
          if(f.material==='rgBlank' && x<0)tag='gap';
          if(f.material==='rgScan')tag=y>1.43?'upper':y>1.29?'middle':'lower';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'nursery'):
        tags = ['drop']
    elif name in ('machine', 'opposite', 'survey'):
        tags = ['upper', 'middle', 'lower', 'gap']
    elif name in ('stitch', 'cover', 'rear'):
        tags = ['canvas', 'drop']
    elif name in ('gauge', 'bowl', 'line'):
        tags = ['bowl', 'drop']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        count = {'upper': 3, 'middle': 3, 'lower': 2, 'gap': 1}.get(tag)
        if count and row['groups'][tag] != count:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate {count} marks in {tag}")


TRAY = dict(x=-12, z=11, w=3.8, d=.75, h=1.85)
INTAKE = dict(TRAY, z=10.9775, d=.795)
DRIPLINE_CAMERAS = CAMERAS + """
  poses.wheelNear={x:-12,z:8.87,yaw:0};
  poses.wheel={x:-15.55,z:7.2,yaw:Math.atan2(3.55,3.404)};
  poses.panel={x:-12,z:14.7,yaw:Math.PI,lowPanel:true};
  poses.pipe={x:-15.1,z:9.22,yaw:Math.atan2(3.1,1.36),lowPanel:true};
  poses.contact={x:-10.39,z:13.85,yaw:Math.atan2(-1.61,-2.48),lowPanel:true};
  poses.bypass={x:-9.03,z:8.97,yaw:Math.atan2(-2.97,1.61),lowPanel:true};
  poses.north={x:-14.7,z:16.06,yaw:Math.atan2(2.7,-4.69),lowPanel:true};
"""
DRIPLINE_GEOMETRY = GEOMETRY + """
  const id='frontline-screen-2',m=s.meshes.find(m=>m.id===id);
  const pose=s.instances.find(i=>i.mesh===id),b=s.frontline.cover[4];
  if(!pose || pose.rotationY!==0 || pose.position.some((v,i)=>v!==[b.x,0,b.z][i]) ||
     pose.scale.some((v,i)=>v!==[b.w,b.h,b.d][i]) ||
     m.faces.some(f=>!s.materials[f.material]))
    throw Error('Missing material or misplaced garden intake');
  const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  if(bounds.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
    throw Error('Intake outside its shelter');
  shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
"""

# Only the pump and reader on this specific frame count. The survey array
# across the garden has a second set of eight working contacts.
DRIPLINE_SELECT = """
      if(m.id!=='frontline-screen-2')return m;
      const faces=m.faces.map(f=>{
        const pt=m.vertices[f.indices[0]];
        let tag;
        if(f.material==='drValve' && f.indices.length===3)tag='needle';
        if(f.material==='drValve' && pt[1]<.5)tag='wheel';
        if(f.material==='rgWater' && pt[2]<0 && f.indices.length===8)tag='tap';
        if(f.material==='rgWater' && pt[2]>0)tag='lens';
        if(f.material==='drCell')tag=pt[1]*1.85>1?'top':pt[1]*1.85>.8?'middle':'bottom';
        if(f.material==='drLock' && pt[1]>.3)tag='lock';
        return tags.includes(tag)?{...f,material:'mask'+tag}:f;
      });
"""


def check_meter(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', DRIPLINE_CAMERAS).replace('/* GEOMETRY */', DRIPLINE_GEOMETRY)
    # Groups count consecutive screen columns. Project each contact row to
    # its own colour so vertically aligned lights are measured independently.
    pump = ('needle', 'wheel', 'tap')
    reader = ('lens', 'top', 'middle', 'bottom', 'lock')
    required = {'wheel': pump, 'pipe': pump, 'bypass': pump,
                'panel': reader, 'contact': reader, 'north': reader}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='rain-gardens', weather='rain'))
            assert info['revision'] == report['after'] and info['cover'][4] == INTAKE
            rows = report['renders'][mode]['meter'] = []
            for labels in (pump, reader):
                tags = "const tags=" + json.dumps(labels) + ";"
                capture = CAPTURE.replace('/* TAGS */', tags).replace('/* SELECT */', DRIPLINE_SELECT)
                poses = {k: report['poses'][k] for k, markers in required.items() if markers[0] in labels}
                result = page.evaluate(capture, dict(world='rain-gardens', poses=poses,
                                                     canvas=mode=='Canvas', updated=True))
                rows.extend(result['features'])
            page.close()
            assert len(rows) == len(required) * 6
            for row in rows:
                label = f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']}"
                for tag in required[row['name']]:
                    if row[tag] < 4:
                        report['issues'].append(f"{label} missing {tag}")
                    count = {'top': 3, 'middle': 3, 'bottom': 2}.get(tag)
                    if count and row['groups'][tag] != count:
                        report['issues'].append(f"{label} cannot distinguish {count} cells in {tag}")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, dripline=False):
    filename = 'dripline.json' if dripline else 'rain.json'
    compare_equipment(before_url, after_url, output, world='rain-gardens', title='Rain Gardens', weather='rain',
                      cameras=DRIPLINE_CAMERAS if dripline else CAMERAS,
                      geometry=DRIPLINE_GEOMETRY if dripline else GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')],
                      walls={(-12, 10.9775): ('wheelNear', 'panel')} if dripline else None,
                      south_extensions=[(TRAY, INTAKE)] if dripline else (),
                      edges={'rear': -.5}, validate=validate, filename=filename,
                      method='Compare the seal, blue gauge and tarp on both sides. Resolve three green '
                             'marks in each upper row and two beside the amber gap on the bottom row.')
    if dripline:
        check_meter(after_url, output / filename)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--dripline', action='store_true', help='compare the extended intake with the original planter')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, dripline=args.dripline)
