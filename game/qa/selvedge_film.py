"""Record the running sidearm reload and track the visible source edges on six displays."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import verify_web_package as package

SIZES=[[960,540],[640,360],[844,390],[1024,768],[1920,1080],[2560,1080]]
STEPS=[i*100/64 for i in range(65)]
for i,pct in [(6,10),(12,18),(15,23),(17,27),(20,31),(23,36),(26,40),(28,44),(40,62),(50,78)]:
    STEPS[i]=pct
assert STEPS==sorted(set(STEPS))

SCENE="""()=>{
  const actor={id:'C',team:'cyan',modelId:'fitter',spawnSequence:1,grounded:true,x:-15,y:0,z:-8,
    yaw:Math.PI/2,pulseSequence:0,landingSequence:0,lastLongUse:null};
  view.canvas.style.cssText='display:block;width:960px;height:540px';
  view.scoped=false;
  view.render(actor,[],actor.yaw,1000,false,[],[],[],null);
  const crop=document.createElement('canvas');
  crop.width=480;crop.height=320;
  crop.getContext('2d').drawImage(view.canvas,-480,-220);
  return crop.toDataURL('image/webp',.95).split(',')[1];
}"""

DRAW="""async ({slot,team,steps,sizes,duration,capacity})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {key}=playableTiles.find(t=>t.slot===slot);
  function make(w,h){
    const c=document.createElement('canvas');
    c.width=w;c.height=h;
    return c.getContext('2d',{willReadFrequently:true});
  }
  const atlas=make(8*480,9*320), rows=[], edges=new WeakMap();
  function rim(canvas){
    if(edges.has(canvas))return edges.get(canvas);
    const {width:w,height:h}=canvas,src=canvas.getContext('2d'),list=[];
    for(const [x,y,a,b] of [[0,0,w,1],[0,h-1,w,1],[0,0,1,h],[w-1,0,1,h]]){
      const data=src.getImageData(x,y,a,b).data;
      for(let i=0;i<a*b;i++)if(data[4*i+3]>=96)list.push([x+i%a,y+Math.floor(i/a)]);
    }
    edges.set(canvas,list);return list;
  }
  for(const [w,h] of sizes){
    const view=new HeldDeviceView(),ctx=make(w,h),draw=ctx.drawImage.bind(ctx);
    const offsets=[],hashes=[],rotations=[];
    ctx.canvas.width=w;ctx.canvas.height=h;
    let state,draws;
    // At the additional resolutions inspect the actual draw transform. Only
    // the 960x540 presentation needs full rasterization for the replay.
    ctx.drawImage=(surface,x,y,sx,sy)=>{
      draws++;
      const m=ctx.getTransform();
      if(w===960)draw(surface,x,y,sx,sy);
      state={margin:Infinity,cuts:0,angle:Math.round(1000*Math.atan2(m.b,m.a))};
      for(const [a,b] of rim(surface)){
        const u=x+a*sx/surface.width, v=y+b*sy/surface.height;
        const px=m.a*u+m.c*v+m.e,py=m.b*u+m.d*v+m.f;
        const gap=Math.max(-px,-py,px-w,py-h);
        state.margin=Math.min(state.margin,gap);
        if(gap < -2)state.cuts++;
      }
    };
    const player={id:'C',team,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:key+'-base',
      spawnSequence:1,pulseSequence:0,lastLongUse:null,x:-15,y:0,z:-8,grounded:true,landingSequence:0};
    function frame(time,elapsed,sprinting){
      const active=elapsed>=0&&elapsed<duration,done=elapsed===duration;
      const longAmmo={capacity,loaded:done?capacity:4,reserve:done?capacity+4:2*capacity,
        reloading:active,reloadDurationMs:duration,reloadRemainingMs:active?duration-elapsed:0,
        reloadStartedSequence:Number(elapsed>=0),reloadCompletedSequence:Number(done),emptySequence:0};
      const p={...player,longAmmo,sprinting,z:player.z+(team==='cyan'?1:-1)*time*.003,
        x:player.x+(sprinting?Math.max(0,time-480)*.003:0)};
      const kick=view.observe(p,time),f=view.frame(ctx,p,time,1,kick);
      if(w===960)ctx.clearRect(0,0,w,h);
      draws=0;
      view.draw(ctx,p,time,1,kick,f);
      if(draws!==1||!ctx.getTransform().isIdentity||!Number.isFinite(state.margin))throw Error('draw');
    }
    for(const t of [0,100,220,340])frame(t,-1,false);
    for(const [i,pct] of steps.entries()){
      const elapsed=Math.round(pct*duration/100);
      frame(400+elapsed,elapsed,pct>=18);
      offsets.push([Math.round(state.margin*1000),state.cuts]);
      rotations.push(state.angle);
      if(w===960){
        const bits=await crypto.subtle.digest('SHA-256',ctx.getImageData(0,0,w,h).data);
        hashes.push(Array.from(new Uint8Array(bits),n=>n.toString(16).padStart(2,'0')).join(''));
        atlas.drawImage(ctx.canvas,480,220,480,320,(i%8)*480,Math.floor(i/8)*320,480,320);
      }
    }
    rows.push({w,h,offsets,rotations,hashes});
  }
  return {rows,encoded:atlas.canvas.toDataURL('image/webp',.97).split(',')[1]};
}"""


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from goldspoke_checks_masks import OPEN
    from prismline_art import LOAD
    inv=game/'SHA256SUMS'
    assert sha256(inv.read_bytes()).hexdigest()==receipt['inventorySha256']
    files={s[66:]:s[:64] for s in inv.read_text('utf8').splitlines()}
    assert package.hashes(game)==dict(files,SHA256SUMS=receipt['inventorySha256'])
    data=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],steps=STEPS,sheets={})
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as folder,sync_playwright() as pw:
        work=Path(folder)
        with package.local_game(work,game,package.environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            data['chrome']=browser.version
            for team in ('cyan','amber'):
                for slot,duration,capacity in [(18,950,10),(31,920,11)]:
                    with browser.new_page(viewport=dict(width=960,height=540),reduced_motion='no-preference') as page:
                        page.goto(f'http://127.0.0.1:{server.port}/health')
                        page.evaluate(OPEN)
                        data['worldRevision']=page.evaluate(LOAD,'gyumri')
                        bg=b64decode(page.evaluate(SCENE))
                        if 'scene' not in data:
                            data['scene']=sha256(bg).hexdigest()
                            (out/'scene.webp').write_bytes(bg)
                        result=page.evaluate(DRAW,dict(slot=slot,team=team,steps=STEPS,sizes=SIZES,
                                                       duration=duration,capacity=capacity))
                    raw=b64decode(result.pop('encoded'))
                    name=f'{team}-{slot}.webp'
                    (out/name).write_bytes(raw)
                    data['sheets'][name]=dict(digest=sha256(raw).hexdigest(),rows=result['rows'])
                    print(name,[(r['w'],min(r['offsets']),sum(bool(c) for m,c in r['offsets'])) for r in result['rows']])
    (out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and a new destination outside the game.')
    run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out)
