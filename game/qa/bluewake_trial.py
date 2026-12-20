"""Compare narrow south ties from each side of the clinic on the pre-change player."""
from argparse import ArgumentParser
from hashlib import sha256
from math import atan2
from pathlib import Path
from urllib.request import urlopen
import base64
import io
import json

from PIL import Image
from playwright.sync_api import sync_playwright
from northreed_return import W, H, OPEN, LOAD, DRAW, WORLD, SHAPES, measure, pose


def south(t):
    x,z=round(6.55-.01*(t-30),3),round(-22.65+.035*(t-30),3)
    return dict(x=x,z=z,y=0,zoom=1,yaw=atan2(6.55-x,-20.1-z))


paths={'south':[south(i) for i in range(61)],'north':[pose(i) for i in range(61)]}


def capture(browser,url,faces,code=None):
    page=browser.new_page(viewport=dict(width=W,height=H))
    if code:
        page.route('**/fanlight.js*',lambda route:route.fulfill(body=code,content_type='text/javascript'))
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','360px;height:204px')
    revision=page.evaluate(load,WORLD)
    assert page.evaluate(SHAPES)['faces']==faces
    frames={}
    for mode in ('canvas','webgl'):
        for side,cameras in paths.items():
            photos=frames[side+'-'+mode]=[]
            for camera in cameras:
                raw=page.evaluate(DRAW,dict(p=camera,mode=mode))
                frame=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
                assert frame.size==(W,H)
                photos.append(frame)
    page.close()
    assert not errors,errors
    return revision,frames


def compare(left,right):
    result={}
    for key in left:
        rows=[measure(a,b) for a,b in zip(left[key],right[key],strict=True)]
        n=[r['strong'] for r in rows]
        result[key]=dict(counts=n,minimum=min(n),median=sorted(n)[30],missing=n.count(0),
                         underFive=sum(v<5 for v in n),total=sum(n))
        print(key, min(n),sorted(n)[30],n.count(0),sum(v<5 for v in n),sum(n),flush=True)
    return result


def test(before,output):
    src=urlopen(before.rstrip('/')+'/assets/worlds/lisbon/fanlight.js').read()
    assert src.count(b'  return frame;')==1 and src.count(b'.408,.008,.006);')==2
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        rev,original=capture(browser,before,292)
        result=dict(revision=rev,original=sha256(src).hexdigest(),cameras=paths,variants={})
        for height in (5,6,8,10,12,14):
            print('mm',height,flush=True)
            line=f'  box(frame,blue,x,1.212,z-.21,.408,.{height:03d},.006);\n'
            code=src.replace(b'  return frame;',line.encode()+b'  return frame;')
            base,variant=capture(browser,before,298,code)
            assert rev==base
            result['variants'][height]=dict(source=sha256(code).hexdigest(),paths=compare(original,variant))
            output.write_bytes((json.dumps(result,separators=(',',':'))+'\n').encode())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('before')
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    test(args.before,args.output)
