"""Compare the press van, proof, flywheel and receiver across 14 camera positions."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/presswell'
OUT=ROOT/'views'
WORLD='melbourne'
MODES=court.MODES


def cameras():
    def press(x,z,y=0,target=-6.07):
        return dict(x=x,z=z,y=y,yaw=math.atan2(target-x,-15-z))
    return {
        'wheel':dict(x=-5.872,y=0,z=-17.737,yaw=-.1855626506570044),
        'van':press(-5.5,-19.85,target=-5.5),
        'back':press(-5.5,-11.62),
        'rack':press(-4.769,-17.46,target=-4.769),
        'delivery':press(-2.75,-23.75),
        'west':press(-8.45,-19),
        'east':press(-3.55,-18.15),
        'proof':press(-5.767,-17.16,target=-5.767),
        'north':press(-4.15,-12.7),
        'case':press(-4.769,-12.67,target=-4.769),
        'relay':dict(x=1.55,y=0,z=10.756,yaw=.523599),
        'tower':dict(x=3,y=0,z=17.65,yaw=0),
        'embargo':dict(x=3.108,y=0,z=9.808,yaw=.1701417703601291),
        'type':dict(x=4,y=0,z=18.6,yaw=math.pi)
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
        if name in ('relay','embargo','tower','type'):
            assert not box,key
        elif name in ('wheel','proof','back','van') and stance=='s':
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
