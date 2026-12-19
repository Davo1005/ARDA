"""Check the emergency nursery lamp, its cuttings and the severed greenhouse feed."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, compare_equipment, write


CAMERAS = """const poses={
    crew:t.crewView(k,s),back:{x:-20,z:-5.4,yaw:Math.PI},
    machine:t.machineLog(k,s),opposite:{x:-4,z:15.73,yaw:0},
    cover:t.coverView(k,s),rear:{x:-11.7,z:10.3,yaw:0},
    lamp:{x:-20,z:-2.4,yaw:Math.PI},
    shed:{x:-26,z:15,yaw:-Math.PI/2,detailHeight:2.98},
    outpost:st[0],approach:st[1],signal:st[2],return:t.returnCrossing(k,s),
    garden:t.districtView(k),arches:{x:-33,z:15,yaw:-Math.PI/2,detailHeight:2.45}};"""

GEOMETRY = """const shapes={};
  const bounds=m=>[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
  const triangles=m=>m.faces.reduce((n,f)=>n+f.indices.length-2,0);
  for(const [id,key] of [['frontline-salvage','bed'],['frontline-foundry','bank'],
                          ['outer-works-W','shed'],['frontline-screen-0','freight']]){
    const m=s.meshes.find(m=>m.id===id);
    const data=shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    const overlay=s.meshes.find(m=>m.id==='reed-'+key);
    if(!overlay)continue;
    const pose=s.instances.find(i=>i.mesh===overlay.id),parent=s.instances.find(i=>i.mesh===m.id);
    if(['position','scale','rotationY'].some(k=>JSON.stringify(parent[k])!==JSON.stringify(pose[k])))
      throw Error('Fixture lost its parent '+key);
    data.fixtureTriangles=triangles(overlay);
    data.fixtureBounds=bounds(overlay);
    if(key==='bed'){
      for(const material of ['rlLamp','rlClay','rlShoot']){
        const faces=overlay.faces.filter(f=>f.material===material && f.indices.length===4);
        data[material]=[...new Set(faces.map(f=>+((Math.min(...f.indices.map(i=>overlay.vertices[i][0]))+
          Math.max(...f.indices.map(i=>overlay.vertices[i][0])))/2).toFixed(3)))];
      }
      if(data.rlClay.length!==3 || data.rlLamp.length!==1 || data.rlLamp[0]!==data.rlClay[1])
        throw Error('Expected only the middle hood to be lit');
    }
    for(const pt of overlay.vertices)for(const [j,v] of pt.entries()){
      if(v<data.bounds[j][0]-.00001 || v>data.bounds[j][1]+.00001)
        throw Error('Outside mount '+key+' '+pt+' '+JSON.stringify(data.bounds));
    }
  }
"""

TAGS = """const tags=['shoots','lamp','pulse','clips','cable','arcs','cells'];"""
SELECT = """const faces=m.faces.map(f=>{
        let tag;
        if(m.id==='reed-bed' && f.material==='rlShoot')tag='shoots';
        if(m.id==='reed-bed' && f.material==='rlLamp')tag='lamp';
        if(m.id==='reed-freight' && f.material==='rlBrass')tag='clips';
        if(m.id==='reed-bank' && (f.material==='rlCream'||f.material==='rlGlass') && m.vertices[f.indices[0]][2]**2<.16)tag='cells';
        if(m.id.startsWith('reed-') && f.material==='rlPulse')tag='pulse';
        if(m.id==='reed-shed'){
          if(f.material==='rlWire')tag='cable';
          if(f.material==='rlFrame' && f.indices.length===4)tag='arcs';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });"""


def validate(mode, row, issues):
    name = row['name']
    if name in ('crew', 'back', 'lamp', 'signal'):
        expected = {'shoots': 3, 'lamp': 1}
    elif name == 'opposite' and row['zoom'] == 2:
        # The wall behind this camera leaves only the three central cells in the crop.
        expected = {'pulse': 1, 'cells': 3}
    elif name in ('machine', 'opposite', 'outpost'):
        expected = {'pulse': 1, 'cells': 5}
    elif name in ('cover', 'rear'):
        expected = {'clips': 2}
    elif name in ('shed', 'arches'):
        expected = {'cable': 2, 'arcs': 3, 'pulse': 1}
    else:
        return
    for tag, count in expected.items():
        if row[tag] < 4 or row['groups'][tag] < count:
            issues.append(f"{mode} {name} {row['zoom']}× tier {row['tier']} lost {tag}")


SHUTTER = dict(x=-21.5, z=4.7, w=1.75, d=.75, h=1.85)
REPAIRED = dict(SHUTTER, x=-21.51, w=1.77)
DOWNPIPE = dict(x=-9.925, z=15.3065, w=.15, d=.213, h=4.8)
DEWPOINT_CAMERAS = CAMERAS + """
  poses.leaf={x:-21.5,z:1.29,yaw:0,lowPanel:true};
  poses.valve={x:-21.5,z:8.06,yaw:Math.PI,lowPanel:true};
  poses.dew={x:-21.5,z:2.41,yaw:0,lowPanel:true};
  poses.meter={x:-21.5,z:6.99,yaw:Math.PI,lowPanel:true};
  poses.bookend={x:-23.27,z:2.27,yaw:Math.atan2(1.77,2.43),lowPanel:true};
  poses.mural={x:-16.2,z:12.5,yaw:Math.PI/2};
  poses.inlet={x:-14,z:14.15,yaw:Math.atan2(3.8,-1.65)};
  poses.turn={x:-15.6,z:8.4,yaw:Math.atan2(5.4,4.1)};
  poses.sill={x:-12.1,z:15.13,yaw:Math.PI/2};
  poses.tank={x:-7,z:12.5,yaw:-Math.PI/2};
"""
DEWPOINT_GEOMETRY = GEOMETRY + """
  for(const id of ['frontline-screen-1','dew-downpipe']){
    const m=s.meshes.find(m=>m.id===id);
    if(!m && id==='dew-downpipe')continue;
    if(m.faces.some(f=>f.material==='dewArc') && m.faces.filter(f=>f.material==='dewArc').length!==9)
      throw Error('Expected nine cyan dial segments');
    const pose=s.instances.find(a=>a.mesh===id),screen=id==='frontline-screen-1';
    const b=screen?s.frontline.cover[3]:a.blocks[a.blocks.length-5];
    const extent=screen?[1,1,1]:[b.w,b.h,b.d];
    shapes[id]={bounds:bounds(m),triangles:triangles(m)};
    if(!pose || pose.rotationY!==0 || pose.position.some((v,j)=>v!==[b.x,0,b.z][j]) ||
       pose.scale.some((v,j)=>v!==(screen?[b.w,b.h,b.d][j]:1)) ||
       shapes[id].bounds.some(([lo,hi],j)=>Math.abs(lo-(j===1?0:-.5)*extent[j])>1e-6 ||
                                             Math.abs(hi-(j===1?1:.5)*extent[j])>1e-6))
      throw Error('Outside server cover '+id);
  }
"""
DEWPOINT_SELECT = """
      const names=m.id==='frontline-screen-1'?{dewSun:'sun',dewDrop:'drop',dewLit:'bars',dewArc:'arc'}:
          m.id==='reedline-conservatory-walls-and-openings'?{dewBud:'blade'}:
          {};
      const faces=m.faces.map(f=>{
        let tag=names[f.material];
        if(m.id==='dew-downpipe' && f.material==='dewBand'){
          const h=m.vertices[f.indices[0]][1];
          if(h>=1 && h<1.4)tag=h<1.2?'lower':'upper';
        }
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def check_dewpoint(url, path):
    report = json.loads(path.read_bytes())
    load = LOAD.replace('/* CAMERAS */', DEWPOINT_CAMERAS).replace('/* GEOMETRY */', DEWPOINT_GEOMETRY)
    # The nine wedges overlap in projection along x, leaving two column runs.
    # The two copper bands share the same columns, so give each its own ID.
    # The oblique shutter view also sees the wall. Use separate R, G and B
    # bits for sun, drop and petal to avoid aliasing at the distant petal edge.
    counts = dict(sun=1, drop=1, bars=4, blade=1, arc=2, lower=1, upper=1)
    required = dict(leaf=('sun', 'drop'), valve=('bars', 'arc'), bookend=('sun', 'drop'),
                    mural=('blade',), turn=('blade',), sill=('lower', 'upper'))
    capture = CAPTURE.replace('/* TAGS */', 'const tags='+json.dumps(list(counts))+';')
    capture = capture.replace('/* SELECT */', DEWPOINT_SELECT)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for mode in ('WebGL', 'Canvas'):
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info = page.evaluate(load, dict(world='reedline-conservatory', weather='pollen'))
            assert info['revision'] == report['after'] and info['cover'][3] == REPAIRED
            assert info['blocks'][-5] == DOWNPIPE and 'dew-downpipe' in info['shapes']
            poses = {k: report['poses'][k] for k in required}
            result = page.evaluate(capture, dict(world='reedline-conservatory', poses=poses,
                                                 canvas=mode=='Canvas', updated=True))
            page.close()
            rows = report['renders'][mode]['dewpoint'] = result['features']
            assert len(rows) == len(required)*6
            for row in rows:
                for tag in required[row['name']]:
                    if row[tag] < 4 or row['groups'][tag] != counts[tag]:
                        label = f"{mode} {row['name']} at {row['zoom']}× tier {row['tier']}"
                        report['issues'].append(f"{label} cannot distinguish {counts[tag]} {tag} groups")
    write(path, report)
    if report['issues']:
        raise AssertionError(report['issues'])


def check(before_url, after_url, output, *, dewpoint=False):
    filename = 'dewpoint.json' if dewpoint else 'reedline.json'
    pairs = [('crew', 'back'), ('machine', 'opposite'), ('cover', 'rear')]
    if dewpoint:
        pairs.append(('leaf', 'valve'))
    compare_equipment(before_url, after_url, output, world='reedline-conservatory',
                      title='Reedline Conservatory', weather='pollen',
                      cameras=DEWPOINT_CAMERAS if dewpoint else CAMERAS,
                      geometry=DEWPOINT_GEOMETRY if dewpoint else GEOMETRY, tags=TAGS, select=SELECT,
                      west_extensions=[(SHUTTER, REPAIRED)] if dewpoint else (),
                      added_blocks=[DOWNPIPE] if dewpoint else (), pairs=pairs,
                      edges={'cover': -.5}, validate=validate, filename=filename,
                      method='Check three shoots, one lit hood, the five-cell trace and the freight straps. '
                             'Check the split feed, the inner fan arcs and the amber signal at the nursery.')
    if dewpoint:
        check_dewpoint(after_url, output / filename)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--dewpoint', action='store_true', help='check the nursery shutter and gallery drain')
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output, dewpoint=args.dewpoint)
