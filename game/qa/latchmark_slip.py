"""Isolated artwork study of the blank return at Salt Archive cabinet 19."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from math import atan2
from pathlib import Path
import base64
import json
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from bluewire_views import OPEN, LOAD

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/latchmark/slip'
EYES={'west':(18,5), 'near':(20.9,5), 'south':(22,6), 'front':(22,7.45), 'east':(25.1,5)}
# Scratch geometry only. The outer rubber face already reaches the collider.
# A release needs a flush replacement, with the existing fastening clips retained.
STAMP="""async () => {
  const {mesh,instance,face}=await import('/assets/depot/geometry.js');
  const base=view.scene, seal=mesh('trial-copy');
  const block=view.layout.blocks[19];
  if(block.x!==22 || block.z+block.d/2!==4.35)throw Error('Cabinet moved');
  const paper='bfSalt', ink='bfNight', stamp='bfMint', mask='bfFlare';
  const print=(color,h,points)=>face(seal,color,points.map(([x,y])=>[22+x,y,4.351+h*.0006]));
  const strip=(color,h,x,y,w,d)=>print(color,h,[[x,y],[x+w,y],[x+w,y+d],[x,y+d]]);
  strip('bfFold',0,-.213,.633,.435,.671);
  print(paper,1,[[-.19,.662],[.19,.662],[.19,1.18],[.08,1.29],[-.19,1.29]]);
  print('bfClay',2,[[.08,1.18],[.19,1.18],[.08,1.29]]);
  strip(ink,2,-.16,1.19,.2,.041);
  for(let i=0;i<6;i++)strip(ink,2,-.155+i*.055,.71,.024,.083);
  // The porters' mint crystal repeats the six facets of the missing record.
  for(let i=0;i<6;i++){
    const p=(a,r)=>[r*Math.cos(a),1.008+r*Math.sin(a)], t=i*Math.PI/3;
    print(i%2?stamp:'bfBlue',2,[p(t,0),p(t,.151),p(t+Math.PI/3,.151)]);
  }
  strip(mask,3,-.225,.86,.45,.047);
  strip(ink,4,-.064,.86,.067,.047);
  for(let x of [-.17,.14])strip('flAluminium',4,x,1.26,.042,.08);
  seal.decoration=true;
  const next={...base,meshes:[...base.meshes,seal],instances:[...base.instances,instance(seal.id,0,0,0)]};
  view.scene=next;
  view.depot.setScene(next,'salt-archive');
  view.depot.lastView=null;
  view.depot.stillReady=false;
  return seal.faces.length;
}"""
DRAW="""p=>{
  if(view.layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2&&Math.abs(p.z-b.z)<.45+b.d/2) ||
    (view.floorAt.heightAt.supportAt(p.x,p.z)??0)!==0)throw Error('No standing space');
  view.render(p,[],p.yaw,4500,false);
  if(view.depot.gl.getError())throw Error('Trial render failed');
  return view.canvas.toDataURL().split(',')[1];
}"""


def capture(url,out):
    out.mkdir(parents=True,exist_ok=True)
    result={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'salt-archive')
        for tag in ('current','trial'):
            if tag=='trial':
                faces=page.evaluate(STAMP)
            for name,(x,z) in EYES.items():
                pose=dict(x=x,z=z,y=0,id='inspection',yaw=atan2(22-x,4.35-z))
                image=Image.open(BytesIO(base64.b64decode(page.evaluate(DRAW,pose)))).convert('RGB')
                file=out/(tag+'-'+name+'.webp')
                image.save(file,lossless=True,method=1)
                result[file.name]=sha256(file.read_bytes()).hexdigest()
        page.close()
    record=dict(revision=revision,faces=faces,poses=EYES,files=result)
    (out/'capture.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())


def verify(out):
    record=json.loads((out/'capture.json').read_bytes())
    for name, digest in record['files'].items():
        assert sha256((out/name).read_bytes()).hexdigest()==digest
    for name in EYES:
        images=[Image.open(out/(tag+'-'+name+'.webp')).convert('RGB') for tag in ('current','trial')]
        assert images[0].size==images[1].size==(640,360)
        print(name,ImageChops.difference(*images).getbbox())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    if args.url:
        capture(args.url,args.out)
    verify(args.out)
