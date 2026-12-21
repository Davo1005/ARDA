"""Check tank faces, pressure needles and two relay views."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/plimsoll'
OUT=ROOT/'views'
WORLD='cloudbell-conservatory'
MODES=court.MODES


def cameras():
    def aim(x,z):
        return dict(x=x,y=0,z=z,yaw=math.atan2(-19.5-x,-7.184-z))
    return {
        'dome':dict(x=-22.114,y=0,z=-6.763,yaw=1.7602471286952182),
        'face':aim(-22.3,-7.184), 'cork':aim(-21.68,-7.184),
        'left':aim(-22.53,-9.144), 'right':aim(-22.53,-5.224),
        'rear':aim(-16.7,-7.184), 'back':aim(-17.32,-7.184),
        'south':aim(-16.79,-9.266), 'north':aim(-16.79,-5.132),
        'relay':dict(x=22.48,y=0,z=1.875,yaw=-2.094395),
        'gauges':dict(x=20.05,y=0,z=4.875,yaw=-1.5),
        'spike':dict(x=22.446,y=0,z=-1.845,yaw=-1.4015848952846486)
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
        if name=='spike':
            assert not box,key
        elif name not in ('relay','gauges') and stance=='s' and zoom=='1':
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
