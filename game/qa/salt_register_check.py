"""Compare the salt register, its drawer and two copies of the machine readout."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:14.21,z:-9.05,yaw:Math.PI+.07},
    machine:t.machineLog(k,s),opposite:{x:14,z:8.7,yaw:0,lowPanel:true},
    cover:t.coverView(k,s),rear:{x:30.4,z:-1.18,yaw:Math.PI,lowPanel:true},
    drawer:{x:30.4,z:-11.41,yaw:0,lowPanel:true},
    // At 1× the cell stack on the right also has a lit display.
    dish:{x:35.5,z:12.5,yaw:-1.9391690133095505,detailHeight:7.19,featureColumns:[240,560]},
    bank:st[0],approach:st[1],radio:st[2],return:t.returnCrossing(k,s),
    receiver:t.districtView(k),clamp:{x:33.5,z:2.58,yaw:-Math.PI/2,detailHeight:7.19}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-4','frontline-roof']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    const overlay=s.meshes.find(m=>m.id==='archive-register-'+({
      'frontline-salvage':'radio','frontline-foundry':'bank','frontline-screen-4':'case','frontline-roof':'reader'
    })[id]);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id);
    // The roof display is rotated a quarter turn. The other fittings
    // use exactly the translation and scale of their parent cover.
    const parent=s.instances.find(i=>i.mesh===m.id);
    const roof=id==='frontline-roof';
    if(!roof && ['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Mismatched fixture transform '+id);
    for(const [x,y,z] of overlay.vertices){
      const pt=roof?[pose.position[0]+z,pose.position[1]+y,pose.position[2]-x]:[x,y,z];
      if(pt.some((u,j)=>u<bounds[j][0]-.00001 || u>bounds[j][1]+.00001))
        throw Error('Outside silhouette bounds '+id+' '+pt);
    }
    shapes[id].fixtureTriangles=overlay.faces.reduce((n,f)=>n+f.indices.length-2,0);
    if(id==='frontline-foundry'||roof){
      const rows=[[],[],[]];
      const centre=roof?0:.752*1.3,step=roof ? .611 : .146;
      for(const f of overlay.faces.filter(f=>f.material==='lgRead'||f.material==='lgGap')){
        const pts=f.indices.map(i=>overlay.vertices[i]);
        const avg=j=>pts.reduce((a,v)=>a+v[j],0)/pts.length;
        if(!roof && avg(2)>0)continue;
        const row=1-Math.round((avg(1)*(roof?1:1.3)-centre)/step);
        rows[row].push([avg(0)*(roof?-1:1),f.material==='lgGap'?'o':'x']);
      }
      const grid=rows.map(r=>r.sort(([a],[b])=>a-b).map(c=>c[1]).join(''));
      if(grid.join('/')!=='xxxx/xxox/xxxx')throw Error('Wrong register '+id+' '+grid.join('/'));
      shapes[id].grid=grid;
    }
  }
"""

TAGS = """const tags=['peaks','book','paper','top','middle','bottom','missing'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='archive-register-radio'){
          if(f.material==='lgSalt' && f.indices.length===3)tag='peaks';
          if(f.material==='lgRed')tag='book';
        }else if(m.id==='archive-register-case' && ['lgPaper','lgRed','lgFold'].includes(f.material))tag='paper';
        else if(f.material==='lgGap')tag='missing';
        else if(f.material==='lgRead' && m.id.startsWith('archive-register-')){
          const roof=m.id==='archive-register-reader';
          const y=f.indices.reduce((a,i)=>a+m.vertices[i][1],0)/f.indices.length;
          const row=1-Math.round((y*(roof?1:1.3)-(roof?0:.752*1.3))/(roof ? .611 : .146));
          tag=['top','middle','bottom'][row];
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'radio'):
        marks = {'peaks': 2, 'book': 1}
    elif name in ('drawer', 'rear', 'cover'):
        marks = {'paper': 1}
    elif name in ('dish', 'clamp', 'machine', 'opposite', 'bank'):
        marks = {'top': 4, 'middle': 3, 'bottom': 4, 'missing': 1}
    else:
        return
    for tag, count in marks.items():
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if count and row['groups'][tag] != count:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate {count} marks in {tag}")


REGISTER = dict(x=26.5, z=7.5, w=3.8, d=.75, h=1.85)
DRAWER = dict(x=30.4, z=-6.15, w=3.35, d=.75, h=1.85)
NEW_REGISTER = dict(REGISTER, x=26.517, w=3.834)
NEW_DRAWER = dict(DRAWER, x=30.506, w=3.562)
BINDING_CAMERAS = CAMERAS + """
  poses.seal={x:26.5,z:3.78,yaw:0,lowPanel:true};
  poses.punch={x:26.5,z:11.22,yaw:Math.PI,lowPanel:true};
  poses.stamp={x:25.68,z:5.24,yaw:0,lowPanel:true};
  poses.lens={x:26.22,z:9.76,yaw:Math.PI,lowPanel:true};
  poses.spine={x:35.42,z:-6.15,yaw:-Math.PI/2,lowPanel:true};
  poses.edge={x:31.71,z:7.5,yaw:-Math.PI/2,lowPanel:true};
  poses.turn={x:30.07,z:4.51,yaw:Math.atan2(-3.57,2.99),lowPanel:true};
  poses.corner={x:34.3,z:-9.48,yaw:Math.atan2(-3.9,3.33),lowPanel:true};
"""
BINDING_GEOMETRY = GEOMETRY.replace("'frontline-screen-4','frontline-roof'",
                                    "'frontline-screen-1','frontline-screen-4','frontline-roof'")
BINDING_SELECT = """
      if(!['frontline-screen-1','frontline-screen-4'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        let tag=({cfSeal:'seal',cfLens:'lens',cfPunch:'punch',cfReject:'reject'})[f.material];
        if(f.material==='lgSalt' && f.indices.every(i=>m.vertices[i][0]===.5))tag='stripes';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def check_binding(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', BINDING_CAMERAS).replace('/* GEOMETRY */', BINDING_GEOMETRY)
    counts = dict(seal=1, lens=1, punch=3, reject=1, stripes=1)
    machine = ('lens', 'punch', 'reject')
    required = dict(seal=('seal',), stamp=('seal',), punch=machine, lens=machine,
                    edge=('stripes',), spine=('stripes',))
    capture = CAPTURE.replace('/* TAGS */', 'const tags='+json.dumps(list(counts))+';')
    capture = capture.replace('/* SELECT */', BINDING_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='salt-archive', weather='dust'))
            assert info['revision'] == report['after'] and info['cover'][6] == NEW_DRAWER and info['cover'][3] == NEW_REGISTER
            poses = {k: report['poses'][k] for k in required}
            result = page.evaluate(capture, dict(world='salt-archive', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['binding'] = result['features']
            assert len(rows) == len(required)*6
            for row in rows:
                for tag in required[row['name']]:
                    if row[tag] < 4 or row['groups'][tag] != counts[tag]:
                        label = f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']}"
                        report['issues'].append(f"{label} cannot distinguish {counts[tag]} {tag} groups")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, counterfoil=False, retained=False):
    filename = 'counterfoil.json' if counterfoil else 'salt.json'
    register = ('seal', 'punch') if counterfoil else ()
    compare_equipment(before_url, after_url, output, world='salt-archive',
                      title='Salt Archive', weather='dust',
                      cameras=BINDING_CAMERAS if counterfoil else CAMERAS,
                      geometry=BINDING_GEOMETRY if counterfoil else GEOMETRY, tags=TAGS, select=SELECT,
                      east_extensions=[(REGISTER, NEW_REGISTER), (DRAWER, NEW_DRAWER)] if counterfoil and not retained else (),
                      pairs=[('crew', 'back'), ('machine', 'opposite'), (), register, (), (),
                             ('cover', 'rear')],
                      edges={}, validate=validate, filename=filename,
                      method='Compare the red binding between the salt peaks with the folded paper. '
                             'Read four, three and four blue cells and one amber outline on both machines. '
                             'Count the roof display in columns 240–559, clear of the ground battery at right.')
    if counterfoil:
        check_binding(after_url, output / filename)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--counterfoil', action='store_true', help='check the two new east bindings')
    parser.add_argument('--retained', action='store_true',
                        help='Compare two editions with both east bindings already fitted')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, counterfoil=args.counterfoil or args.retained, retained=args.retained)
