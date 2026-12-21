"""Verify photographs of the fired labels, the charge bank and the nursery feed."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/potsherd'
OUT=ROOT/'views'
WORLD='reedline-conservatory'
MODES=court.MODES


def cameras():
    def aim(x,z,tx=-19.376,tz=-9):
        return dict(x=x,y=0,z=z,yaw=math.atan2(tx-x,tz-z))
    return {
        'reeds':dict(x=-19.737,y=0,z=-11.706,yaw=.1893258205571017),
        'front':aim(-20,-12,-20),
        'stamp':aim(-19.376,-10.85),
        'west':aim(-21.6,-11.83), 'east':aim(-17.42,-11.7),
        'rear':aim(-20,-6.2,-20), 'back':aim(-19.376,-7.12),
        'gate':aim(-21.8,-6.5), 'wall':aim(-17.65,-6.37),
        'light':dict(x=-20,y=0,z=-2.4,yaw=math.pi),
        'bank':dict(x=-6.875,y=0,z=22.98,yaw=2.617994),
        'feed':dict(x=-4.845,y=0,z=23.038,yaw=2.975414143565267)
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
        if name in ('bank','feed'):
            assert not box,key
        elif stance=='s' and zoom=='1':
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
