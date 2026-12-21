"""Compare the three quills and their hinge on both sides of the Coalclay van."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quillmark'
OUT=ROOT/'views'
WORLD='gyumri'
MODES=court.MODES


def cameras():
    def toward(x,z):
        return dict(x=x,y=0,z=z,yaw=math.atan2(-22-x,-21.509-z))
    return {
        'jar':dict(x=-24.982,y=0,z=-22.459,yaw=1.385725715038274),
        'van':dict(x=-25.33,y=0,z=-19.032,yaw=2.443461),
        'face':toward(-25.35,-21.509),
        'stamp':toward(-24.38,-21.509),
        'west':toward(-25.32,-23.78),
        'wheel':toward(-24.32,-20.65),
        'rear':dict(x=-19.83,y=0,z=-21.64,yaw=-math.pi/2),
        'back':toward(-20.05,-21.509),
        'east':toward(-19.74,-23.47),
        'south':toward(-19.97,-20.35),
        'corner':toward(-19.53,-19.63),
        'gate':toward(-24.92,-18.54),
        'power':dict(x=12.726,y=0,z=7.922,yaw=.16748561813594715),
        'bank':dict(x=16.091,y=0,z=8.353,yaw=math.atan2(13.5-16.091,12.5-8.353))
    }


def compare(data):
    atlas=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]
    assert data['poses']==cameras()
    for tag in ('before','after'):
        assert data[tag]['revision']==atlas[tag]
        assert len(data[tag]['photos'])==len(cameras())*16
    changes={}
    for key in data['before']['photos']:
        mode,name,stance,zoom=key.split('-')
        pair=[]
        for tag in ('before','after'):
            path=OUT/(tag+'-'+key+'.webp')
            assert sha256(path.read_bytes()).hexdigest()==data[tag]['photos'][key]
            with Image.open(path) as frame:
                assert frame.size==MODES[mode]
                pair.append(frame.convert('RGB'))
        delta=ImageChops.difference(*pair)
        r,g,b=delta.split()
        hist=ImageChops.lighter(b,ImageChops.lighter(r,g)).histogram()
        box=delta.getbbox()
        changes[key]=dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),box=list(box) if box else [])
        if name in ('power','bank'):
            assert not box,key
        elif name in ('jar','face','van','stamp','rear','back') and stance=='c' and zoom=='1':
            assert changes[key]['strong']>0,key
    return changes


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    path=OUT/'comparison.json'
    if args.action=='capture':
        court.WORLD=WORLD
        court.cameras=cameras
        court.OUT=OUT
        OUT.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={stage:court.render(browser,getattr(args,stage),stage) for stage in ('before','after')}
        data['poses']=cameras()
        data['changes']=compare(data)
        path.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    report=json.loads(path.read_bytes())
    assert compare(report)==report['changes']
    for view in cameras():
        print(view,sum(bool(v['pixels'])for k,v in report['changes'].items() if k.split('-')[1]==view))
