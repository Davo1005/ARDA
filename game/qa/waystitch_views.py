"""Paired views of Frostwheel’s rescue mural, both approaches and the market."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import airwave_views as court

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waystitch'
OUT=ROOT/'views'
WORLD='montreal'
MODES=court.MODES


def cameras():
    def at(x,z,y,tx=21.5,tz=-8.98):
        return dict(x=x,z=z,y=y,yaw=math.atan2(tx-x,tz-z))
    return {
        'mural':at(21.5,-2.16,1.17),
        'arrow':at(19.558,-4.15,.89,19.558),
        'buttons':at(23.27,-4.15,.89,23.27),
        'iris':at(22.1,-3.62,1.4,22.1),
        'blanket':at(21.5,-3.17,.84),
        'bakery':dict(x=22.92,z=6.43,y=1.17,yaw=-3.0498),
        'street':dict(x=22.92,z=6.43,y=0,yaw=-3.0498),
        'west':at(16.84,-1.44,1.1),
        'east':at(25.47,-2.86,1.1),
        'rear':dict(x=22.81,z=-1.13,y=1.35,yaw=3.063),
        'die':dict(x=25.47,z=-6.86,y=.49,yaw=-1.245310464),
        'wheel':dict(x=11.65,z=-14.23,y=1.69,yaw=0),
        'chest':dict(x=-6.918,z=-13.779,y=0,yaw=-1.7602161227055),
        'press':dict(x=7.226,z=16.555,y=0,yaw=2.9732771777662457)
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
        if name in ('wheel','chest','press'):
            assert not box,key
        elif name in ('mural','arrow','iris','bakery') and stance=='s':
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
