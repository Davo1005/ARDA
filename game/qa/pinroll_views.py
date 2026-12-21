"""Paired views of the five radio pins, crank, speaker bank and both approaches."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/pinroll'
OUT=ROOT/'views'
WORLD='rio-de-janeiro'
MODES=court.MODES


def cameras():
    def at(x,z,y=-.5,tx=-3.896):
        return dict(x=x,z=z,y=y,yaw=math.atan2(tx-x,-6-z))
    return {
        'drum':at(-3.896,-8.706),
        'reverse':at(-3.896,-3.294),
        'wide':at(-3.896,-8.706,0),
        'rear':at(-3.896,-3.294,0),
        'crew':dict(x=-4.737,z=-8.706,y=0,yaw=.18932582055710254),
        'right':at(-3.11,-8.706),
        'left':at(-4.64,-8.706),
        'corner':at(-3.28,-3.26),
        'side':at(-4.61,-3.3),
        'lane':dict(x=-7,z=-13.5,y=0,yaw=.22),
        'bank':dict(x=2.13,z=24.608,y=0,yaw=-2.5829933382462307),
        'comb':dict(x=6,z=4.4,y=-.53,yaw=0),
        'strip':dict(x=-.125,z=16.75,y=0,yaw=0),
        'loop':dict(x=6,z=2.381,y=0,yaw=0)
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
        if name in ('bank','comb','strip','loop'):
            assert not box,key
        elif name in ('drum','reverse','wide','rear') and stance=='s':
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
