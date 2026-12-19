"""Follow both tray seals to the hand lever and the two empty ferry cradles."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import CAPTURE, LOAD, OPEN, write


CAMERAS = """const stops=t.platformViews(k,s,t.coverView(k,s),false);
  const poses={
    trays:{x:-23.55,z:-10.74,yaw:Math.PI/2},
    market:{x:-17.15,z:-8.4,yaw:Math.atan2(-2.35,-2.1)},
    tag:t.machineLog(k,s).alternate,
    back:{x:6.55,z:-7,yaw:Math.PI/2,lowPanel:true},
    gate:stops.find(v=>v.name==='Frozen gate'),
    ship:stops.find(v=>v.name==='Waiting ferry')
  };
  for(const [name,{x,z,yaw,lowPanel}] of Object.entries(poses))poses[name]={x,z,yaw,lowPanel:!!lowPanel};
"""

GEOMETRY = """const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','rime-ferry']){
    const m=s.meshes.find(m=>m.id===id);
    const box=[0,1,2].map(j=>[Math.min(...m.vertices.map(p=>p[j])),Math.max(...m.vertices.map(p=>p[j]))]);
    if(id==='rime-ferry'){
      if(box[2][1]>=-a.halfSize)throw Error('Boat reached play area');
    }else if([0,2].some(j=>box[j][0]<-.501 || box[j][1]>.501) || box[1][0]<0 || box[1][1]>1.001)
      throw Error('Fitting outside original cover '+id);
    shapes[id]=box;
  }
"""

SELECT = """
      if(!['frontline-salvage','frontline-foundry','rime-ferry'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const [x,y,z]=m.vertices[f.indices[0]];
        let tag;
        if(f.material==='rimeLeaf'){
          if(m.id==='frontline-salvage' && x>0)tag=y>.69?'upper':'lower';
          if(m.id==='frontline-foundry' && -Math.sign(z)*x>.06)tag='lever';
          if(m.id==='rime-ferry')tag=x>-.35?'left':'right';
        }
        if(f.material==='rimeInsulation' && m.id==='rime-ferry' &&
           Math.abs(z+41.72)<.001 && Math.abs(y-2.301)<.09)tag='notches';
        return tag?{...f,material:'mask'+tag}:f;
      });
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    load = LOAD.replace('/* CAMERAS */', CAMERAS).replace('/* GEOMETRY */', GEOMETRY)
    capture = CAPTURE.replace('/* SELECT */', SELECT).replace(
        '/* TAGS */', "const tags=['lower','upper','lever','left','right','notches'];")
    report = {'renders': {}, 'issues': [], 'photos': []}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for version in ('before', 'after'):
            page = browser.new_page()
            page.goto(getattr(args, version).rstrip('/') + '/health')
            page.evaluate(OPEN)
            setup = page.evaluate(load, dict(world='stockholm', weather='snow'))
            report[version] = setup['revision']
            for field in ('poses', 'shapes'):
                assert report.setdefault(field, setup[field]) == setup[field]
            for mode in ('webgl', 'canvas'):
                result = page.evaluate(capture, dict(world='stockholm', poses=setup['poses'],
                                                     canvas=mode == 'canvas', updated=version == 'after'))
                for key, data in result['photos'].items():
                    name, zoom = key.split('-')
                    if mode == 'webgl' and zoom == '1' and name not in ('trays', 'gate'):
                        continue
                    if mode == 'canvas' and (zoom == '1' or name not in ('trays', 'tag', 'gate', 'ship')):
                        continue
                    photo = f'{mode}-{version}-{key}.jpg'
                    (args.output / photo).write_bytes(base64.b64decode(data.split(',')[1]))
                    report['photos'].append(photo)
                if version == 'before':
                    continue
                rows = result['features']
                report['renders'][mode] = rows
                assert len(rows) == 36
                for row in rows:
                    name = row['name']
                    if name in ('trays', 'market'):
                        valid = min(row['lower'], row['upper']) >= 4
                    elif name in ('tag', 'back'):
                        valid = row['lever'] >= 4
                    else:
                        valid = min(row['left'], row['right'], row['notches']) >= 4
                        if row['zoom'] == 2:
                            valid = valid and row['groups']['notches'] == 3
                    if not valid:
                        report['issues'].append([mode, row])
            page.close()
    write(args.output / 'catkin.json', report)
    assert len(report['photos']) == 24 and not report['issues'], report['issues'][:2]
    print('PASS 72 views across two renderers and 12 photo pairs.')


if __name__ == '__main__':
    main()
