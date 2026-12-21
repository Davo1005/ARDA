"""Check the running line at both landings, in travel and at handover."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/slingpost'
OUT=ROOT/'views'
WORLD='lisbon'
MODES=court.MODES


def cameras():
    def load(level,stage=None,x=21.75,y=4.45,z=-30,yaw=-.76093):
        return dict(x=x,y=y,z=z,yaw=yaw,clinicLoad=dict(stage=stage or ('low','half','top')[level],level=level))
    def sight(x,z):
        return load(1,x=x,z=z,yaw=math.atan2(9.77-x,-12.762-z))
    return {
        'low':load(0),
        'pull':load(.5,'half'),
        'half':load(1),
        'raise':load(1.5,'top'),
        'top':load(2),
        'sent':load(2,'delivered'),
        'aim':sight(21.75,-30),
        'left':sight(18,-30),
        'right':sight(23.4,-30),
        'sky':load(2,x=20,z=-27,yaw=math.atan2(9.77-20,-12.762+27)),
        'ground':load(0,x=21.75,y=0,z=-30),
        'idle':dict(x=21.75,y=4.45,z=-30,yaw=-.76093),
        'pack':dict(x=-5.481,y=0,z=-26.231,yaw=-.558515849856735),
        'steps':dict(x=-7.237,y=0,z=-25.591,yaw=.1894820727138563)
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
        if name in ('idle','pack','steps'):
            assert not box,key
        elif name in ('low','pull','half','raise','top','sent') and stance=='c' and zoom=='1':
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
