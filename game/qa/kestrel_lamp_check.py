"""Follow a stranded passenger's light from the rescue radio to the machine reader."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),west:{x:-11.65,y:0,z:-17.47,yaw:Math.PI/2},
    lens:t.machineLog(k,s),east:{x:24.45,y:0,z:10,yaw:-Math.PI/2},
    cases:t.coverView(k,s),reverse:{x:10.36,y:0,z:-27,yaw:0},
    watch:{x:7,y:0,z:-30.5,yaw:.708,detailHeight:6.1},
    flash:{x:29.5,y:0,z:6.75,yaw:-2.791,detailHeight:6.1},
    radio:st[0],approach:st[1],array:st[2],return:t.returnCrossing(k,s),
    line:t.districtView(k),cabin:{x:21.375,y:0,z:-33.5,yaw:0,detailHeight:6.1}};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','frontline-screen-1','frontline-relay']){
    const m=s.meshes.find(m=>m.id===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""

TAGS = """const tags=['lamp','glove','belt','ridge','radio','lens','case'];"""
SELECT = """const equipment={'frontline-salvage':'radio','frontline-foundry':'lens','frontline-screen-1':'case'};
      if(!equipment[m.id] && m.id!=='frontline-relay' && m.id!=='kestrel-snow-ridges')return m;
      const faces=m.faces.map(f=>{
        let tag;
        if(f.material==='ltAmber')tag=equipment[m.id] || (m.vertices[f.indices[0]][1]>7.25?'lamp':'belt');
        if(f.material==='ltGlove')tag='glove';
        if(f.material==='ltShade')tag='ridge';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def validate(mode, row, issues):
    name = row['name']
    required = {
        'crew': ['radio'], 'west': ['radio'], 'radio': ['radio'],
        'lens': ['lens'], 'east': ['lens'], 'array': ['lens'],
        'cases': ['case'], 'reverse': ['case'],
        'watch': ['lamp', 'glove', 'belt'], 'flash': ['lamp', 'glove', 'belt'],
        'cabin': ['lamp', 'glove', 'belt'], 'return': ['ridge']
    }
    for tag in required.get(name, []):
        if row[tag] < 4:
            issues.append(f"{mode} {name} at {row['zoom']}× tier {row['tier']} missing {tag}")
        if tag == 'lens' and row['groups'][tag] != 6:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate both sets of marks on the lens")
        if tag in ('radio', 'case') and row['groups'][tag] != 3:
            issues.append(f"{mode} {name} at {row['zoom']}× cannot separate the three marks on the {tag}")


WINGS = (
    dict(x=.5, z=-19.46, w=.75, d=.28, h=1.85),
    dict(x=9.49, z=-19, w=.22, d=.75, h=1.85),
    dict(x=13.463, z=-19, w=.126, d=.75, h=1.85),
)
WING_CAMERAS = CAMERAS + """
  poses.beacon={x:.5,z:-16.2,yaw:Math.PI,lowPanel:true};
  poses.lift={x:6.35,z:-19,yaw:Math.PI/2,lowPanel:true};
  poses.scanner={x:15.95,z:-19,yaw:-Math.PI/2,lowPanel:true};
"""
WING_GEOMETRY = GEOMETRY + """
  for(const [i,b] of s.frontline.cover.slice(6).entries()){
    const id='frontline-screen-'+(4+i),m=s.meshes.find(m=>m.id===id);
    const pose=s.instances.find(t=>t.mesh===id);
    if(!pose || pose.position[0]!==b.x || pose.position[1]!==0 || pose.position[2]!==b.z ||
       pose.rotationY!==(b.w<b.d?Math.PI/2:0) ||
       pose.scale.some((v,n)=>v!==[Math.max(b.w,b.d),b.h,Math.min(b.w,b.d)][n]))
      throw Error('Misplaced windbreak '+id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    const expected=[-.5,.5,0,1,-.5,.5];
    if(bounds.flat().some((v,n)=>Math.abs(v-expected[n])>1e-7))throw Error('Panel bounds '+id);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
"""
WING_SELECT = """
      if(!['frontline-screen-4','frontline-screen-5','frontline-screen-6'].includes(m.id))return m;
      const labels={ltAmber:'maskbeacon',ltBrass:'maskcable',flGlow:'maskoptic',flFrost:'maskice'};
      const faces=m.faces.map(f=>labels[f.material]?{...f,material:labels[f.material]}:f);
"""


def check_wings(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', WING_CAMERAS).replace('/* GEOMETRY */', WING_GEOMETRY)
    capture = CAPTURE.replace('/* TAGS */', "const tags=['beacon','cable','optic','ice'];")
    capture = capture.replace('/* SELECT */', WING_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='kestrel-cableway', weather='snow'))
            assert info['revision'] == report['after'] and info['cover'][6:] == list(WINGS)
            poses = {k: report['poses'][k] for k in ('beacon', 'lift', 'scanner')}
            result = page.evaluate(capture, dict(world='kestrel-cableway', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['panels'] = result['features']
            assert len(rows) == 18
            for row in rows:
                required = ('optic', 'ice') if row['name'] == 'scanner' else ('beacon', 'cable', 'ice')
                for tag in required:
                    if row[tag] < 4:
                        report['issues'].append(f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']} missing {tag}")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])
    print('All three end plates passed at both zooms, both renderers and all three tiers.')


def check(before_url, after_url, output, *, windbreak=False, retained=False):
    windbreak = windbreak or retained
    compare_equipment(before_url, after_url, output, world='kestrel-cableway', title='Kestrel Cableway', weather='snow',
                      cameras=WING_CAMERAS if windbreak else CAMERAS,
                      geometry=WING_GEOMETRY if windbreak else GEOMETRY, tags=TAGS, select=SELECT,
                      added_cover=WINGS if windbreak and not retained else (),
                      pairs=[('crew', 'west'), ('lens', 'east'), (), ('cases', 'reverse')],
                      edges={'reverse': -.5}, validate=validate, filename='windbreak.json' if windbreak else 'kestrel.json',
                      method='Trace the amber marks on both sides of the rescue radio, cargo case and machine lens. '
                             'Look back to the lamp in the gondola against the snow.' +
                             (' Both releases include all three plates.' if retained else
                              ' Compare with all three additional solid end plates.' if windbreak else ''))
    if windbreak:
        check_wings(after_url, output / 'windbreak.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--windbreak', action='store_true', help='Check the three fitted end plates')
    parser.add_argument('--retained', action='store_true', help='Compare releases that both have end plates')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, windbreak=args.windbreak, retained=args.retained)
