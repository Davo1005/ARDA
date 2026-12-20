"""Isolate the three painted insets on the Salt Archive post in a private page."""
import argparse
import gzip
from pathlib import Path
import json

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from gatefoil_screen import LOAD_800, OPEN, TIME, paired
from threadwell_views import ART, SCENE, WORLD, VIEWS, cameras, save
from wickflash_edges import compare
from brassline_edges import write

CASES=('full','noop','end','lights','six')
CLOSE=('east','bend','north','south')
RING='**/worlds/salt-archive/threadwell.js*'
REDUCED="""
  const disk=p.disk;
  p.disk=(material,u,v,d,r,n)=>disk(material,u,v,d,r,n===28?20:n===12?8:6);
"""


def override(mode,route):
    response=route.fetch()
    src=response.text()
    assert 'nightFerry' not in src, 'Use the original Wickflash build for the isolation study'
    assert src.count('keeper(end.p);')==src.count('trail(print.p,side);')==1
    if mode=='end':
        src=src.replace('trail(print.p,side);','')
    if mode=='lights':
        src=src.replace('keeper(end.p);','')
    if mode in ('six','rotate'):
        tag='return {p,seal(){'
        assert src.count(tag)==1
        disk=REDUCED
        if mode=='rotate':
            disk="""
            const disk=p.disk;
            p.disk=(material,u,v,d,r,n)=>{
                if(n!==8||r>12)return disk(material,u,v,d,r,n);
                p.patch(material,Array.from({length:6},(_,i)=>{
                  const a=Math.PI*(i/3+1/12);
                  return [u+r*Math.cos(a),v+r*Math.sin(a),d];
                }));
            };
            """
        src=src.replace(tag,disk+tag)
    route.fulfill(response=response,body=src)


SHADOW="""async ()=>{
 const {gl,sunlight}=view.depot;
 const fb=gl.createFramebuffer(),orig=gl.getParameter(gl.FRAMEBUFFER_BINDING);
 const pixels=new Uint8Array(512*512*4);
 gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,sunlight.texture,0);
 gl.readPixels(0,0,512,512,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
 gl.bindFramebuffer(gl.FRAMEBUFFER,orig);gl.deleteFramebuffer(fb);
 if(gl.getError())throw Error('shadow readback');
 const digest=await crypto.subtle.digest('SHA-256',pixels);
 return Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
}"""


def isolated(browser,url,mode,load=LOAD_800):
    page=browser.new_page()
    if mode!='full':
        page.route(RING,lambda route:override(mode,route))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(load,WORLD)
    geo=page.evaluate(SCENE,True)
    geo['texture']=page.evaluate(SHADOW)
    geo['revision']=rev
    return page,geo


def art(pages,out):
    report={}
    shots={k:v for k,v in cameras().items() if (k.split('-')[0] in CLOSE and not v['crouch'])
           or k in ('east-near','south-near')}
    for mode,page in pages.items():
        target=out/'variants'/mode
        target.mkdir(exist_ok=True,parents=True)
        page.evaluate("view.canvas.style.cssText='width:640px;height:360px;display:block'")
        records=report[mode]={}
        for tag,png in page.evaluate(ART,shots).items():
            meta=records[tag]={}
            save(target,tag,png,meta)
            ref=target.parent/'full'/(tag+'.webp')
            meta.update(compare(ref,target/ref.name))
            if mode=='noop':
                assert meta['pixels']==0
    return report


def details(out):
    # East views look squarely at the print. Convert the artist's millimetres
    # into projected rectangles. These can include neighbouring paint, so use
    # the measured RGB changes only as close-up checks, not part masks.
    result={}
    targets={'eye':(131,337,32,32),'hand':(30,-81,24,24),'lamp':(142,-62,68,85),
             'knot1':(-109,-237,27,27),'knot2':(53,-304,27,27),'knot3':(197,-210,27,27)}
    for frame in ('east','east-close','east-near'):
        imgs={}
        for k in ('full','six','rotate','lights'):
            with Image.open(out/'variants'/k/(frame+'.webp')) as p:
                imgs[k]=p.convert('RGB')
        eye=.95 if frame.endswith('near') else 1.33
        px=(450 if frame=='east' else 900)/(24.2-22.323)/1000
        for tag,(u,v,du,dv) in targets.items():
            x=320+u*px
            y=180-((.538*1.85-eye)*1000+v)*px
            bounds=[round(x-du*px),round(y-dv*px),round(x+du*px),round(y+dv*px)]
            if bounds[1]<0 or bounds[3]>360:
                continue
            full=imgs['full'].crop(bounds)
            deltas={}
            for k in ('lights','six','rotate'):
                r,g,b=ImageChops.difference(full,imgs[k].crop(bounds)).split()
                d=ImageChops.lighter(ImageChops.lighter(r,g),b)
                deltas[k]=sum(d.histogram()[1:])
            result[f'{frame}/{tag}']=dict(bounds=bounds,changed=deltas)
    return result


def experiment(url,out):
    out.mkdir(exist_ok=True,parents=True)
    runs=[]
    info={}
    with sync_playwright() as pw:
        for reverse in (False,True):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                pages={}
                for m in CASES[::-1] if reverse else CASES:
                    pages[m],geo=isolated(browser,url,m)
                    assert info.setdefault(m,geo)==geo
                assert len({g['digest'] for g in info.values()})==1
                parts={k:v['added']['frontline-screen-6']['triangles'] for k,v in info.items()}
                assert parts['full']==parts['noop']==parts['six']+88,parts
                print('Triangles',parts,flush=True)
                for view in ('east','bend'):
                    x,z,yaw=VIEWS[view]
                    for zoom in (1,2):
                        args=dict(pose=dict(x=x,y=0,z=z,yaw=yaw),zoom=zoom,tier=1,swing=False)
                        for p in pages.values():
                            p.evaluate(TIME,dict(args,first=-6,count=6))
                        for i in range(10):
                            j=i%5
                            order=CASES[j:]+CASES[:j]
                            if (i>=5)!=reverse:
                                order=order[::-1]
                            row={m:pages[m].evaluate(TIME,dict(args,first=i*6,count=6)) for m in order}
                            runs.append(dict(view=view,zoom=zoom,reverse=reverse,first=i*6,samples=row))
                print('Completed sequence',reverse,flush=True)
                if not reverse:
                    pages['rotate'],info['rotate']=isolated(browser,url,'rotate')
                    photos=art(pages,out)
                version=browser.version
    def report(samples):
        return {k:paired([dict(before=r['samples']['full'],after=r['samples'][k]) for r in samples])
                for k in CASES[1:]}
    stats={f'{view}-{zoom}x':report([r for r in runs if r['view']==view and r['zoom']==zoom])
           for view in ('east','bend') for zoom in (1,2)}
    stats['overall']=report(runs)
    (out/'samples.json.gz').write_bytes(gzip.compress(json.dumps(runs).encode(),mtime=0))
    write(out/'isolated.json',dict(browser=version,geometry=info,shots=photos,details=details(out),results=stats,
                                     size=[800,450],tier=1,views={k:VIEWS[k] for k in CLOSE}))
    for name,row in stats.items():
        print(name,{k:v['pairedBlockMedianDelta'] for k,v in row.items()})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('url')
    p.add_argument('out',type=Path)
    a=p.parse_args()
    experiment(a.url,a.out)
