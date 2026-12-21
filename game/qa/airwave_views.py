"""Paired court views from the north yard and the bindery. Run verify offline."""
import argparse
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from reedwax_detail import SNAP
from reedwax_wax import LOAD_800, OPEN

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/airwave'
OUT=ROOT/'views'
WORLD='cinder-library'
MODES={'webgl':(800,450),'smooth':(360,204),'narrow':(360,204),'canvas':(640,360)}
NORTH=('leaf','rack','stairs','wall','entry','far')


def cameras():
    def aim(x,z,tx=4.818,tz=26.69):
        return dict(x=x,y=0,z=z,yaw=math.atan2(tx-x,tz-z))
    return {
        'leaf':aim(4.818,28.06), 'rack':aim(4.1,29.02,4.1),
        'stairs':aim(2.08,28.14), 'wall':aim(6.6,27.98),
        'entry':aim(1.81,27.38), 'far':aim(2.96,30.9),
        'back':aim(4.1,24.35,4.1,26.6),'pair':aim(-.6,22.55,-.6,24.8),
        'vat':aim(4.4,20.59,4.4,22.2), 'door':aim(8.8,20,4.4,22.2)
    }


def render(browser,url,stage):
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD_800,WORLD)
    photos={}
    for mode,(w,h) in MODES.items():
        for name,pose in cameras().items():
            for crouch in (False,True):
                for zoom in (1,2):
                    actor=dict(pose,id='binder',crouching=crouch)
                    key=f"{mode}-{name}-{'c' if crouch else 's'}-{zoom}"
                    result=b64decode(page.evaluate(SNAP,dict(actor=actor,zoom=zoom,mode=mode,w=w,h=h)))
                    frame=Image.open(BytesIO(result)).convert('RGB')
                    path=OUT/(stage+'-'+key+'.webp')
                    frame.save(path,lossless=True,method=3)
                    with Image.open(path) as saved:
                        assert frame.size==(w,h) and saved.convert('RGB').tobytes()==frame.tobytes()
                    photos[key]=sha256(path.read_bytes()).hexdigest()
        print(stage,mode,len(photos),flush=True)
    page.close()
    assert not errors,errors
    return dict(revision=revision,photos=photos)


def compare(data):
    atlas=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]
    assert data['poses']==cameras()
    for tag in ('before','after'):
        assert data[tag]['revision']==atlas[tag]
        assert len(data[tag]['photos'])==160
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
        if name not in NORTH:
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
        OUT.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={stage:render(browser,getattr(args,stage),stage) for stage in ('before','after')}
        data['poses']=cameras()
        data['changes']=compare(data)
        path.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    report=json.loads(path.read_bytes())
    assert compare(report)==report['changes']
    for view in cameras():
        print(view,sum(bool(v['pixels'])for k,v in report['changes'].items() if k.split('-')[1]==view))
