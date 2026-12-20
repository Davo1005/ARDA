"""Photograph the complete wall in opposing directions and check the two shop controls."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldfold_views import cameras
from reedwax_detail import SNAP
from quilltip_cut import ROOT, OPEN, LOAD_800

VIEWS=('shelter','gate','return','south','soba','lantern')
MODES={'webgl':(800,450),'narrow':(360,204),'smooth':(360,204),'canvas':(640,360)}
OUT=ROOT/'views'


def render(browser,url,stage):
    page=browser.new_page()
    photos,errors={},[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD_800,'tokyo')
    for mode,(w,h) in MODES.items():
        for k in VIEWS:
            for low in (False,True):
                for zoom in (1,2):
                    key=f"{mode}-{k}-{'c' if low else 's'}-{zoom}"
                    actor={p:cameras()[k][p] for p in ('x','y','z','yaw')}
                    actor.update(id='market',crouching=low)
                    raw=page.evaluate(SNAP,dict(actor=actor,zoom=zoom,mode=mode,w=w,h=h))
                    image=Image.open(BytesIO(b64decode(raw))).convert('RGB')
                    path=OUT/(stage+'-'+key+'.webp')
                    image.save(path,lossless=True,method=3)
                    assert image.size==(w,h) and image.tobytes()==Image.open(path).convert('RGB').tobytes()
                    photos[key]=sha256(path.read_bytes()).hexdigest()
        print(stage,mode,len(photos),flush=True)
    page.close()
    assert not errors,errors
    return dict(revision=revision,photos=photos)


def delta(data):
    changes={}
    assert len(data['before']['photos'])==len(data['after']['photos'])==96
    for key in data['before']['photos']:
        images=[]
        for stage in ('before','after'):
            path=OUT/(stage+'-'+key+'.webp')
            assert sha256(path.read_bytes()).hexdigest()==data[stage]['photos'][key]
            images.append(Image.open(path).convert('RGB'))
        diff=ImageChops.difference(*images)
        r,g,b=diff.split()
        hist=ImageChops.lighter(b,ImageChops.lighter(r,g)).histogram()
        changes[key]=dict(box=diff.getbbox(),pixels=sum(hist[1:]),strong=sum(hist[32:]))
        if key.split('-')[1] in ('soba','lantern'):
            assert not changes[key]['pixels'],key
    return changes


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/'comparison.json'
    if args.before:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={k:render(browser,url,k)for k,url in [('before',args.before),('after',args.after)]}
        data['changes']=delta(data)
        path.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    data=json.loads(path.read_bytes())
    assert data['changes']==json.loads(json.dumps(delta(data)))
    for k in VIEWS:
        print(k,sum(bool(v['pixels']) for name,v in data['changes'].items() if name.split('-')[1]==k))
