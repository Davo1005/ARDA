"""Verify photographs of the hill crew's radio, straps and dial."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/crestmail'
OUT=ROOT/'views'
WORLD='observatory'
MODES=court.MODES


def cameras():
    def aim(x,z,tx=7.40465,tz=-6.91):
        return dict(x=x,y=0,z=z,yaw=math.atan2(tx-x,tz-z))
    return {
        'dish':dict(x=8.018,y=0,z=-9.245,yaw=.18951954471376595),
        'front':aim(7.96,-9.12,8), 'crest':aim(7.40465,-8.02),
        'west':aim(5.48,-8.43),'east':aim(9.58,-8.36),
        'rear':aim(7.83,-4.36,8,-6.09),'seal':aim(7.40465,-4.85,7.40465,-6.09),
        'dome':aim(5.89,-4.42,7.40465,-6.09),'path':aim(9.25,-4.60,7.40465,-6.09),
        'chart':aim(4.15,-10.25,5.50,-3.65), 'array':dict(x=1.768,y=0,z=11.733,yaw=-2.879793),
        'sensor':dict(x=-.392,y=0,z=12.077,yaw=2.9676733903273416)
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
        if name in ('dish','front','west','east','rear','dome','path','crest','seal') and stance=='s' and zoom=='1':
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
