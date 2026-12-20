"""Photograph both rooftop districts and replay the mail route on each build."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from goldfold_views import cameras
import quilltip_views as wall
import quilltip_tour as tour

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/nightpost'
OUT = ROOT/'views'
LOCALES = ('lanterns','drones','west','east','gate','return','shelter','south','soba','lantern')


def positions():
    poses = cameras()
    for name,x in [('west',46.9),('east',50.6)]:
        poses[name] = dict(poses['shelter'],x=x)
    # Step 36 cm back within the passage to see the ends of the frieze.
    poses['lanterns']=dict(poses['west'],z=-11.72)
    poses['drones']=dict(poses['east'],z=-11.72)
    return poses


def compare(data):
    atlas = json.loads((ROOT/'atlas.json').read_bytes())['sectors']['tokyo']
    previous = json.loads((ROOT.parent/'quilltip/views/comparison.json').read_bytes())['after']
    for side in ('before','after'):
        assert data[side]['revision']==atlas[side]
        assert len(data[side]['photos'])==160
    # A fresh baseline must reproduce all 96 earlier views.
    assert all(data['before']['photos'][k]==v for k,v in previous['photos'].items())
    changes = {}
    for key in data['before']['photos']:
        mode,area,stance,zoom = key.split('-')
        pixels = []
        for side in ('before','after'):
            path = OUT/(side+'-'+key+'.webp')
            assert sha256(path.read_bytes()).hexdigest()==data[side]['photos'][key]
            with Image.open(path) as shot:
                assert shot.size==wall.MODES[mode]
                pixels.append(shot.convert('RGB'))
        diff = ImageChops.difference(*pixels)
        r,g,b = diff.split()
        histogram = ImageChops.lighter(b,ImageChops.lighter(r,g)).histogram()
        box = diff.getbbox()
        changes[key] = dict(box=list(box) if box else [],pixels=sum(histogram[1:]),strong=sum(histogram[32:]))
        if area in ('soba','lantern'):
            assert not box,key
        if area in ('west','east','lanterns','drones','gate','return') and zoom=='1':
            assert changes[key]['strong']>0,key
    return changes


def capture(before,after):
    OUT.mkdir(parents=True,exist_ok=True)
    wall.OUT,wall.VIEWS,wall.cameras = OUT,LOCALES,positions
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data = {stage:wall.render(browser,url,stage) for stage,url in [('before',before),('after',after)]}
    data['changes'] = compare(data)
    (OUT/'comparison.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('views','tour','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    tour.OUT=ROOT/'story'
    if args.task=='views':
        capture(args.before,args.after)
    if args.task=='tour':
        tour.OUT.mkdir(exist_ok=True)
        tour.seal(Path(args.before),Path(args.after))
    if args.task!='views':
        tour.verify()
    if args.task!='tour':
        report=json.loads((OUT/'comparison.json').read_bytes())
        assert compare(report)==report['changes']
        for area in LOCALES:
            print(area,sum(bool(v['pixels']) for k,v in report['changes'].items() if k.split('-')[1]==area))
