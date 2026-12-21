"""Compare the shipped hand renderer with an uncropped material-coordinate reference."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import verify_web_package as package

# Anchor each material to the camera. Render the same faces without a crop
# and take the corresponding rectangle AFTER the surface pass. No knowledge
# of the grain, wood, leather or metal formulas is needed here.
PROBE="""async ({team,scale,models})=>{
  const base='/assets/arda/devices/';
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {firearmCamera}=await import(base+'firearm-studio.js');
  const {supportForGrip}=await import(base+'held-firearm.js');
  const {gloveRig}=await import(base+'gloves.js');
  const {getEconomyProp}=await import('/assets/economy/skins.js');
  const make=(w,h)=>{
    const canvas=document.createElement('canvas');
    canvas.width=w;canvas.height=h;
    return canvas.getContext('2d',{willReadFrequently:true});
  };
  const [w,h]=scale===720?[1280,720]:[640,360];
  const ctx=make(w,h),ref=make(w,h),diff=make(w,h);
  const pixels=g=>g.getImageData(0,0,w,h).data;
  const hash=async rgba=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',rgba)),
     x=>x.toString(16).padStart(2,'0')).join('');
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const records=[],pictures={};
  const native=ctx.drawImage.bind(ctx);
  let calls;
  ctx.drawImage=(...args)=>{calls.push({matrix:ctx.getTransform(),args});native(...args)};
  for(const {slot,weapon,capacity,reloadMs} of models){
    const tool=getEconomyProp(slot),support=supportForGrip(slot);
    check(tool.mesh.id===weapon,'model');
    const view=new HeldDeviceView();
    function frame(fraction){
      const now=fraction<0?0:500+reloadMs*fraction;
      const ammo={capacity,loaded:4,reserve:capacity*2,reloading:fraction>=0,
        reloadDurationMs:reloadMs,reloadRemainingMs:fraction<0?0:reloadMs*(1-fraction),
        reloadStartedSequence:Number(fraction>=0),reloadCompletedSequence:0,emptySequence:0};
      const p={id:'C',team,modelId:'fitter',activeSlot:slot,deviceKey:weapon,activeSkinId:weapon+'-base',
        spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true,longAmmo:ammo};
      const kick=view.observe(p,now),f=view.frame(ctx,p,now,1,kick);
      ctx.clearRect(0,0,w,h);calls=[];
      view.draw(ctx,p,now,1,kick,f);
      check(f.sprite.scale===scale&&ctx.getTransform().isIdentity,'scale or transform');
      return f;
    }
    const sprite=frame(-1).sprite;
    const layers=sprite.reloadLayers();
    const camera=firearmCamera(Boolean(support),true,scale);
    const pieces=flag=>({materials:tool.materials,mesh:{...tool.mesh,
      faces:tool.mesh.faces.filter(f=>!!f.magazine===flag)}});
    const {left,top,magazineTop}=camera.layers;
    const fullWidth=Math.ceil(1.78*scale),fullHeight=Math.ceil((camera.top+(support ? .57 : .8125))*scale);
    function uncropped(parts,source,ox,oy){
      const full=camera.render(parts,0,0,fullWidth,fullHeight);
      const g=make(source.width,source.height);
      g.putImageData(new ImageData(full.pixels,fullWidth,fullHeight),-ox*scale,-oy*scale);
      return g.canvas;
    }
    const pair=new Map([
      [layers.magazine,uncropped([pieces(true)],layers.magazine,.375,magazineTop)],
      [layers.receiver,uncropped([pieces(false),gloveRig(support,team,'right')],layers.receiver,left,top)],
      [layers.support,uncropped([gloveRig(support,team,'left')],layers.support,left,top)]]);
    const samples=[];
    for(const t of [.0299,.0301,.31,.44,.9099,.9101]){
      frame(t);
      const split=t>.03&&t<.91;
      check(calls.length===(split?3:1),'expected layers '+slot+' '+t);
      ref.clearRect(0,0,w,h);
      for(const {matrix,args:[src,...args]} of calls){
        ref.setTransform(matrix);
        const surface=split?pair.get(src):sprite.surface;
        check(surface,'cached layer');
        ref.drawImage(surface,...args);
      }
      ref.resetTransform();
      const observed=pixels(ctx),expected=pixels(ref),heat=diff.createImageData(w,h);
      let changed=0,active=0,absolute=0,peak=0;
      for(let i=0;i<observed.length;i+=4){
        check(observed[i+3]===expected[i+3],'alpha mismatch');
        if(!observed[i+3])continue;
        active++;
        let error=0;
        for(let k=0;k<3;k++){
          const d=Math.abs(observed[i+k]-expected[i+k]);
          absolute+=d;error=Math.max(error,d);
        }
        if(error)changed++;
        peak=Math.max(peak,error);
        heat.data.set([Math.min(255,24+error*15),Math.min(220,41+error*4),50,observed[i+3]],i);
      }
      samples.push({t,active,changed,absolute,peak,actual:await hash(observed),reference:await hash(expected)});
      if(scale===720&&team==='cyan'&&[.0301,.31,.44,.9099].includes(t)){
        diff.putImageData(heat,0,0);
        for(const [label,g] of [['actual',ctx],['delta',diff]]){
          const picture=make(680,480);
          picture.drawImage(g.canvas,-600,-240);
          pictures[slot+'-'+Math.round(100*t)+'-'+label+'.png']=picture.canvas.toDataURL().split(',')[1];
        }
      }
    }
    records.push({slot,team,scale,samples});
  }
  return {records,pictures};
}"""


def capture(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert sha256(inventory.read_bytes()).hexdigest()==receipt['inventorySha256']
    expected={line[66:]:line[:64] for line in inventory.read_text('utf8').splitlines()}
    assert package.hashes(game)==dict(expected,SHA256SUMS=receipt['inventorySha256'])
    source=Path(__file__).resolve().parents[1]/'verification/arda-worlds/pendulum/rooms.json'
    models=[{k:r[k] for k in ('slot','weapon','capacity','reloadMs')}
            for r in json.loads(source.read_bytes())['rows'] if r['slot'] in (19,24,25,26,30,33)]
    report=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],rows=[],images={})
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            report['chrome']=browser.version
            for team in ('cyan','amber'):
                for scale in (720,512):
                    with browser.new_page(reduced_motion='no-preference') as page:
                        page.goto(f'http://127.0.0.1:{server.port}/health')
                        trial=page.evaluate(PROBE,dict(team=team,scale=scale,models=models))
                    for name,data in trial['pictures'].items():
                        assert name==Path(name).name
                        raw=b64decode(data)
                        (out/name).write_bytes(raw)
                        report['images'][name]=sha256(raw).hexdigest()
                    report['rows'].extend(trial['records'])
                    print(team,scale,[(row['slot'],[s['changed'] for s in row['samples']]) for row in trial['records']],flush=True)
    (out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and a new folder outside the game.')
    capture(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
