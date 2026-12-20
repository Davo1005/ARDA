"""Follow a collision-free approach to the return lamp in the shipped renderers."""
import argparse
import base64
import hashlib
import io
import json
from math import atan2
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from bluewire_views import WORLD, OPEN, LOAD, DRAW, SHAPES

W,H=360,204
# Sixty equal spatial intervals around the existing return witness.
def pose(t):
    x,z=round(7.62-.02*(t-30),3),round(-17.8-.04*(t-30),3)
    return dict(x=x,z=z,y=0,zoom=1,yaw=atan2(6.55-x,-20.1-z))


def capture(browser,origin,faces):
    page=browser.new_page(viewport=dict(width=W,height=H))
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(origin.rstrip('/')+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','360px;height:204px')
    revision=page.evaluate(load,WORLD)
    assert page.evaluate(SHAPES)['faces']==faces
    frames={}
    for mode in ('webgl','canvas'):
        frames[mode]=[]
        for t in range(61):
            data=base64.b64decode(page.evaluate(DRAW,dict(p=pose(t),mode=mode)))
            frame=Image.open(io.BytesIO(data)).convert('RGB')
            assert frame.size==(W,H)
            frames[mode].append(frame)
        print(mode,revision[:12],flush=True)
    page.close()
    assert not errors,errors
    return revision,frames


def measure(a,b):
    delta=ImageChops.difference(a,b)
    red,green,blue=delta.split()
    power=ImageChops.lighter(ImageChops.lighter(red,green),blue)
    hist=power.histogram()
    box=power.getbbox()
    columns=[]
    if box:
        for x in range(box[0],box[2]):
            if power.crop((x,box[1],x+1,box[3])).getextrema()[1]>16:
                columns.append(x)
    gap=max((r-l-1 for l,r in zip(columns,columns[1:])),default=0)
    return dict(box=box,pixels=sum(hist[1:]),strong=sum(hist[17:]),columns=len(columns),
                gap=gap,peak=power.getextrema()[1])


def sheet(folder,name,frames):
    image=Image.new('RGB',(W*8,H*8))
    for i,frame in enumerate(frames):
        image.paste(frame,(i%8*W,i//8*H))
    filename=folder/(name+'.webp')
    image.save(filename,lossless=True,method=1)
    assert Image.open(filename).convert('RGB').tobytes()==image.tobytes()
    return hashlib.sha256(filename.read_bytes()).hexdigest()


def run(url1,url2,folder):
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        rev1,a=capture(browser,url1,286)
        rev2,b=capture(browser,url2,292)
    assert rev1!=rev2
    ledger=dict(before=rev1,after=rev2,cameras=[pose(t) for t in range(61)],modes={},files={})
    for mode in a:
        for label,frames in [('before',a[mode]),('after',b[mode])]:
            name=mode+'-'+label
            ledger['files'][name+'.webp']=sheet(folder,name,frames)
        rows=[measure(i,j) for i,j in zip(a[mode],b[mode])]
        counts=[s['strong'] for s in rows]
        ledger['modes'][mode]=dict(samples=rows,zero=[t for t,x in enumerate(counts) if x==0],
            minimum=min(counts),maximum=max(counts),median=sorted(counts)[30],
            longestGap=max(x['gap'] for x in rows),continuous=sum(x['gap']==0 and x['columns']>1 for x in rows))
        print(mode,counts,rows[30],flush=True)
    text=json.dumps(ledger,ensure_ascii=False,separators=(',',':'))
    (folder/'frames.js').write_bytes(('const approach = '+text+';\n').encode())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
