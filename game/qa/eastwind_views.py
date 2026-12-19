"""Record the same east ramp and workshop views on two published servers."""
import argparse
import base64
import io
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from coalclay_check import GEOMETRY
from equipment_comparison import CAPTURE, LOAD, OPEN, write


CAMERAS = """  const poses={
    approach:st[1],kilns:t.machineLog(k,s).alternate,
    return:t.returnCrossing(k,s),
    slope:{x:21.125,y:.7,z:-23,yaw:-Math.PI/2},
    descent:{x:19.55,y:1.4,z:-23,yaw:Math.PI/2},
    display:t.machineLog(k,s)
  };
  if(poses.kilns.name!=='Cold kilns'||poses.approach.x<=poses.slope.x)
    throw Error('Missing eastern approach');
"""
PHOTO = """({pose,zoom}) => {
  const p={...pose,id:'east-camera',crouching:zoom===2,...(zoom===2?pose.closeup:null)};
  view.exploreMagnified=zoom===2;
  view.environmentDetail=1;
  view.depot.lastView=null;
  view.depot.stillReady=false;
  view.render(p,[],p.yaw,4500,false);
  if(view.depot.gl.getError()!==0)throw Error('WebGL capture failed');
  return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def photograph(page, pose, zoom, output):
    data = page.evaluate(PHOTO, dict(pose=pose, zoom=zoom))
    raw = base64.b64decode(data)
    photo = Image.open(io.BytesIO(raw)).convert('RGB')
    assert photo.size == (800, 450) and photo.getcolors(128) is None
    output.write_bytes(raw)
    return photo


TAGS = "const tags=['honey','ivory','fault','ice'];"
SELECT = """
    if(!m.id.startsWith('eastwind-'))return m;
    const names={eastwindHoney:'honey',eastwindIvory:'ivory',eastwindIce:'ice',eastwindFault:'fault'};
    const faces=m.faces.map(f=>({...f,material:names[f.material]?'mask'+names[f.material]:f.material}));
"""
MARKS = """
  const shapes=s.meshes.filter(m=>m.id.startsWith('eastwind-')).map(m=>({
    id:m.id,triangles:m.faces.reduce((total,f)=>total+f.indices.length-2,0)
  }));
"""


def check_colours(browser, url, revision):
    """Project the painted faces through both renderers at each quality setting."""
    page = browser.new_page()
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(OPEN)
    info = page.evaluate(LOAD.replace('/* CAMERAS */', CAMERAS).replace('/* GEOMETRY */', MARKS),
                         dict(world='gyumri', weather='snow'))
    assert info['revision'] == revision
    assert {m['id'] for m in info['shapes']} == {'eastwind-path', 'eastwind-feeder'}
    capture = CAPTURE.replace('/* TAGS */', TAGS).replace('/* SELECT */', SELECT)
    poses = {k: info['poses'][k] for k in ('approach', 'kilns', 'return')}
    counts = {}
    for mode in ('webgl', 'canvas'):
        result = page.evaluate(capture, dict(world='gyumri', poses=poses, canvas=mode == 'canvas', updated=True))
        counts[mode] = result['features']
        assert len(counts[mode]) == 18
        for row in counts[mode]:
            colours = ('honey', 'ivory') if row['name'] == 'approach' else ('ice', 'fault')
            assert all(row[c] > 0 for c in colours), (mode, row)
    page.close()
    return dict(meshes=info['shapes'], colours=counts)


def compare(before_url, after_url, output):
    output.mkdir(parents=True, exist_ok=True)
    setup = LOAD.replace('/* CAMERAS */', CAMERAS).replace('/* GEOMETRY */', GEOMETRY)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page(), browser.new_page()]
        builds = []
        for page, url in zip(pages, (before_url, after_url)):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            builds.append(page.evaluate(setup, dict(world='gyumri', weather='snow')))
        old, new = builds
        assert old['revision'] != new['revision']
        for key in ('blocks', 'surfaces', 'cover'):
            assert old[key] == new[key], key
        report = []
        for tag, pose in new['poses'].items():
            assert all(old['poses'][tag][k] == pose[k] for k in ('x', 'y', 'z', 'yaw'))
            for zoom in (1, 2):
                files = [f'{edition}-{tag}-{zoom}.png' for edition in ('kilnthread', 'eastwind')]
                a, b = [photograph(page, pose, zoom, output / file) for page, file in zip(pages, files)]
                difference = ImageChops.difference(a, b)
                bounds = difference.getbbox()
                r, g, blue = difference.split()
                any_channel = ImageChops.lighter(ImageChops.lighter(r, g), blue)
                changed = a.width * a.height - any_channel.histogram()[0]
                print(tag, zoom, changed, bounds)
                report.append(dict(camera=tag, zoom=zoom, files=files, changed=changed, bounds=bounds))
        marks = check_colours(browser, after_url, new['revision'])
        write(output/'east-views.json', dict(before=old['revision'], after=new['revision'], marks=marks,
              cameras=new['poses'], previous=old['poses'], photos=report, browser=browser.version))
        assert all(r['changed'] for r in report if r['camera'] in ('approach', 'kilns'))
        assert all(not r['changed'] for r in report if r['camera'] == 'display')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
