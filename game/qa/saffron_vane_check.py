"""Check the two-bar scoop, open case latch, hand winch and the empty wheel mount."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:0,z:-12,yaw:Math.PI},
    machine:t.machineLog(k,s),opposite:{x:18,z:16.25,yaw:Math.PI},
    cover:t.coverView(k,s),rear:{x:12.875,z:-19.9,yaw:0},
    latch:{x:0,z:-10.15,yaw:Math.PI,lowPanel:true},
    vane:{x:15,z:-2,yaw:0,detailHeight:8.58},
    outpost:st[0],approach:st[1],signal:st[2],return:t.returnCrossing(k,s),
    clinic:t.districtView(k),scoops:{x:15,z:-7.5,yaw:0,detailHeight:8.58}};"""

GEOMETRY = """const shapes={};
  const bounds=m=>[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  const triangles=m=>m.faces.reduce((n,f)=>n+f.indices.length-2,0);
  for(const [id,key] of [['frontline-salvage','case'],['frontline-foundry','hoist'],
                          ['outer-works-N','scoops'],['frontline-screen-2','winch']]){
    const m=s.meshes.find(m=>m.id===id);
    const data=shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    const overlay=s.meshes.find(m=>m.id==='saffron-'+key);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id),parent=s.instances.find(i=>i.mesh===m.id);
    if(['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Displaced mount '+key);
    data.fixtureTriangles=triangles(overlay);
    data.fixtureBounds=bounds(overlay);
    const stripes=overlay.faces.filter(f=>f.material==='sfStripe');
    data.twoBarMarks=stripes.length/2;
    if(key==='scoops'){
      const lips=overlay.faces.filter(f=>f.material==='sfRim');
      const slots=lips.map(f=>{
        const [x,y]=[0,1].map(j=>f.indices.reduce((sum,i)=>sum+overlay.vertices[i][j],0)/4);
        if(Math.abs(Math.hypot(x,y-6.55)-9.262)>.001)throw Error('Bent scoop');
        const slot=(Math.atan2(-x,y-6.55)*10/Math.PI+20)%20;
        if(Math.abs(slot-Math.round(slot))>.001)throw Error('Misaligned scoop');
        return Math.round(slot);
      });
      data.fitted=slots.sort((a,b)=>a-b);
      if(slots.length!==19||slots.some((s,j)=>s!==j+1)||data.twoBarMarks!==1)
        throw Error('Expected only the top saddle to be empty');
      if(overlay.vertices.some(([x,y,z])=>pose.position[2]-z*pose.scale[2]<=a.halfSize))
        throw Error('Scoop inside the yard');
    }else{
      if(data.twoBarMarks!==2)throw Error('Both faces need the same double bar '+key);
      for(const pt of overlay.vertices)for(const [j,v] of pt.entries()){
        if(v<data.bounds[j][0]-.00001 || v>data.bounds[j][1]+.00001)
          throw Error('Outside mount '+key+' '+pt+' '+JSON.stringify(data.bounds));
      }
    }
  }
  const brine=s.meshes.find(m=>m.id==='saffron-brine');
  if(brine && brine.vertices.some(([x,y,z])=>z<=a.halfSize || y>.025 || y<0))
    throw Error('Water inside the quay');
"""

TAGS = """const tags=['latch','cradle','tackle','winch','lips','saddle','pins'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='saffron-case'){
          if(f.material==='sfLatch')tag='latch';
          if(f.material==='sfStripe')tag='cradle';
        }
        if(m.id==='saffron-hoist' && f.material==='sfStripe')tag='tackle';
        if(m.id==='saffron-winch' && f.material==='sfStripe')tag='winch';
        if(m.id==='saffron-scoops'){
          if(f.material==='sfStripe')tag='saddle';
          if(f.material==='sfRim')tag='lips';
          if(f.material==='sfLatch')tag='pins';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'latch', 'outpost'):
        expected = {'latch': 1, 'cradle': 2}
    elif name in ('machine', 'opposite', 'signal'):
        expected = {'tackle': 2}
    elif name in ('cover', 'rear'):
        expected = {'winch': 2}
    elif name in ('vane', 'scoops'):
        expected = {'pins': 2, 'saddle': 1, 'lips': 2}
    else:
        return
    for tag, count in expected.items():
        if row[tag] < 4 or row['groups'][tag] < count:
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} lost {tag}")


GAUGE = dict(x=18.39, z=-16.84, w=.53, d=.8, h=1.85)
GAUGE_CAMERAS = CAMERAS + """
  poses.dial={x:21.9,z:-16.84,yaw:-Math.PI/2,lowPanel:true};
  poses.float={x:19.42,z:-20.4,yaw:Math.atan2(-1.03,3.56),lowPanel:true};
  poses.level={x:19.42,z:-13.28,yaw:Math.atan2(-1.03,-3.56),lowPanel:true};
  poses.reader={x:14,z:-19.65,yaw:Math.atan2(4.39,2.81)};
"""
GAUGE_GEOMETRY = GEOMETRY + """
  if(s.frontline.cover.length===6){
    const id='frontline-screen-3',gauge=s.meshes.find(m=>m.id===id);
    const pose=s.instances.find(i=>i.mesh===id),box=s.frontline.cover[5];
    if(!pose || pose.rotationY!==Math.PI/2 ||
       pose.position.some((v,i)=>v!==[box.x,0,box.z][i]) ||
       pose.scale.some((v,i)=>v!==[box.d,box.h,box.w][i]))
      throw Error('Gauge transform disagrees with cover');
    const extents=bounds(gauge);
    if(extents.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
      throw Error('Gauge extends outside the casing');
    shapes.gauge={bounds:extents,triangles:triangles(gauge)};
  }
"""

# The seven IDs of the original pass are all in use. Give the gauge its own
# pass so a white stripe on a distant hoist cannot count as a gauge mark.
GAUGE_SELECT = """
      if(m.id!=='frontline-screen-3')return m;
      const labels={sfRim:'maskwater',sfBrass:'maskbrass',sfLatch:'maskstop',sfStripe:'maskscale'};
      const faces=m.faces.map(f=>labels[f.material]?{...f,material:labels[f.material]}:f);
"""


def check_gauge(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', GAUGE_CAMERAS).replace('/* GEOMETRY */', GAUGE_GEOMETRY)
    capture = CAPTURE.replace('/* TAGS */', "const tags=['water','brass','stop','scale'];")
    capture = capture.replace('/* SELECT */', GAUGE_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='saffron-tideworks', weather='dust'))
            assert info['revision'] == report['after'] and info['cover'][5:] == [GAUGE]
            poses = {k: report['poses'][k] for k in ('dial', 'reader', 'float', 'level')}
            result = page.evaluate(capture, dict(world='saffron-tideworks', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['gauge'] = result['features']
            assert len(rows) == 24
            for row in rows:
                required = {'reader': ('water',), 'dial': ('brass', 'scale', 'stop')}.get(
                    row['name'], ('water', 'brass', 'scale'))
                for tag in required:
                    if row[tag] < 4:
                        report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])
    print('Both scales, the hand dial and the reader passed at both zooms and all three tiers.')


TRAP = dict(x=7.541, z=-17.0075, w=.2, d=.265, h=1.85)
BRINEFALL_CAMERAS = GAUGE_CAMERAS + """
  poses.sail={x:6,z:-20.46,yaw:0,lowPanel:true};
  poses.sonar={x:6,z:-12.28,yaw:Math.PI,lowPanel:true};
  poses.lantern={x:6,z:-19.26,yaw:0,lowPanel:true};
  poses.sweep={x:6,z:-13.74,yaw:Math.PI,lowPanel:true};
  poses.floatpost={x:8.54,z:-19.68,yaw:Math.atan2(-.955,2.68),lowPanel:true};
  poses.coaming={x:10.41,z:-17.86,yaw:Math.atan2(-2.825,.865),lowPanel:true};
  poses.rudders={x:1.85,z:-20.09,yaw:Math.atan2(4.15,3.59),lowPanel:true};
  poses.wake={x:9.92,z:-13.41,yaw:Math.atan2(-3.92,-3.09),lowPanel:true};
  poses.quay={x:2.17,z:-12.03,yaw:Math.atan2(3.83,-4.47)};
  poses.channel={x:3.5,z:-17.91,yaw:Math.atan2(4.085,.915),lowPanel:true};
"""
BRINEFALL_GEOMETRY = GAUGE_GEOMETRY + """
  for(const id of ['frontline-screen-0','locker-drip-trap']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m && id==='locker-drip-trap')continue;
    const pose=s.instances.find(i=>i.mesh===id),locker=id==='frontline-screen-0';
    const b=locker?s.frontline.cover[2]:a.blocks[a.blocks.length-7];
    const extent=locker?[1,1,1]:[b.w,b.h,b.d];
    shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    if(!pose || pose.rotationY!==0 || pose.position.some((v,j)=>v!==[b.x,0,b.z][j]) ||
       pose.scale.some((v,j)=>v!==(locker?[b.w,b.h,b.d][j]:1)) ||
       shapes[id].bounds.some(([lo,hi],j)=>Math.abs(lo-(j===1?0:-.5)*extent[j])>1e-6 ||
                                             Math.abs(hi-(j===1?1:.5)*extent[j])>1e-6))
      throw Error('Outside server cover '+id);
  }
"""
BRINEFALL_SELECT = """
      if(!['frontline-screen-0','locker-drip-trap'].includes(m.id))return m;
      const labels={bfLights:'lamps',bfFlag:'flag',bfEcho:'echoes',bfAlert:'cross',bfGlass:'glass'};
      const faces=m.faces.map(f=>labels[f.material]?{...f,material:'mask'+labels[f.material]}:f);
"""


def check_brinefall(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', BRINEFALL_CAMERAS).replace('/* GEOMETRY */', BRINEFALL_GEOMETRY)
    counts = dict(lamps=3, flag=1, cross=1, echoes=2, glass=1)
    required = dict(sail=('lamps', 'flag'), rudders=('lamps', 'flag'),
                    sonar=('echoes', 'cross'), wake=('echoes', 'cross'),
                    floatpost=('glass',), coaming=('glass',))
    capture = CAPTURE.replace('/* TAGS */', 'const tags='+json.dumps(list(counts))+';')
    capture = capture.replace('/* SELECT */', BRINEFALL_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='saffron-tideworks', weather='dust'))
            assert info['revision'] == report['after']
            assert info['blocks'][-7] == TRAP and 'locker-drip-trap' in info['shapes']
            poses = {k: report['poses'][k] for k in required}
            result = page.evaluate(capture, dict(world='saffron-tideworks', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['brinefall'] = result['features']
            assert len(rows) == len(required)*6
            for row in rows:
                for tag in required[row['name']]:
                    if row[tag] < 4 or row['groups'][tag] != counts[tag]:
                        label = f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']}"
                        report['issues'].append(f"{label} cannot distinguish {counts[tag]} {tag} groups")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, telltale=False, retained=False, brinefall=False):
    retained = retained or brinefall
    telltale = telltale or retained
    filename = 'telltale.json' if telltale else 'saffron.json'
    cameras = GAUGE_CAMERAS if telltale else CAMERAS
    geometry = GAUGE_GEOMETRY if telltale else GEOMETRY
    pairs = [('crew', 'back'), ('machine', 'opposite')]
    if brinefall:
        filename = 'brinefall.json'
        cameras, geometry = BRINEFALL_CAMERAS, BRINEFALL_GEOMETRY
        pairs.append(('sail', 'sonar'))
    compare_equipment(before_url, after_url, output, world='saffron-tideworks',
                      title='Saffron Tideworks', weather='dust',
                      cameras=cameras, geometry=geometry, tags=TAGS, select=SELECT,
                      added_blocks=[TRAP] if brinefall else (),
                      added_cover=[GAUGE] if telltale and not retained else [],
                      pairs=pairs,
                      walls={(12.875, -15.25): ('cover', 'rear')}, edges={},
                      validate=validate, filename=filename,
                      method='Check all nineteen scoop centres, the empty top saddle, the open latch '
                             'and paired markings on the case, hoist, winch and wheel. Water and '
                             'scoop geometry must stay north of the playable boundary.')
    if telltale:
        check_gauge(after_url, output / filename)
    if brinefall:
        check_brinefall(after_url, output / filename)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--telltale', action='store_true')
    mode.add_argument('--retained', action='store_true', help='Both builds already have the gauge')
    mode.add_argument('--brinefall', action='store_true', help='compare the clinic locker and its drip trap')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, telltale=args.telltale, retained=args.retained,
          brinefall=args.brinefall)
