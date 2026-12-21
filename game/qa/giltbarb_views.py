"""Compare the real jar, the cart seal and the AI copy from 14 cameras."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/giltbarb'
OUT=ROOT/'views'
WORLD='marrakesh'
MODES=court.MODES


def cameras():
    def face(x,z,y=-.76):
        return dict(x=x,y=y,z=z,yaw=math.atan2(8.233-x,-18.93-z))
    return {
        'original':face(8.233,-16.7),
        'ground':face(8.233,-16.7,0),
        'west':face(6.75,-16.45),
        'east':face(9.6,-16.45),
        'flank':face(10.4,-17.35),
        'side':face(6.2,-17.35),
        'jars':dict(x=7.4,y=0,z=-14.25,yaw=math.pi),
        'far':face(7.4,-12.4,0),
        'close':face(8.233,-17.35),
        'seal':dict(x=-10.323,y=0,z=-22.443,yaw=.18924870950767675),
        'cloth':dict(x=9.755,y=0,z=-22.97,yaw=-.5583608510581101),
        'lens':dict(x=-8.64,y=4.55,z=-27.54,yaw=.659),
        'meter':dict(x=.202,y=0,z=20.793,yaw=2.976613146561968),
        'copy':dict(x=1,y=0,z=18.6,yaw=math.pi)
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
        if name in ('seal','cloth','lens','meter','copy'):
            assert not box,key
        elif name in ('original','west','east') and stance=='s':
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
