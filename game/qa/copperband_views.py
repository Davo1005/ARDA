"""Verify photographs of the field radio, the charge bank and the missing record."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/copperband'
OUT=ROOT/'views'
WORLD='salt-archive'
MODES=court.MODES


def cameras():
    def aim(x,z,tx=14.915,tz=-13):
        return dict(x=x,y=0,z=z,yaw=math.atan2(tx-x,tz-z))
    return {
        'peaks':dict(x=14.661,y=0,z=-15.86,yaw=.18937976612547341),
        'front':aim(14.5,-16,14.5),
        'dials':aim(14.915,-14.75,14.915,-13.48),
        'west':aim(12.6,-15.44), 'east':aim(17.2,-15.44),
        'rear':aim(14.5,-10,14.5), 'back':aim(14.915,-11.31,14.915,-12.52),
        'gate':aim(12.9,-10.72), 'wall':aim(16.91,-10.68),
        'lane':aim(14.5,-18),
        'bank':dict(x=17.15,y=0,z=9.246,yaw=-.698132),
        'record':dict(x=13.108,y=0,z=18.192,yaw=2.9714508832296644)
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
        if name=='bank' or (name=='record' and stance=='c'):
            assert not box,key
        elif name=='record':
            # The knobs also project just beyond the cabinet at standing height.
            assert changes[key]['pixels']<=60,key
            if mode=='webgl':
                assert changes[key]['strong']>0,key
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
