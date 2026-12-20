"""Inspect every changed alpha sample. Hold the rail fixed and omit only floor paint."""
from quillbend_checks_masks import BODY, OPEN, SETUP_INK, sync_playwright, write
from pathlib import Path
from sys import argv
import base64,io,json
from PIL import Image, ImageChops
import numpy as np

def inspect(old,new,root):
    a,b = [json.loads((root/f'{s}-masks.json').read_bytes())['results'] for s in ['before','after']]
    keys=[k for k in a if a[k]!=b[k]]
    draw=BODY.replace('for(clearDepth of [false,true])','for(clearDepth of [false])').replace(
         'let count=0;', "sample.png=canvas.toDataURL(); let count=0;")
    def pixels(s):
        return Image.open(io.BytesIO(base64.b64decode(s['png'].split(',')[1]))).getchannel('A')
    rows=[]
    crops={}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        pages=[]
        for url in (old,new,new):
            page=chrome.new_page()
            page.goto(url.rstrip('/')+'/health')
            if len(pages)==2:
                source=page.request.get(url.rstrip('/')+'/assets/worlds/melbourne/quillbend.js').text()
                assert source.count('quill(tile,s<0);')==1
                page.route('**/assets/worlds/melbourne/quillbend.js*',lambda r:r.fulfill(
                    body=source.replace('quill(tile,s<0);',''),content_type='text/javascript'))
            page.evaluate(OPEN)
            page.evaluate(SETUP_INK,[])
            pages.append(page)
        for key in keys:
            samples=[page.evaluate(draw,a[key]['config'])['samples'] for page in pages]
            for i,(x,y,z) in enumerate(zip(*samples)):
                assert x['visibleHash']==a[key]['samples'][i]['visibleHash']==z['visibleHash'],key
                assert y['visibleHash']==b[key]['samples'][i]['visibleHash']
                if x['visibleHash']==y['visibleHash']:continue
                p,q=pixels(x),pixels(y)
                left,upper,right,bottom=ImageChops.difference(p,q).getbbox()
                body=p.getbbox()
                u,v=np.asarray(p),np.asarray(q)
                assert x['visible'] and y['visible'] and bottom<=body[3]
                rows.append(dict(key=key,index=i,count=int(np.count_nonzero(u!=v)),
                    gone=int(np.count_nonzero((u>0)&(v==0))),gain=int(np.count_nonzero((u==0)&(v>0))),
                    before=x['visible'],after=y['visible'],rows=body[3]-upper,height=body[3]-body[1]))
                if i in (0,3):
                    mid=(left+right)//2
                    box=(mid-44,body[3]-28,mid+44,body[3]+4)
                    crops[key,i]=(p.crop(box),q.crop(box))
    largest={metric:max(rows,key=lambda r:r[metric]) for metric in ('count','gone','gain','rows')}
    for metric,d in [('fraction','before'),('relativeHeight','height')]:
        n='gone' if metric=='fraction' else 'rows'
        largest[metric]=max(rows,key=lambda r:r[n]/r[d])
    chosen=list(dict.fromkeys((x['key'],x['index']) for x in largest.values()))
    image=Image.new('RGB',(3*90,34*len(chosen)),'#121e32')
    for j,key in enumerate(chosen):
        p,q=crops[key]
        for i,pic in enumerate((p,q,ImageChops.difference(p,q))):image.paste(pic,(i*90+1,j*34+1))
    image.resize((image.width*4,image.height*4),Image.Resampling.NEAREST).save(root/'soles.png')
    report=dict(changes=len(rows),maxima=largest,fasciaOnlyRestored=len(rows),crops=chosen)
    write(root/'delta.json',report)
    print(report)

if __name__=='__main__':inspect(argv[1],argv[2],Path(argv[3]))
