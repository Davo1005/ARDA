"""Compare alternate heights in a private replay of the narrow return."""
from argparse import ArgumentParser
import base64
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright
from northreed_return import W, H, OPEN, LOAD, DRAW, WORLD, pose, measure


def trial(browser,url,code):
    page=browser.new_page(viewport=dict(width=W,height=H))
    page.route('**/fanlight.js*',lambda route:route.fulfill(body=code,content_type='text/javascript'))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','360px;height:204px'),WORLD)
    images=[]
    for t in range(61):
        raw=page.evaluate(DRAW,dict(p=pose(t),mode='canvas'))
        images.append(Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB'))
    page.close()
    return rev,images


def test(url,folder):
    source=urlopen(url.rstrip('/')+'/assets/worlds/lisbon/fanlight.js').read().decode()
    assert source.count('.408,.004,.006)')==1
    ref=Image.open(folder/'canvas-before.webp').convert('RGB')
    base=[]
    for t in range(61):
        x,y=t%8*W,t//8*H
        base.append(ref.crop((x,y,x+W,y+H)))
    ledger=json.loads((folder/'frames.js').read_text().split(' = ')[1].split(';')[0])
    results={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for height,depth in ((4,4),(4,12),(6,6),(8,6),(10,6),(12,6)):
            text=source.replace('.408,.004,.006)',f'.408,{height/1000},{depth/1000})')
            rev,images=trial(browser,url,text)
            assert rev==ledger['after']
            counts=[measure(x,y)['strong'] for x,y in zip(base,images)]
            results[f'{height}x{depth}']=dict(counts=counts,minimum=min(counts),median=sorted(counts)[30],
                                          underFive=sum(n<5 for n in counts),missing=[i for i,n in enumerate(counts) if n==0])
            print(height,depth,min(counts),sorted(counts)[30],results[f'{height}x{depth}']['missing'],flush=True)
    summary=dict(revision=rev,source=sha256(source.encode()).hexdigest(),renderer='canvas',variants=results)
    (folder/'trials.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('candidate')
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    test(args.candidate,args.folder)
