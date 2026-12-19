"""Inspect the crew hose repair, its matching cell and both ends of the pier."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    union:{x:-4.122,z:-8.55,yaw:0,lowPanel:true},cell:{x:-3.5,z:5.5,yaw:Math.PI},
    back:{x:-2.19,z:-1.16,yaw:Math.atan2(-1.932,-3.84),lowPanel:true},inner:{x:-3.5,z:-.61,yaw:0},
    cyan:{x:-2.35,z:-7.2,yaw:0},amber:{x:-4.5,z:5.6,yaw:Math.PI},
    patch:{x:-2.35,z:-7.2,yaw:-.76,lowPanel:true},catch:{x:-4.5,z:5.6,yaw:2.865},
    tug:{x:-3.5,z:-8.73,yaw:0,lowPanel:true},bank:t.machineLog(k,s),hold:t.coverView(k,s),
    approach:st[1],return:t.returnCrossing(k,s),lane:{x:0,z:-8,yaw:0}};"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['water','tape','line','teeth','wire'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry'].includes(m.id))return m;
      const names={dockWater:'water',dockWrap:'tape',dockLine:'line',dockJaw:'teeth',dockWire:'wire'};
      const faces=m.faces.map(f=>names[f.material]?{...f,material:'mask'+names[f.material]}:f);"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('union', 'tug', 'patch', 'back'):
        tags = ['water', 'tape', 'line']
    elif name in ('cell', 'inner', 'catch', 'bank'):
        tags = ['water', 'teeth', 'wire']
    else:
        return
    for tag in tags:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


FENDERS = [
    dict(x=-.63, z=11.01, w=.06, d=.1, h=1.85),
    dict(x=4.77, z=5.95, w=.06, d=.1, h=1.55),
]
QUAY_CAMERAS = CAMERAS + """
  poses.cutter={x:.2,z:14.27,yaw:Math.PI,lowPanel:true};
  poses.chart={x:.2,z:7.13,yaw:0,lowPanel:true};
  poses.shoe={x:-2.35,z:8.42,yaw:Math.atan2(1.72,2.59),lowPanel:true};
  poses.locker={x:6,z:9.45,yaw:Math.PI,lowPanel:true};
  poses.lens={x:1.86,z:6.77,yaw:Math.atan2(2.94,-1.77),lowPanel:true};
  poses.iris={x:3.28,z:5.05,yaw:Math.atan2(1.52,-.05),lowPanel:true};
  poses.guard={x:3.21,z:3.84,yaw:Math.atan2(1.56,2.11),lowPanel:true};
  poses.inlet={x:-2.41,z:13.34,yaw:Math.atan2(2.61,-2.64),lowPanel:true};
"""
QUAY_GEOMETRY = GEOMETRY + """
  for(const index of [2,8,9]){
    const id='frontline-screen-'+index,b=s.frontline.cover[index+2];
    if(!b)continue;
    const pose=s.instances.find(i=>i.mesh===id),m=s.meshes.find(m=>m.id===id);
    const size=[Math.max(b.w,b.d),b.h,Math.min(b.w,b.d)];
    if(!pose||!m||pose.rotationY!==(b.w<b.d?Math.PI/2:0)||
       pose.position.some((v,i)=>v!==[b.x,0,b.z][i])||pose.scale.some((v,i)=>v!==size[i]))
      throw Error('Dock edge differs from its collision box');
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    if(!bounds.flat().every(Number.isFinite))throw Error('Non-finite dock vertex');
    if(index>=8&&bounds.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
      throw Error('Fender bounds differ from server');
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
  const watch=s.meshes.find(m=>m.id==='harbor-net-watch');
  if(watch){
    const i=s.instances.find(i=>i.mesh===watch.id);
    if(i.position.some((v,j)=>v!==[6,0,5][j])||watch.vertices.some(([x,y,z])=>
        !(x>=-1.2&&x<=-1.18&&y>=0&&y<=1.55&&Math.abs(z)<=1)))
      throw Error('Scanner projects beyond the locker');
  }
"""

# Restrict each label to its own fitting. The signal bands share pigments with the scanner.
QUAY_TAGS = """const tags=['sail','course','rim','eye','cable','shoe','guard'];"""
QUAY_SELECT = """
      const keys={
        'frontline-screen-2':{quayEnamel:'masksail',quayPin:'maskcourse'},
        'harbor-net-watch':{quayLens:'maskrim',quayAlarm:'maskeye'},
        'frontline-screen-8':{quayPin:'maskshoe'},
        'frontline-screen-9':{quayAlarm:'maskguard'}
      }[m.id];
      if(!keys)return m;
      const faces=m.faces.map(f=>{
        if(!keys[f.material])return f;
        if(m.id==='frontline-screen-2'){
          if(f.material==='quayEnamel'&&f.indices.length!==3)return f;
          if(f.material==='quayPin'&&f.indices.length!==8)return f;
        }
        if(m.id==='harbor-net-watch'&&f.material==='quayAlarm'){
          if(f.indices.length===20)return {...f,material:'maskeye'};
          if(!f.indices.every(i=>Math.abs(m.vertices[i][0]+1.19)<.0001))return f;
          return {...f,material:'maskcable'};
        }
        return {...f,material:keys[f.material]};
      });
"""


def check_fittings(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', QUAY_CAMERAS).replace('/* GEOMETRY */', QUAY_GEOMETRY)
    capture = CAPTURE.replace('/* TAGS */', QUAY_TAGS).replace('/* SELECT */', QUAY_SELECT)
    required = {'cutter': ('sail', 'course'), 'chart': ('sail', 'course'),
                'shoe': ('shoe',), 'guard': ('guard',), 'lens': ('rim', 'eye', 'cable'),
                'iris': ('rim', 'eye'), 'inlet': ('sail', 'shoe')}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='harbor', weather='rain'))
            assert info['revision'] == report['after'] and info['cover'][10:] == FENDERS
            poses = {k: report['poses'][k] for k in required}
            result = page.evaluate(capture, dict(world='harbor', poses=poses, canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['fittings'] = result['features']
            assert len(rows) == len(required)*6
            for row in rows:
                for tag in required[row['name']]:
                    if row[tag] < 4:
                        report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, fenders=False):
    pairs = [('union', 'back'), ('cell', 'inner')]
    if fenders:
        pairs.extend([(), (), ('cutter', 'chart'), (), (), (), (), (), ('shoe',), ('guard',)])
    filename = 'fenders.json' if fenders else 'dock.json'
    compare_equipment(before_url, after_url, output, world='harbor', title='Breakwater', weather='rain',
                      cameras=QUAY_CAMERAS if fenders else CAMERAS,
                      geometry=QUAY_GEOMETRY if fenders else GEOMETRY, tags=TAGS, select=SELECT,
                      added_cover=FENDERS if fenders else (), walls={(6, 5): ('locker',)} if fenders else {},
                      pairs=pairs, edges={'locker': -.5}, validate=validate,
                      sealed_centres=('cell', 'inner'),
                      filename=filename, method='Compare fixed camera poses on both releases. Read the '
                      'crew ties and repaired hose, the matching water drop and both machine contacts.')


    if fenders:
        check_fittings(after_url, output / filename)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--fenders', action='store_true')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, fenders=args.fenders)
