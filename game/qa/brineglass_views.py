"""Verify photographs of the water tug gauge, pilot markers and reserve."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/brineglass'
OUT=ROOT/'views'
WORLD='harbor'
MODES=court.MODES


def cameras():
    def aim(x,z,tx=-4.0607,tz=-5.457):
        return dict(x=x,y=0,z=z,yaw=math.atan2(tx-x,tz-z))
    return {
        'tug':dict(x=-3.529,y=0,z=-7.99,yaw=.18952093661032016),
        'front':aim(-3.5,-7.86,-3.5), 'dial':aim(-4.0607,-6.68),
        'west':aim(-5.97,-7.32), 'east':aim(-1.63,-7.08),
        'rear':aim(-3.5,-3.10,-3.5,-4.543), 'drop':aim(-4.0607,-3.41,-4.0607,-4.543),
        'pier':aim(-6.15,-3.18,-4.0607,-4.543), 'ramp':aim(-1.77,-2.96,-4.0607,-4.543),
        'point':dict(x=-.403,y=0,z=-.577,yaw=-2.530727),
        'locker':aim(-6.988,-5.662,-4.7,-2),
        'bank':dict(x=-4.274,y=0,z=6.463,yaw=2.9698746746266798)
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
        if name in ('tug','front','west','east','rear','pier','ramp','dial','drop','point') and stance=='s' and zoom=='1':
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
