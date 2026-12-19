"""Check Ink Junction's press, relay and clock wall on two published builds."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    relay:st[0],press:t.crewView(k,s),wall:t.coverView(k,s),embargo:t.machineLog(k,s),
    van:st[2],approach:st[1],return:t.returnCrossing(k,s),
    delivery:{x:-2.75,y:0,z:-23.75,yaw:-.25},broadcast:{x:3,y:0,z:17.65,yaw:0},
    back:{x:-5.5,y:0,z:-11.62,yaw:Math.PI},reels:{x:4,y:0,z:18.6,yaw:Math.PI},
    antenna:{x:4,y:0,z:-6.25,yaw:.142}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','press-clock-broadcast','press-radio-studio']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m)continue;
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='press-radio-studio' && bounds[2][0]<=a.halfSize)throw Error('Studio crosses boundary');
  }
"""

TAGS = """const tags=['edge','diamond','wheel','reels','letters','west','east'];"""
SELECT = """if(!['frontline-salvage','frontline-foundry','press-clock-broadcast'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y]=m.vertices[f.indices[0]];
        let label;
        if(m.id==='frontline-salvage'){
          if(f.material==='pressRed')label='diamond';
          if(f.material==='pressGold'&&f.indices.length===4)label='edge';
          if(f.material==='pressBronze'&&x<-.21)label='wheel';
        }else if(m.id==='frontline-foundry'){
          if(f.material==='pressBronze')label='reels';
        }else{
          if(f.material==='flLamp'&&Math.abs(x-3)<1&&y>1.3)label='letters';
          if(f.material==='pressBell')label=x<3?'west':'east';
        }
        return label?{...f,material:'mask'+label}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = []
    if name in ('press', 'van', 'back', 'delivery'):
        required += ['edge', 'diamond', 'wheel']
    if name in ('relay', 'embargo', 'reels') and row['zoom']==1:
        required += ['reels']
    if name=='broadcast':
        required += ['letters', 'west', 'east']
    for feature in required:
        if row[feature]<4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {feature}")


GATE = dict(x=-8.38, z=-20, w=.085, d=.12, h=1.85)
STREET_CAMERAS = CAMERAS + """
  poses.paper={x:-7.59,z:-20.05,yaw:Math.atan2(-.285,3.175),lowPanel:true};
  poses.reader={x:-7.875,z:-13.69,yaw:Math.PI,lowPanel:true};
  poses.edition={x:-9.45,z:-19.53,yaw:Math.atan2(1.575,2.655),lowPanel:true};
  poses.censor={x:-9.45,z:-14.22,yaw:Math.atan2(1.575,-2.655),lowPanel:true};
  poses.gate={x:-8.38,z:-23.4,yaw:0,lowPanel:true};
  poses.barcode={x:-11.52,z:-20,yaw:Math.PI/2,lowPanel:true};
  poses.stamps={x:-4.91,z:-20,yaw:-Math.PI/2,lowPanel:true};
"""

STREET_GEOMETRY = GEOMETRY + """
  for(const i of [0,4]){
    const id='frontline-screen-'+i,b=s.frontline.cover[i+2];
    if(i===4&&!b)continue; // The previous edition ends at screen 3.
    const m=s.meshes.find(m=>m.id===id),pose=s.instances.find(p=>p.mesh===id);
    const scale=[Math.max(b.w,b.d),b.h,Math.min(b.w,b.d)];
    if(!pose || pose.rotationY!==(b.w<b.d?Math.PI/2:0) ||
       pose.position.some((v,j)=>v!==[b.x,0,b.z][j]) || pose.scale.some((v,j)=>v!==scale[j]) ||
       m.faces.some(f=>!s.materials[f.material]))throw Error('Missing material or misplaced '+id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    if(bounds.flat().some((v,j)=>Math.abs(v-[-.5,.5,0,1,-.5,.5][j])>1e-7))
      throw Error('Incorrect envelope for '+id);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

STREET_SELECT = """
      if(!['frontline-screen-0','frontline-screen-4'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [,y,z]=m.vertices[f.indices[0]];
        let tag;
        if(m.id==='frontline-screen-4'){
          if(f.material==='pressGold' && y>.4)tag='stripes';
          if(f.material==='flGlow')tag='pulse';
        }else if(z<0){
          if(f.material==='pressPaper')tag='letters';
          if(f.material==='pressInk')tag='columns';
        }else{
          if(f.material==='flGlow' && f.indices.length===12)tag='lens';
          if(['flGlow','flLamp'].includes(f.material) && y*1.85>1.27)tag='code';
          if(f.material==='flLamp' && y*1.85<1.1)tag='clamps';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def check_street(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', STREET_CAMERAS).replace('/* GEOMETRY */', STREET_GEOMETRY)
    # Column counts distinguish the three separate letters from registration pins.
    counts = dict(letters=3, columns=2, lens=1, code=7, clamps=2, stripes=1, pulse=1)
    press, machine, gate = ('letters', 'columns'), ('lens', 'code', 'clamps'), ('stripes', 'pulse')
    required = dict(paper=press, edition=press, reader=machine, censor=machine, gate=gate,
                    barcode=gate, stamps=gate)
    capture = CAPTURE.replace('/* TAGS */', 'const tags='+json.dumps(list(counts))+';')
    capture = capture.replace('/* SELECT */', STREET_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='melbourne', weather='rain'))
            assert info['revision'] == report['after'] and info['cover'][6] == GATE
            poses = {k: report['poses'][k] for k in required}
            result = page.evaluate(capture, dict(world='melbourne', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['street'] = result['features']
            assert len(rows) == len(required)*6
            for row in rows:
                for tag in required[row['name']]:
                    if row[tag] < 4 or row['groups'][tag] != counts[tag]:
                        label = f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']}"
                        report['issues'].append(f"{label} cannot distinguish {counts[tag]} {tag} groups")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, newsprint=False):
    filename = 'newsprint.json' if newsprint else 'ink-press.json'
    compare_equipment(before_url, after_url, output, world='melbourne', title='Ink Junction', weather='rain',
                      cameras=STREET_CAMERAS if newsprint else CAMERAS,
                      geometry=STREET_GEOMETRY if newsprint else GEOMETRY, tags=TAGS, select=SELECT,
                      pairs=[('press', 'back'), ('embargo', 'reels')], edges={},
                      walls={(-7.875, -16.875): ('paper', 'reader'),
                             (GATE['x'], GATE['z']): ('barcode', 'stamps')} if newsprint else None,
                      added_cover=[GATE] if newsprint else (),
                      validate=validate, filename=filename,
                      method='Test the printed edge, diamond and flywheel from both sides of the van. '
                             'Check both brass horns and the lettering below the clock independently.')
    if newsprint:
        check_street(after_url, output / filename)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--newsprint', action='store_true', help='compare the gate reader with the open lane')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, newsprint=args.newsprint)
