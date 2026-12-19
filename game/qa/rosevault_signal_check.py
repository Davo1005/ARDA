"""Compare the porters’ rewired receiver, stalled sorting arm and platform relay."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-1.9,z:-14.6,yaw:-1.473},
    machine:t.machineLog(k,s),opposite:{x:-13.65,z:11,yaw:-1.17},
    cover:{x:1.05,z:2.6,yaw:-Math.PI/2},rear:{x:-7.25,z:2.6,yaw:Math.PI/2},
    radio:{x:.86,z:-15,yaw:-Math.PI/2,lowPanel:true},
    sorter:{x:-25.45,z:13,yaw:Math.PI/2,lowPanel:true},
    outpost:st[0],approach:st[1],signal:st[2],return:t.returnCrossing(k,s),
    station:t.districtView(k),relay:t.coverView(k,s)};"""

GEOMETRY = """const shapes={};
  const bounds=m=>[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  const triangles=m=>m.faces.reduce((n,f)=>n+f.indices.length-2,0);
  for(const [id,key] of [['frontline-salvage','radio'],['frontline-foundry','sorter'],['frontline-screen-4','relay']]){
    const m=s.meshes.find(m=>m.id===id);
    const data=shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    if(key==='relay')continue;
    const overlay=s.meshes.find(m=>m.id==='rosevault-'+key);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id),parent=s.instances.find(i=>i.mesh===m.id);
    if(['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Displaced mount '+key);
    data.fixtureTriangles=triangles(overlay);
    data.fixtureBounds=bounds(overlay);
    for(const pt of overlay.vertices)for(const [j,v] of pt.entries()){
      if(v<data.bounds[j][0]-.00001 || v>data.bounds[j][1]+.00001)
        throw Error('Outside mount '+key+' '+pt);
    }
    const hands=overlay.faces.filter(f=>f.material==='flLamp' && f.indices.every(i=>Math.abs(overlay.vertices[i][2])>.44));
    if(hands.length!==2)throw Error('Missing four o’clock hand on '+key);
    for(const f of hands){
      const [a,b,c,d]=f.indices.map(i=>overlay.vertices[i]);
      const dx=(a[0]+d[0]-b[0]-c[0])*pose.scale[0];
      const dy=(a[1]+d[1]-b[1]-c[1])*pose.scale[1];
      if(Math.abs(Math.sign(a[2])*dy/dx-.266/.46)>.0001)throw Error('Reversed clock '+key);
    }
  }
"""

TAGS = """const tags=['lead','sender','token','gap','bands','trace','splice'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='rosevault-radio'){
          if(f.material==='flCopper' && f.indices.length===4 && Math.abs(m.vertices[f.indices[0]][2])===.455)tag='lead';
          if(f.material==='flChalk' && f.indices.length===12)tag='sender';
        }
        if(m.id==='rosevault-sorter'){
          if(f.material==='flChalk' && f.indices.length===12)tag='token';
          if(f.material==='flGlow' && Math.abs(m.vertices[f.indices[0]][2])===.415)tag='gap';
        }
        if(m.id==='frontline-salvage' && ['flSignal','flLamp'].includes(f.material) &&
           f.indices.every(i=>m.vertices[i][1]>.69))tag='bands';
        if(m.id==='frontline-foundry' && f.material==='flLamp' &&
           f.indices.every(i=>m.vertices[i][1]<.35))tag='trace';
        if(m.id==='frontline-screen-4' && f.material==='flCopper' &&
           f.indices.every(i=>Math.abs(m.vertices[i][2])===.432))tag='splice';
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name == 'crew' and row['zoom'] == 2:
        # Station clock frames the terminals at 2×. The wider Radio link stop
        # keeps the token and the repair together at both magnifications.
        expected = {'lead': 2, 'bands': 1}
    elif name in ('crew', 'back', 'radio', 'signal'):
        expected = {'lead': 1, 'sender': 1, 'bands': 1}
    elif name in ('machine', 'opposite', 'sorter', 'outpost'):
        expected = {'token': 1, 'gap': 2, 'trace': 1}
    elif name in ('cover', 'rear'):
        expected = {'splice': 1}
    else:
        return
    for tag, count in expected.items():
        if row[tag] < 4 or row['groups'][tag] < count:
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} lost {tag}")


CABINET = dict(x=-2.89, z=-.88, w=.86, d=.55, h=1.85)
CABINET_CAMERAS = CAMERAS + """
  poses.punch={x:-2.89,z:-3.98,yaw:0,lowPanel:true};
  poses.gate={x:-1.53,z:1.57,yaw:Math.atan2(-1.36,-2.45),lowPanel:true};
  poses.ramp={x:-3.8,z:-6.68,yaw:Math.atan2(.91,5.8),lowPanel:true};
  poses.corner={x:.23,z:.12,yaw:Math.atan2(-3.12,-1),lowPanel:true};
"""
CABINET_GEOMETRY = GEOMETRY + """
  if(s.frontline.cover.length===10){
    const id='frontline-screen-7',m=s.meshes.find(m=>m.id===id);
    const pose=s.instances.find(i=>i.mesh===id),box=s.frontline.cover[9];
    if(!pose || pose.rotationY!==0 ||
       pose.position.some((v,i)=>v!==[box.x,0,box.z][i]) ||
       pose.scale.some((v,i)=>v!==[box.w,box.h,box.d][i]))
      throw Error('Ticket cabinet disagrees with cover');
    const extent=bounds(m);
    if(extent.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
      throw Error('Ticket cabinet outside its mount');
    shapes[id]={bounds:extent,triangles:triangles(m)};
  }
"""

# Identify each face independently. A distant signal must never contribute
# to the number of visible pixels in the punch or ticket scanner.
CABINET_SELECT = """
      if(m.id!=='frontline-screen-7')return m;
      const faces=m.faces.map(f=>{
        const labels=m.vertices[f.indices[0]][2]<0
          ? {flChalk:'paper',flLamp:'hand',flCopper:'slot'}
          : {flGlow:'eye',flLamp:'cross',districtBrass:'jaw'};
        const tag=labels[f.material];
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def check_cabinet(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', CABINET_CAMERAS).replace('/* GEOMETRY */', CABINET_GEOMETRY)
    capture = CAPTURE.replace('/* TAGS */', "const tags=['paper','hand','slot','eye','cross','jaw'];")
    capture = capture.replace('/* SELECT */', CABINET_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='yerevan', weather='dust'))
            assert info['revision'] == report['after'] and info['cover'][9:] == [CABINET]
            poses = {k: report['poses'][k] for k in ('punch', 'gate', 'ramp', 'corner')}
            result = page.evaluate(capture, dict(world='yerevan', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['cabinet'] = result['features']
            assert len(rows) == 24
            for row in rows:
                required = ('paper', 'hand', 'slot') if row['name'] in ('punch', 'ramp') else ('eye', 'cross', 'jaw')
                for tag in required:
                    if row[tag] < 4:
                        report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])
    print('Ticket punch and scanner passed at both zooms and all three tiers.')



BOARD = dict(x=.6125, z=10.2, w=4.275, d=.65, h=1.85)
BOUND = dict(BOARD, x=.601, w=4.298)
GATE = dict(x=2.2, z=-11.5, w=1.3, d=.65, h=1.85)
GUARDED = dict(GATE, x=2.1825, w=1.335)
WAYBILL_CAMERAS = CABINET_CAMERAS + """
  poses.porter={x:-4.5,z:6.6,yaw:0,lowPanel:true};
  poses.reader={x:-4.5,z:12.4,yaw:Math.PI,lowPanel:true};
  poses.board={x:.601,z:6.4,yaw:0,lowPanel:true};
  poses.clock={x:.601,z:13.15,yaw:Math.PI,lowPanel:true};
  poses.optical={x:2.1825,z:-14.3,yaw:0,lowPanel:true};
  poses.exit={x:2.1825,z:-8.7,yaw:Math.PI,lowPanel:true};
  poses.stripes={x:-.64,z:-12.75,yaw:Math.atan2(2.155,1.25),lowPanel:true};
  poses.binding={x:-3.1,z:8.15,yaw:Math.atan2(1.56,2.05),lowPanel:true};
"""
WAYBILL_GEOMETRY = CABINET_GEOMETRY + """
  for(const index of [0,1,2,3,5,6]){
    const id='frontline-screen-'+index,m=s.meshes.find(m=>m.id===id);
    const pose=s.instances.find(i=>i.mesh===id),b=s.frontline.cover[index+2];
    const extent=bounds(m);
    if(!pose || pose.rotationY!==0 || pose.position.some((v,i)=>v!==[b.x,0,b.z][i]) ||
       pose.scale.some((v,i)=>v!==[b.w,b.h,b.d][i]) ||
       extent.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
      throw Error('Platform model disagrees with box '+id);
    shapes[id]={bounds:extent,triangles:triangles(m)};
  }
"""
WAYBILL_SELECT = """
      const faces=m.faces.map(f=>{
        const points=f.indices.map(i=>m.vertices[i]);
        const z=points[0][2];
        let tag;
        if(m.id==='frontline-screen-2'){
          if(z===-.436 && f.material==='clock-lacquer')tag='sun';
          if(z===-.438 && f.material==='clock-deepgreen')tag='ridge';
          if(z===-.43 && f.indices.length===6)tag='punches';
          if(z===.433 && f.material==='flGlow')tag='lens';
          if(z===.429 && f.material==='flRubber')tag='bars';
          if(z===.432 && f.material==='flGlow')tag='beam';
        }
        if(['frontline-screen-1','frontline-screen-5'].includes(m.id) && f.material==='flLamp' &&
            points.every(v=>v[0]===-.5))tag='inlay';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


# Offset the close photographs along the platform to keep both the small
# clock and the end of the five-bar trace inside the 2× frame.
BOBBIN_CAMERAS = WAYBILL_CAMERAS + """
  poses.winding={x:1.08,z:5.8,yaw:0,lowPanel:true};
  poses.erasure={x:1.3,z:14.47,yaw:Math.PI+.295,lowPanel:true};
"""
BOBBIN_SELECT = """
      const faces=m.faces.map(f=>{
        if(m.id!=='frontline-screen-1')return f;
        const [x,y,z]=m.vertices[f.indices[0]];
        const u=50-100*x*Math.sign(z);
        let tag;
        if(z===-.423 && f.material==='clock-lacquer')tag='hand';
        if(z===-.42 && f.material==='districtBrass' && f.indices.length===16)tag='reels';
        if(z===-.42 && f.material==='flLamp' && u>75)tag='short';
        if(z===.424 && f.material==='flLamp' && u<44)tag='iris';
        if(z===.426 && f.material==='flLamp' && u>59)tag='scan';
        if(z===.42 && f.material==='flLamp' && u>75)tag='cross';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def check_waybill(url, path, bobbin=False):
    report = json.loads(path.read_bytes())
    cameras = BOBBIN_CAMERAS if bobbin else WAYBILL_CAMERAS
    load = LOAD.replace('/* CAMERAS */', cameras).replace('/* GEOMETRY */', WAYBILL_GEOMETRY)
    tags = "const tags=['sun','ridge','punches','lens','bars','beam','inlay'];"
    needed = {'porter': ('sun', 'ridge', 'punches'), 'reader': ('lens', 'bars', 'beam'),
              'binding': ('inlay',), 'stripes': ('inlay',)}
    passes = [('waybill', tags, WAYBILL_SELECT, needed)]
    if bobbin:
        passes.append(('bobbin', "const tags=['hand','reels','short','iris','scan','cross'];",
                       BOBBIN_SELECT, {'winding': ('hand', 'reels', 'short'),
                                       'erasure': ('iris', 'scan', 'cross')}))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='yerevan', weather='dust'))
            assert info['revision'] == report['after'] and info['cover'][3] == BOUND
            assert info['cover'][7] == GUARDED
            for label, tags, selector, required in passes:
                capture = CAPTURE.replace('/* TAGS */', tags).replace('/* SELECT */', selector)
                poses = {k: report['poses'][k] for k in required}
                result = page.evaluate(capture, dict(world='yerevan', poses=poses,
                                                     canvas=mode=='Canvas', updated=True))
                rows = report['renders'][mode][label] = result['features']
                assert len(rows) == len(required) * 6
                for row in rows:
                    for tag in required[row['name']]:
                        if row[tag] < 4:
                            report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
            page.close()
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, conductor=False, retained=False, waybill=False, bobbin=False):
    waybill = waybill or bobbin
    retained = retained or waybill
    conductor = conductor or retained
    filename = 'conductor.json' if conductor else 'rosevault.json'
    if waybill:
        filename = 'bobbin.json' if bobbin else 'waybill.json'
    walls = {(-2.8, 2.6): ('cover', 'rear')}
    if waybill:
        walls.update({(-4.5, 9.5): ('porter', 'reader'), (.601, 10.2): ('board', 'clock'),
                      (2.1825, -11.5): ('optical', 'exit')})
    cameras = CABINET_CAMERAS if conductor else CAMERAS
    if waybill:
        cameras = BOBBIN_CAMERAS if bobbin else WAYBILL_CAMERAS
    compare_equipment(before_url, after_url, output, world='yerevan',
                      title='Rosevault', weather='dust',
                      cameras=cameras,
                      geometry=WAYBILL_GEOMETRY if waybill else CABINET_GEOMETRY if conductor else GEOMETRY,
                      added_cover=[CABINET] if conductor and not retained else (), tags=TAGS, select=SELECT,
                      pairs=[('crew', 'back'), ('machine', 'opposite')],
                      west_extensions=[(BOARD, BOUND), (GATE, GUARDED)] if waybill and not bobbin else (),
                      walls=walls, edges={'cover': -.5, 'rear': -.5},
                      validate=validate, filename=filename,
                      method='Check the radio lead, both clock tokens, the dropped pulse, original radio bands, '
                             'sorter trace and copper splice on the relay. Check hand direction on both faces.')
    if conductor:
        check_cabinet(after_url, output / filename)
    if waybill:
        check_waybill(after_url, output / filename, bobbin)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--conductor', action='store_true')
    mode.add_argument('--bobbin', action='store_true', help='check the clock and reel faces on two bound boards')
    mode.add_argument('--waybill', action='store_true', help='check the west binding and both luggage labels')
    mode.add_argument('--retained', action='store_true', help='compare two releases that include the cabinet')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, conductor=args.conductor, retained=args.retained,
          waybill=args.waybill, bobbin=args.bobbin)
