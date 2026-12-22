"""Deliver a completed first-hand image either side of the first foreground draw."""
import json
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))

PROBE = """async ({team,scale,scenario})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const view=new HeldDeviceView(), posts=[], transfers=new WeakSet(), cached=new WeakSet();
  const paint=CanvasRenderingContext2D.prototype.putImageData;
  CanvasRenderingContext2D.prototype.putImageData=function(image,...args){
    if(transfers.has(image.data.buffer))cached.add(this.canvas);
    return paint.call(this,image,...args);
  };
  // Delay only delivery of the first real worker reply. The room state may
  // change during the delay, without changing the active equipment.
  let deliver;
  const ready=new Promise(resolve=>deliver=resolve);
  window.Worker=class extends Worker{
    constructor(url,opts){
      super(url,opts);
      this.equip=url.pathname.endsWith('/equip-worker.js');
      if(this.equip)this.addEventListener('message',e=>{
        transfers.add(e.data.image.pixels.buffer);
        if(this.first)deliver(()=>this.handle(e));
        else this.handle(e);
      });
    }
    set onmessage(fn){
      if(this.equip)this.handle=fn;
      else super.onmessage=fn;
    }
    postMessage(value,...args){
      if(this.equip){
        this.first=!posts.length;
        posts.push(value.slot);
      }
      super.postMessage(value,...args);
    }
  };
  const ctx=document.createElement('canvas').getContext('2d');
  ctx.canvas.width=scale===720?1280:640;
  ctx.canvas.height=ctx.canvas.width*9/16;
  document.body.append(ctx.canvas);
  const slot=scenario==='wait'?19:24, key=slot===19?'m4a4':'mp5-sd';
  const skin=slot===19?null:finishFamily(key).finishes[0].id;
  const player={id:'A',modelId:'fitter',team,deviceKey:key,activeSlot:slot,
    activeSkinId:skin,spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true};
  const hint={...view.handHint(player,ctx.canvas),team};
  if(scenario==='team')hint.team=team==='cyan'?'amber':'cyan';
  if(scenario==='paint')hint.skin=null;
  if(scenario==='resize')hint.scale=scale===720?512:720;
  view.prepareEntry(hint);
  const release=await Promise.race([ready,new Promise((_,reject)=>
    setTimeout(()=>reject(Error('worker timeout')),12000))]);
  const begin=performance.now();
  if(scenario==='wait')view.prepareLoadout(player,ctx.canvas,false,[slot,33]);
  view.prepareLoadout(player,ctx.canvas,true,[slot,27]);
  if(scenario!=='late')release();
  const draw=()=>view.frame(ctx,player,10,1,view.observe(player,10)).sprite;
  const first=draw(), elapsed=performance.now()-begin;
  if(scenario==='late')release();
  const stable=first===draw();
  view.prepareLoadout(null);
  async function hash(c){
    const bytes=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
    const digest=await crypto.subtle.digest('SHA-256',bytes);
    return [...new Uint8Array(digest)].map(n=>n.toString(16).padStart(2,'0')).join('');
  }
  const ref=heldFirearm(selectedProp(slot,skin),slot,team,scale);
  return {team,scale,scenario,slot,posts,stable,elapsed,worker:cached.has(first.surface),
    actual:await hash(first.surface),expected:await hash(ref.surface)};
}"""

def cases():
    return product(('cyan','amber'),(512,720),('wait','return','late','team','resize','paint'))


def verify(data, receipt, prior=False):
    assert data['commit']==receipt['commit']
    used=0
    for row,(team,scale,mode) in zip(data['rows'],cases(),strict=True):
        slot=19 if mode=='wait' else 24
        assert (row['team'],row['scale'],row['scenario'],row['slot'])==(team,scale,mode,slot)
        assert row['posts']==([19,19,27] if mode=='wait' and prior else [slot,27])
        assert row['stable'] and 0<=row['elapsed']<12000
        assert row['worker']==(not prior and mode in ('wait','return'))
        assert row['actual']==row['expected'] and re.fullmatch('[0-9a-f]{64}',row['actual'])
        used+=row['worker']
    return dict(pixels=len(data['rows']),reused=used)


def capture(game, receipt):
    from playwright.sync_api import sync_playwright
    from verify_web_package import local_game,environment,hashes
    from roundtrip_series import digest
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    files={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    files['SHA256SUMS']=digest(inventory)
    assert hashes(game)==files
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            rows=[]
            for team,scale,scenario in cases():
                page=browser.new_page()
                page.goto(f'http://127.0.0.1:{server.port}/health')
                rows.append(page.evaluate(PROBE,dict(team=team,scale=scale,scenario=scenario)))
                page.close()
            return dict(commit=receipt['commit'],browser=browser.version,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ['game','receipt','output']:
        parser.add_argument(name,type=Path)
    parser.add_argument('--prior',action='store_true')
    args=parser.parse_args()
    receipt=json.loads(args.receipt.read_bytes())
    result=capture(args.game.resolve(),receipt)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(verify(result,receipt,args.prior))
