"""Check projected image borders through sprint, jump and brace transitions during a reload."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
import filament_edges
import verify_web_package as package

SIZES=[[640,360],[960,540],[2560,1080]]
PATHS=['jump','brace','sprint']
DRAW="""async ({profiles,sizes,paths})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
  const rims=new WeakMap(),records=[];
  function edge(surface){
    if(rims.has(surface))return rims.get(surface);
    const {width:w,height:h}=surface,src=surface.getContext('2d'),points=[];
    for(const [x,y,a,b] of [[0,0,w,1],[0,h-1,w,1],[0,1,1,h-2],[w-1,1,1,h-2]]){
      const rgba=src.getImageData(x,y,a,b).data;
      for(let i=0;i<a*b;i++)if(rgba[4*i+3]>=96)points.push([x+i%a,y+Math.floor(i/a)]);
    }
    rims.set(surface,points);return points;
  }
  let draws,penetration;
  // Sample the actual matrix of each submitted layer without copying the frame.
  ctx.drawImage=(surface,x,y,sx,sy)=>{
    const m=ctx.getTransform();
    draws++;
    for(const [a,b] of edge(surface)){
      const u=x+a*sx/surface.width,v=y+b*sy/surface.height;
      const px=m.a*u+m.c*v+m.e,py=m.b*u+m.d*v+m.f;
      const inside=Math.min(px,py,canvas.width-px,canvas.height-py);
      if(inside>penetration)penetration=inside;
    }
  };
  for(const [w,h] of sizes){
    canvas.width=w;canvas.height=h;
    for(const [index,[capacity,duration]] of profiles.entries()){
      const slot=index+18,{key}=playableTiles.find(tile=>tile.slot===slot);
      for(const team of ['cyan','amber'])for(const path of paths){
        const view=new HeldDeviceView();
        const base={id:'A',team,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:key+'-base',
          spawnSequence:1,pulseSequence:0,lastLongUse:null,y:0};
        function frame(ms){
          const active=ms>=0&&ms<duration,t=ms+400;
          const elapsed=Math.max(0,ms);
          const jumped=path==='jump'&&ms>=100,landed=jumped&&ms>=460;
          const crouching=path==='brace'?ms>=240&&ms<620:path==='sprint'&&ms<180;
          const longAmmo={capacity,loaded:ms>=duration?capacity:4,reserve:ms>=duration?capacity+4:capacity*2,
            reloading:active,reloadDurationMs:duration,reloadRemainingMs:active?duration-elapsed:0,
            reloadStartedSequence:Number(ms>=0),reloadCompletedSequence:Number(ms>=duration),emptySequence:0};
          const p={...base,longAmmo,sprinting:!crouching,crouching,grounded:!jumped||landed,
            landingSequence:Number(landed),x:t*.004,z:(team==='cyan'?1:-1)*t*.003};
          const kick=view.observe(p,t),f=view.frame(ctx,p,t,1,kick);
          penetration=0;draws=0;
          view.draw(ctx,p,t,1,kick,f);
          if(!ctx.getTransform().isIdentity||![1,3].includes(draws))throw Error('unexpected render');
        }
        for(let ms=-400;ms<0;ms+=20)frame(ms);
        const hits=[];
        let samples=0,split=0;
        for(let ms=0;ms<duration;ms+=20){
          frame(ms);samples++;split+=Number(draws===3);
          if(penetration>2)hits.push([ms,Math.round(1000*penetration)]);
        }
        frame(duration);
        if(draws!==1||penetration>2)throw Error('unsettled weapon '+slot);
        records.push({slot,team,w,path,samples,split,hits});
      }
    }
  }
  return records;
}"""


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert package.hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                                      SHA256SUMS=receipt['inventorySha256'])
    with TemporaryDirectory() as folder,sync_playwright() as pw:
        work=Path(folder)
        with package.local_game(work,game,package.environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            page=browser.new_page(viewport=dict(width=960,height=540),reduced_motion='no-preference')
            page.goto(f'http://127.0.0.1:{server.port}/health')
            records=page.evaluate(DRAW,dict(profiles=filament_edges.PROFILES,sizes=SIZES,paths=PATHS))
            report=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,records=records)
    with out.open('xb') as stream:
        stream.write((json.dumps(report,indent=2)+'\n').encode())
    print(len(records),sum(x['samples'] for x in records),sum(len(x['hits']) for x in records),
          sorted({x['slot'] for x in records if x['hits']}))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and an unused file outside the installation.')
    run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out)
