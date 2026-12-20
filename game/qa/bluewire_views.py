"""Compare the clinic tie, matched street views and the original signal."""
import argparse
import base64
import hashlib
import io
import json
from math import atan2
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import LOAD

W,H=960,540
WORLD='lisbon'


def pictures():
    # Height offsets are inspection cameras, never teleports for a player.
    poses={}
    for name,x,z,y,zoom in [
        ('corner',11.55,-25.1,0,1), ('street',12,-25.7,0,1),
        ('westbound',9.1,-20.1,0,1), ('northbound',6.55,-22.65,0,1),
        ('return',7.62,-17.8,0,1), ('porters',6.55,-22.65,-1.11,2),
        ('tie',6.55,-21.67,.65,2), ('end',7.25,-21.64,.65,2),
        ('fan',8.21,-21.76,1.55,2),
        ('signal',6.55,-22.65,2.14,2)
    ]:
        poses[name]=dict(x=x,y=y,z=z,yaw=atan2(6.55-x,-20.1-z),zoom=zoom)
    poses['signal']['wick']=dict(stage='spark',elapsed=4000,still=True)
    poses['half-lit']=dict(poses['signal'],wick=dict(stage='spark',elapsed=675,still=False))
    return poses


SHAPES="""async () => {
  const model=view.scene.meshes.find(m=>m.id==='fanlight-frame');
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
  const bounds=[0,1,2].map(axis=>{
    const values=vertices.map(v=>v[axis]);
    return [Math.min(...values),Math.max(...values)];
  });
  if(!model.decoration||vertices.some(([x,y,z])=>Math.abs(x-6.55)>=.22||
      y<.35||y>3.24||Math.abs(z+20.1)>=.22))throw Error('Frame outside the post');
  if(faces.some(f=>!view.scene.materials[f.material]))throw Error('Missing finish');
  return {found,bounds,faces:faces.length};
}"""

DRAW="""({p,mode})=>{
  const {x,y,z,yaw}=p;
  if(view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2 && Math.abs(z-b.z)<.45+b.d/2)||
     Math.max(Math.abs(x),Math.abs(z))+.45>=view.layout.halfSize||
     (view.floorAt.heightAt.supportAt(x,z)??0)!==0)throw Error('Invalid camera '+JSON.stringify(p));
  const gpu=view.depot;
  const actor={id:'visitor',x,y,z,yaw,wick:p.wick};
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
    assert set(different)=={'fanlight-frame'}
    assert [v[0] for v in different['fanlight-frame']]==[544,556]
    assert a['faces']==280 and b['faces']==286 and a['bounds']==b['bounds']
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
            if name in ('fan','signal','half-lit','porters'):
                assert delta.getbbox() is None,filename
            if name in ('tie','end','northbound','return'):
                assert strong>10,filename
        assert two['files']['signal-'+mode+'.webp']!=two['files']['half-lit-'+mode+'.webp']
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=summary,
          changed=different,bounds=b['bounds'],faces=b['faces'],meshes=len(b['found'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
