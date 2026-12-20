"""Track the two printed pavement cues while moving toward each turn."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import ART, save
from frontline_render_check import OPEN, write
from prismline_art import LOAD
from quillbend_views import POSES


SWEEP = """async after=>{
  const v=view,r=v.depot,gl=r.gl,scene=v.scene;
  const quill=scene.meshes.find(m=>m.id==='ink-quill');
  const beam=quill.faces.filter(f=>quill.vertices[f.indices[0]][1]>0);
  const clean={...scene,meshes:scene.meshes.map(m=>m===quill?{...m,faces:beam}:m)};
  const count=quill.faces.filter(f=>f.decal).length;
  if(count!==(after?84:0))throw Error('Wrong paint pass');
  const multi=r.multiDraw;
  const batch=r.batches.filter(b=>b.decal).reduce((n,b)=>n+b.count/3,0);
  if(batch!==(after?478:0))throw Error('Decal triangle count');
  const poses=[];
  for(const side of [-1,1])for(const zoom of [1,2])for(const crouching of [false,true]){
    for(let i=0;i<25;i++){
      // Both routes advance by 10 cm per sample. Start the zoomed pass
      // farther out because its field of view excludes nearby paving.
      const distance=(zoom===1?7.4:10.4)-i/10;
      const z=(side<0?14.85:20.20)-side*distance;
      poses.push({x:-13.4,z,y:0,yaw:side<0?Math.PI:0,crouching,zoom,i,side});
    }
  }
  // Isolate scene geometry from the rain and HUD. Match the Explore focal
  // lengths and eye height at 640 x 360.
  const target=document.createElement('canvas');
  target.width=640;target.height=360;
  const ctx=target.getContext('2d',{willReadFrequently:true});
  const {eyeHeight}=await import('/movement-stance.js');
  function draw(p,reset=true){
    v.exploreMagnified=p.zoom===2;
    if(reset){v.movement.reset();r.lastView=null;r.stillReady=false;}
    ctx.clearRect(0,0,640,360);
    r.draw(ctx,p,[],p.yaw,4500,450*p.zoom,eyeHeight(p));
    if(!gl.getParameter(gl.DEPTH_WRITEMASK)||gl.getError())throw Error('Depth state leaked');
    return ctx.getImageData(0,180,640,180).data;
  }
  function diff(a,b){
    let strong=0,changed=0;
    for(let j=0;j<a.length;j+=4){
      const d=Math.max(Math.abs(a[j]-b[j]),Math.abs(a[j+1]-b[j+1]),Math.abs(a[j+2]-b[j+2]));
      if(d>=32)strong++;
      if(d)changed++;
    }
    return {strong,changed};
  }
  const first=poses.map(p=>draw(p));
  let repeats=0;
  for(const [i,p] of poses.entries()){
    if(i%6!==0)continue;
    for(let j=0;j<3;j++){
      const delta=diff(first[i],draw(p,j===0));
      if(delta.changed)throw Error('Unstable repeated view '+[i,j,delta.changed,delta.strong]);
      repeats++;
    }
  }
  r.multiDraw=null;
  for(const [i,p] of poses.entries()){
    if(diff(first[i],draw(p)).changed)throw Error('Different draw range at '+i);
  }
  r.multiDraw=multi;
  gl.useProgram(r.program);r.setScene(clean,'melbourne');
  const samples=poses.map((p,i)=>({...p,...diff(first[i],draw(p))}));
  r.setScene(scene,'melbourne');
  v.exploreMagnified=false;
  return {multiDraw:!!multi,count,batch,repeats,samples};
}"""


def capture(browser, url, folder, after):
    folder.mkdir(parents=True,exist_ok=True)
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'melbourne')
    poses={}
    for tag in ('approach','return','white','gold'):
        x,z,yaw=POSES[tag]
        poses[tag]=dict(x=x,z=z,yaw=yaw,zoom=1 if tag in ('approach','return') else 2,crouch=False)
    for key, png in page.evaluate(ART,poses).items():
        save(folder,key,png,poses[key])
    result=page.evaluate(SWEEP,after)
    page.close()
    assert result['repeats']==102 and len(result['samples'])==200
    return dict(revision=rev,shots=poses,**result)


def compare(before,after):
    ratios=[]
    for a,b in zip(before['samples'],after['samples'],strict=True):
        assert all(a[k]==b[k] for k in ('x','z','yaw','zoom','crouching','i','side'))
        assert a['strong'] and b['strong']
        ratios.append(b['strong']/a['strong'])
    lo,hi=min(ratios),max(ratios)
    assert lo>.90 and hi<1.10, (lo,hi)
    return dict(minimum=lo,maximum=hi)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('before')
    cli.add_argument('after')
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        pair={stage:capture(chrome,url,args.output/stage,stage=='after')
              for stage,url in [('before',args.before),('after',args.after)]}
    ratios=compare(**pair)
    write(args.output/'sweep.json',dict(**pair,coverage=ratios))
    print('Paired cue coverage',ratios)
