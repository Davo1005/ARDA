"""Compare the radio from either side, the lamp window and machine lens."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/shutter'
OUT=ROOT/'views'
WORLD='kestrel-cableway'
MODES=court.MODES


def cameras():
    def aim(x,z):
        return dict(x=x,y=0,z=z,yaw=math.atan2(-7-x,-16.18-z))
    return {
        'radio':dict(x=-10.328,y=0,z=-17.177,yaw=1.7601602201932258),
        'face':aim(-9.85,-16.18),'badge':aim(-9.04,-16.18),
        'left':aim(-10.3,-18.24),'right':aim(-10.3,-14.052),
        'rear':aim(-4.15,-16.18),'back':aim(-4.96,-16.18),
        'south':aim(-3.95,-18.29),'north':aim(-3.95,-14.14),
        'field':dict(x=-2.75,y=0,z=-18.139,yaw=-1.308997),
        'watch':dict(x=7,y=6.1,z=-30.5,yaw=.708),
        'lens':dict(x=15.322,y=0,z=9.202,yaw=1.4018369562621098)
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
        if name in ('watch','lens'):
            assert not box,key
        elif name in ('face','badge','rear','back','radio','field') and stance=='s' and zoom=='1':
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
