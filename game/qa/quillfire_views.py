"""Trace each of the nine wall panels from legal standing positions in Coalclay."""
import argparse
import base64
import hashlib
import io
import json
from math import atan2, hypot
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import LOAD

W,H=960,540
WORLD='gyumri'
PLATES=['cold','watch','cutter','bowl','hoopoe','stitch','dawn','ember','lit']
EAST=43-.88*(2.115+11*.006)


def pictures():
    poses={}
    for bay,name in enumerate(PLATES,-4):
        z=-21-.88*4.8*bay
        x=24.25
        at=max(-24.5,min(-8.25,z))
        distance=hypot(EAST-x,z-at)
        poses[name]=dict(x=x,y=0,z=at,yaw=atan2(EAST-x,z-at),bay=bay,
            center=[W//2,round(H/2+(1.33+.88*3.68)*H*1.25/distance)],
            side=round(.88*4*H*1.25/distance))
    return poses


SHAPES="""async () => {
  const model=view.scene.meshes.find(m=>m.id==='quillfire-inlays');
  const found={};
  for(const m of view.scene.meshes){
    const text=JSON.stringify([m.vertices,m.faces]);
    const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text));
    found[m.id]=[m.faces.reduce((n,f)=>n+f.indices.length-2,0),
      Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('')];
  }
  if(!model)return {found};
  const {vertices,faces}=model;
  const instances=view.scene.instances.filter(i=>i.mesh===model.id);
  if(instances.length!==1||instances[0].position.some(n=>n)||instances[0].rotationY||
    instances[0].scale.some(n=>n!==1))throw Error('Unexpected panel transform');
  const bays=Array.from({length:9},()=>0);
  for(const f of faces){
    const points=f.indices.map(i=>vertices[i]);
    const column=([x,y,z])=>Math.round(-(z+21)/(.88*4.8));
    const k=column(points[0]);
    if(Math.abs(k)>4||points.some(([x,y,z])=>column([x,y,z])!==k||x<=40||x>=41.1||
       y>=-1.35||y<=-5.15||Math.abs(z+21+.88*4.8*k)>.88*2.04))
      throw Error('Tile outside its recess '+k);
    if(!view.scene.materials[f.material])throw Error('Missing glaze');
    bays[k+4]+=f.indices.length-2;
  }
  return {found,bays};
}"""

DRAW="""({p,mode})=>{
  const {x,y,z,yaw}=p;
  if(view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2 && Math.abs(z-b.z)<.45+b.d/2)||
     Math.max(Math.abs(x),Math.abs(z))+.45>=view.layout.halfSize||
     (view.floorAt.heightAt.supportAt(x,z)??0)!==y)throw Error('Invalid camera '+JSON.stringify(p));
  const gpu=view.depot;
  const actor={id:'visitor',x,y,z,yaw};
  const sw=mode==='canvas';
  try{
    if(sw)view.depot=null;
    gpu.lastView=null;gpu.stillReady=false;
    view.exploreMagnified=false;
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
    assert set(different)=={'quillfire-inlays','rekindle-firebox'}
    assert len(b['bays'])==9 and min(b['bays'])>20
    summary={}
    for mode in ('canvas','webgl'):
        for name,v in poses.items():
            x,y=v['center']
            r=round(.39*v['side'])
            filename=f'{name}-{mode}.webp'
            assert y+r<H and y-r>H/2
            left,right=(Image.open(output/edition/filename).convert('RGB') for edition in ('before','after'))
            delta=ImageChops.difference(left,right).crop((x-r,y-r,x+r,y+r))
            r1,g1,b1=delta.split()
            counts=ImageChops.lighter(ImageChops.lighter(r1,g1),b1).histogram()
            strong=sum(counts[32:])
            summary[filename]=dict(area=4*r*r,contrast32=strong)
            print(name,mode,strong,4*r*r)
            assert strong>r*r*2,filename
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=summary,
          changed=different,bays=b['bays'],meshes=len(b['found'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
