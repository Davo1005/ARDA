"""Verify photographs of the wax seals, the water point and the gate fault."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waxmark'
OUT=ROOT/'views'
WORLD='tideglass-works'
MODES=court.MODES


def cameras():
    def aim(x,z,tx=-.57,tz=-13):
        return dict(x=x,y=0,z=z,yaw=math.atan2(tx-x,tz-z))
    return {
        'half':dict(x=-1.221,y=0,z=-16.082,yaw=.18941979591060343),
        'front':aim(-1.5,-16,-1.5),
        'seals':aim(-.57,-14.75,-.57,-13.465),
        'west':aim(-3.42,-15.74), 'east':aim(1.59,-15.35),
        'rear':aim(-1.5,-10.86,-1.5), 'back':aim(-.57,-11.23,-.57,-12.535),
        'gate':aim(-2.61,-10.89), 'wall':aim(1.28,-10.82),
        'lane':aim(-1.5,-18),
        'water':dict(x=-5.637,y=0,z=-9.529,yaw=2.268928),
        'fault':dict(x=18.445,y=0,z=-4.274,yaw=1.4024808509713491)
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
        if name=='fault':
            assert not box,key
        elif name=='water' and zoom=='1':
            # At this distance 360px can blend the bevel below the strong threshold.
            assert changes[key]['pixels']>0,key
        elif stance=='s' or name=='water':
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
