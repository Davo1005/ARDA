"""Verify photographs of the survey van, the scanner and the route chart."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/rivetmark'
OUT=ROOT/'views'
WORLD='opal-viaduct'
MODES=court.MODES


def cameras():
    def aim(x,z,tx=-9.3045,tz=-13):
        return dict(x=x,y=0,z=z,yaw=math.atan2(tx-x,tz-z))
    return {
        'broken':dict(x=-9.916,y=0,z=-16.105,yaw=.19696249782961547),
        'van':dict(x=-8.861,y=0,z=-17.25,yaw=-.261799),
        'washer':aim(-9.3045,-15.1),
        'west':aim(-12.27,-16.07), 'east':aim(-7.56,-16.25),
        'rear':aim(-10,-10,-10), 'back':aim(-9.3045,-10.86),
        'gate':aim(-12.53,-10.6), 'wall':aim(-7.53,-10.12),
        'door':aim(-9.919,-15.4,-9.919),
        'survey':dict(x=-1.701,y=0,z=8.702,yaw=1.4026480721125345),
        'chart':aim(4.602,-17.4,4.602,-14.27)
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
        if name in ('survey','chart'):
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
