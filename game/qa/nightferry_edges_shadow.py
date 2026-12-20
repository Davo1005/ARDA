"""Locate changed texels in the packed 512² sunlight texture."""
import argparse
import base64
import hashlib
from pathlib import Path

from playwright.sync_api import sync_playwright
from nightferry_edges import SHADOW, page_for
from brassline_edges import read, write

RAW=SHADOW.split('const digest=')[0]+"""
 let s='';
 for(let i=0;i<pixels.length;i+=8192)s+=String.fromCharCode(...pixels.subarray(i,i+8192));
 return btoa(s);
}"""


def main(urls,out):
    report=read(out/'matches.json')
    maps=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for stage,url in zip(('before','after'),urls):
            page,rev=page_for(browser,url)
            raw=base64.b64decode(page.evaluate(RAW))
            assert report[stage]['revision']==rev
            assert hashlib.sha256(raw).hexdigest()==report[stage]['atlas']
            maps.append(raw)
            page.close()
    changed=sorted({i//4 for i,(a,b) in enumerate(zip(*maps)) if a!=b})
    edits=[[i%512,i//512,*[m[4*i:4*i+4].hex() for m in maps]] for i in changed]
    print(len(edits),edits[:8])
    write(out/'sunlight.json',dict(size=512,origin='lower left',xyBeforeAfter=edits))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('before')
    p.add_argument('after')
    p.add_argument('out',type=Path)
    args=p.parse_args()
    main([args.before,args.after],args.out)
