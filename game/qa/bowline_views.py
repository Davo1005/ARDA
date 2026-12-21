"""Compare all three water sacks, both sleeve faces and control views."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bowline'
OUT=ROOT/'views'
WORLD='cape-town'
MODES=court.MODES


def cameras():
    def aim(x,z,target=-4.373):
        return dict(x=x,y=0,z=z,yaw=math.atan2(target-x,-17-z))
    return {
        'sails':dict(x=-4.839,y=0,z=-19.952,yaw=.18926808984469043),
        'face':aim(-4.373,-19.9),'seam':aim(-4.373,-18.84),
        'left':aim(-6.36,-19.12), 'right':aim(-2.49,-19.12),
        'rear':aim(-4.373,-14.1),'back':aim(-4.373,-15.16),
        'east':aim(-2.15,-15.26),'west':aim(-6.16,-15.26),
        'patch':dict(x=-2.65,y=0,z=-13.8,yaw=-2.666),
        'first':aim(-4.846,-18.43,-4.846),
        'third':aim(-3.9165,-15.57,-3.9165),
        'relay':dict(x=7.746,y=0,z=2.65,yaw=2.268928),
        'dock':dict(x=16.784,y=0,z=-1.392,yaw=-1.403561506867236)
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
        if name in ('relay','dock'):
            assert not box,key
        elif name in ('face','seam','rear','back','sails','patch') and stance=='s' and zoom=='1':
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
