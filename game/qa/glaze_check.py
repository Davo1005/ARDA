"""Check the Glaze Circuit bowls, split kiln grilles and growing shed from both lanes."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    nursery:st[0],sprout:{...t.crewView(k,s),lowPanel:true},vents:t.coverView(k,s),reject:{...t.machineLog(k,s),lowPanel:true},
    arm:st[2],approach:st[1],return:t.returnCrossing(k,s),
    tray:{x:-10.82,y:0,z:-19.85,yaw:Math.PI,lowPanel:true},
    belt:{x:7.15,y:0,z:7.75,yaw:-1.36122},
    shed:{x:-12.8,y:0,z:-25.21,yaw:0},
    jaws:{x:6.6,y:0,z:8.43,yaw:-Math.PI/2},
    tiles:{x:-1,y:0,z:-23,yaw:Math.atan2(-4.6,5.25)},
    reverse:{x:-4,y:0,z:-13.62,yaw:Math.atan2(-1.4,-4.2)}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','glaze-propagation']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='glaze-propagation'&&(bounds[2][0]<-.35||bounds[0][0]<-4||bounds[0][1]>4))
      throw Error('Shed projects past the gable');
  }
"""

TAGS = """const tags=['rim','seam','shoot','reject','fracture','vent','shed'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','glaze-propagation','frontline-screen-0','frontline-screen-3'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const mat=f.material;
        let label;
        if(m.id==='glaze-propagation'){
          if(mat==='seedGlass')label='shed';
        }else if(m.id.startsWith('frontline-screen-')){
          if(mat==='flLamp'||mat==='flSignal')label='vent';
        }else{
          if(mat==='seedCobalt')label='rim';
          if(mat==='seedLacquer')label='seam';
          if(mat==='seedLeaf')label='shoot';
          if(mat==='seedFault')label='reject';
          if(mat==='seedClay')label='fracture';
        }
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = []
    if name in ('sprout', 'tray'):
        required += ['rim', 'seam', 'shoot']
    if name in ('reject', 'belt', 'jaws'):
        required += ['rim', 'reject', 'fracture']
    if name == 'shed':
        required += ['shed']
    if name in ('vents', 'tiles', 'reverse'):
        required += ['vent']
    if (name in ('tiles', 'reverse') or (name == 'vents' and row['zoom'] == 1)) and row['groups']['vent'] < 2:
        issues.append(f"{mode} {name} at {row['zoom']}× cannot separate kiln vents")
    for tag in required:
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")


POST = dict(x=-2.97, z=.05, w=.09, d=.12, h=1.85)

HALL_CAMERAS = CAMERAS + """
  poses.courier={x:-2.125,z:-3.75,yaw:0,lowPanel:true};
  poses.sorter={x:-2.125,z:3.56,yaw:Math.PI,lowPanel:true};
  poses.upright={x:-4.9,z:1.96,yaw:Math.atan2(1.93,-1.91),lowPanel:true};
  poses.aisle={x:-3.5,z:-5.17,yaw:Math.atan2(.53,5.22)};
  poses.bridge={x:-4.93,z:-2.19,yaw:Math.atan2(2.805,1.94),lowPanel:true};
"""
HALL_GEOMETRY = GEOMETRY + """
  for(const index of [4,5]){
    const id='frontline-screen-'+index,b=s.frontline.cover[index+2];
    if(!b)continue;
    const pose=s.instances.find(i=>i.mesh===id),m=s.meshes.find(m=>m.id===id);
    const size=[Math.max(b.w,b.d),b.h,Math.min(b.w,b.d)];
    if(!pose||!m||pose.rotationY!==(b.w<b.d?Math.PI/2:0)||
       pose.position.some((v,i)=>v!==[b.x,0,b.z][i])||pose.scale.some((v,i)=>v!==size[i]))
      throw Error('Paper hall transform differs from the server');
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    if(!bounds.flat().every(Number.isFinite))throw Error('Non-finite kiln vertex');
    if(index===5&&bounds.flat().some((v,i)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][i])>1e-7))
      throw Error('Striped post differs from the server bounds');
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

# Restrict colour IDs to this kiln. The bowls beyond the hall share its palette.
HALL_SELECT = """
      const keys={
        'frontline-screen-4':{seedPorcelain:'maskpaper',seedVein:'maskstem',seedLacquer:'maskgold',
                              seedFault:'maskcross',seedSlip:'maskoptic'},
        'frontline-screen-5':{seedCobalt:'maskstripe',seedLacquer:'maskcollar'}
      }[m.id];
      if(!keys)return m;
      // Count only the bird's white paper and the leaves. The white
      // dials, stems and pot rims cannot satisfy these controls.
      const faces=m.faces.map(f=>{
        if(!keys[f.material])return f;
        const vs=f.indices.map(i=>m.vertices[i]);
        if(f.material==='seedPorcelain'&&!vs.every(v=>v[1]>.79&&Math.abs(v[0])<.16))return f;
        if(f.material==='seedVein'&&f.indices.length!==3)return f;
        return {...f,material:keys[f.material]};
      });
"""


WEST_EDGES = [
    dict(x=-5.381, z=-16.695, w=.112, d=.11, h=1.85),
    dict(x=-6.8975, z=-16.65, w=.045, d=.1, h=1.85),
    dict(x=-.115, z=7.22, w=.23, d=.06, h=1.85),
]
WEST_CAMERAS = HALL_CAMERAS + """
  poses.vault={x:-4.75,z:-20.96,yaw:0,lowPanel:true};
  poses.reader={x:-4.75,z:-13.04,yaw:Math.PI,lowPanel:true};
  poses.trim={x:-5.54,z:-20.22,yaw:Math.atan2(.159,3.525),lowPanel:true};
  poses.corner={x:-8.07,z:-18.02,yaw:Math.atan2(1.1725,1.37)};
  poses.gate={x:-1.32,z:4.74,yaw:Math.atan2(1.205,2.48),lowPanel:true};
  poses.inside={x:1.48,z:9.42,yaw:Math.atan2(-1.595,-2.2),lowPanel:true};
"""
WEST_GEOMETRY = HALL_GEOMETRY.replace('[4,5]', '[3,4,5,6,7,8]').replace('index===5', 'index>=5')
WEST_SELECT = """
      const keys={
        'frontline-screen-3':{seedVein:'maskleaves',seedPorcelain:'maskpacket',
                              seedFault:'maskread',flRubber:'maskbar'},
        'frontline-screen-6':{seedCobalt:'masktrim'},
        'frontline-screen-7':{seedCobalt:'maskcorner'},
        'frontline-screen-8':{seedFault:'maskgate'}
      }[m.id];
      if(!keys)return m;
      const faces=m.faces.map(f=>{
        if(!keys[f.material])return f;
        const vs=f.indices.map(i=>m.vertices[i]);
        // Leave the decorative pips and drawer slots out of the packet and scanner checks.
        if(f.material==='seedPorcelain'&&!vs.every(v=>v[1]<.25))return f;
        if(f.material==='flRubber'&&!vs.every(v=>v[2]>.447&&v[1]>.72))return f;
        if(m.id==='frontline-screen-3'&&f.material==='seedFault'&&!vs.every(v=>v[1]>.72))return f;
        return {...f,material:keys[f.material]};
      });
"""


def inspect_hall(url, path, slipcase=False):
    report = json.loads(path.read_bytes())
    cameras, geometry = (WEST_CAMERAS, WEST_GEOMETRY) if slipcase else (HALL_CAMERAS, HALL_GEOMETRY)
    load = LOAD.replace('/* CAMERAS */', cameras).replace('/* GEOMETRY */', geometry)
    # Each RGB mask pass encodes at most seven nonzero labels.
    passes = [('hall', "const tags=['paper','stem','gold','cross','optic','stripe','collar'];",
               HALL_SELECT, {'courier': ('paper', 'stem', 'gold'), 'sorter': ('cross', 'optic'),
                             'upright': ('stripe', 'collar'), 'bridge': ('stem', 'gold')})]
    if slipcase:
        passes.append(('west', "const tags=['leaves','packet','read','bar','trim','corner','gate'];",
                       WEST_SELECT, {'vault': ('leaves', 'packet'), 'reader': ('read', 'bar'),
                                     'trim': ('trim',), 'corner': ('corner',),
                                     'gate': ('gate',), 'inside': ('gate',)}))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='seoul', weather='ash'))
            assert info['revision'] == report['after'] and info['cover'][7:] == [POST] + (WEST_EDGES if slipcase else [])
            for section, tags, select, required in passes:
                capture = CAPTURE.replace('/* TAGS */', tags).replace('/* SELECT */', select)
                poses = {k: report['poses'][k] for k in required}
                result = page.evaluate(capture, dict(world='seoul', poses=poses, canvas=mode=='Canvas', updated=True))
                rows = report['renders'][mode][section] = result['features']
                assert len(rows) == len(required)*6
                for row in rows:
                    for tag in required[row['name']]:
                        if row[tag] < 4:
                            report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
            page.close()
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, shuttle=False, slipcase=False):
    shuttle = shuttle or slipcase
    pairs = [('sprout', 'tray'), ('reject', 'belt')]
    if shuttle:
        pairs.extend([(), (), (), (), ('courier', 'sorter')])
    cameras, geometry = (HALL_CAMERAS, HALL_GEOMETRY) if shuttle else (CAMERAS, GEOMETRY)
    added = [POST] if shuttle else []
    edges = {'courier': -.5, 'sorter': -.5}
    filename = 'shuttle.json' if shuttle else 'glaze.json'
    if slipcase:
        cameras, geometry, added = WEST_CAMERAS, WEST_GEOMETRY, WEST_EDGES
        pairs[5] = ('vault', 'reader')
        pairs.extend([(), ('trim',), ('corner',), ('gate', 'inside')])
        edges.update(trim=-.5, gate=-.5, inside=-.5)
        filename = 'slipcase.json'
    compare_equipment(before_url, after_url, output, world='seoul', title='Glaze Circuit', weather='ash',
                      cameras=cameras, geometry=geometry,
                      tags=TAGS, select=SELECT, added_cover=added,
                      pairs=pairs, edges=edges,
                      validate=validate, filename=filename,
                      method='Trace the blue lip, forked repair and folded shoots, grip, reject signal, '
                             'split furnace vents and the propagation shed.')

    if shuttle:
        inspect_hall(after_url, output / filename, slipcase)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    edition = parser.add_mutually_exclusive_group()
    edition.add_argument('--shuttle', action='store_true')
    edition.add_argument('--slipcase', action='store_true')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, shuttle=args.shuttle, slipcase=args.slipcase)
