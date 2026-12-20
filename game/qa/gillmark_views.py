"""Compare both sides of the fish gate with a fixed camera and the real scene."""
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
WORLD='tokyo'


def pictures():
    # Red, blue and signal use a raised inspection lens for the stitching.
    # Other positions are normal player floor cameras.
    def aim(x,z,zoom=1,y=0,low=False,dz=0):
        return dict(x=x,z=z,y=y,yaw=atan2(45.45-x,-11.36+dz-z),zoom=zoom,low=low)

    return dict(west=aim(41.87,-11.36),east=aim(49.04,-11.36),signal=aim(42.2,-11.36,1,.76),
                south=aim(42.32,-13.18),north=aim(43.29,-9.62),workshop=aim(48.78,-12.03),
                red=aim(42.35,-11.36,2,.91),blue=aim(48.49,-11.36,2,.91),foot=aim(43.38,-12.18,1,0,True,-1))


SHAPES="""async () => {
  const found={};
  for(const m of view.scene.meshes){
    if(m.id==='tokyo-fish-gate-print'){
      if(m.faces.some(f=>!/^#[0-9a-f]{6}$/i.test(view.scene.materials[f.material]?.color)))
        throw Error('Invalid dye in '+m.id);
      if(m.vertices.some(([x,y,z])=>Math.abs(x-45.45)>.15 || y<2.2999 || y>2.761 || Math.abs(z+11.36)>.97))
        throw Error('Cloth outside the lintel');
      if(new Set(m.faces.map(f=>f.material)).size!==8)throw Error('Missing dye');
    }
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
    assert set(different)=={'tokyo-umbrella-yard','tokyo-fish-gate-print'}
    assert different['tokyo-umbrella-yard'][0][0]==different['tokyo-umbrella-yard'][1][0]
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
            assert name=='foot' or strong>10,filename
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=summary,
          changed=different,meshes=len(b['found'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
