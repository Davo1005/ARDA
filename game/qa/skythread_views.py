"""Capture the valley from the station clock, both directions and both zooms."""
import argparse
import base64
import hashlib
import io
import json
from math import pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import LOAD

W,H=960,540
WORLD='yerevan'
SEAM=2*pi*(1-1086/1911)


def pictures():
    def platform(delta,zoom=1,low=False):
        return dict(x=-3.386,y=0,z=-15.263,yaw=SEAM+delta,low=low,zoom=zoom)
    return dict(valley=platform(0), kite=platform(-.115,2), eye=platform(.112,2),
                bridge=platform(.245), train=platform(-.35), lantern=platform(-.095,1,True),
                east=platform(.49), sunset=platform(-.22,2), lines=platform(.02,2,True))


SHAPES="""async () => {
  if(typeof view.scene.drawBackground!=='function')throw Error('Missing joined panorama');
  const found={};
  for(const m of view.scene.meshes){
    const text=JSON.stringify([m.vertices,m.faces]);
    const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text));
    found[m.id]=[m.faces.reduce((n,f)=>n+f.indices.length-2,0),
      Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('')];
  }
  return {found};
}"""

DRAW="""({p,mode})=>{
  const {x,y,z,yaw}=p;
  if(view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2 && Math.abs(z-b.z)<.45+b.d/2)||
     Math.max(Math.abs(x),Math.abs(z))+.45>=view.layout.halfSize||
     (view.floorAt.heightAt.supportAt(x,z)??0)!==0)throw Error('Invalid camera '+JSON.stringify(p));
  const gpu=view.depot;
  const actor={id:'visitor',x,y,z,yaw,crouching:p.low};
  const sw=mode==='canvas';
  try{
    if(sw)view.depot=null;
    gpu.lastView=null;gpu.stillReady=false;
    view.exploreMagnified=p.zoom===2;
    view.render(actor,[],yaw,4500,false);
    if(gpu.gl.getError()||sw&&!view.software)throw Error('Draw failed');
    return view.canvas.toDataURL().split(',')[1];
  }finally{view.depot=gpu}
}"""


def capture(browser,origin,folder,poses):
    pg=browser.new_page(viewport=dict(width=W,height=H))
    folder.mkdir(parents=True,exist_ok=True)
    errors=[]
    pg.on('pageerror',lambda exc:errors.append(str(exc)))
    pg.goto(origin.rstrip('/')+'/health')
    pg.evaluate(OPEN)
    load=LOAD.replace('640px;height:360px','960px;height:540px').replace('view.art.skyline','view.art?.skyline')
    rev=pg.evaluate(load,WORLD)
    models=pg.evaluate(SHAPES)
    files={}
    for mode in ('webgl','canvas'):
        for name,pose in poses.items():
            data=base64.b64decode(pg.evaluate(DRAW,dict(p=pose,mode=mode)))
            image=Image.open(io.BytesIO(data)).convert('RGB')
            assert image.size==(W,H)
            file=folder/f'{name}-{mode}.webp'
            image.save(file,lossless=True,method=1)
            assert image.tobytes()==Image.open(file).convert('RGB').tobytes()
            files[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
    pg.close()
    assert not errors,errors
    return dict(mapRevision=rev,files=files),models


def run(before,after,output):
    poses=pictures()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        one,a=capture(browser,before,output/'before',poses)
        two,b=capture(browser,after,output/'after',poses)
    different={k:[a['found'].get(k),b['found'].get(k)] for k in a['found'].keys()|b['found'].keys()
               if a['found'].get(k)!=b['found'].get(k)}
    print('New or revised meshes',different,flush=True)
    assert not different
    summary={}
    for mode in ('canvas','webgl'):
        for name,v in poses.items():
            filename=f'{name}-{mode}.webp'
            left,right=(Image.open(output/edition/filename).convert('RGB') for edition in ('before','after'))
            delta=ImageChops.difference(left,right)
            r1,g1,b1=delta.split()
            counts=ImageChops.lighter(ImageChops.lighter(r1,g1),b1).histogram()
            strong=sum(counts[32:])
            summary[filename]=dict(bounds=delta.getbbox(),contrast32=strong)
            print(name,mode,strong)
            assert strong>10,filename
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=summary,
          changed=different,meshes=len(b['found'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
