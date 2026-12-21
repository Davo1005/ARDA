"""Check worker cancellation, first-draw races and unavailable foreground workers in Chrome."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from playwright.sync_api import sync_playwright
import verify_web_package as package


PROBE = """async ({mode,expanded,allFirearms})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {deviceTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const view=new HeldDeviceView(),canvas=document.createElement('canvas');
  canvas.width=640; canvas.height=360;
  document.body.replaceChildren(canvas);
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const check=(ok,message)=>{if(!ok)throw Error(mode+' '+message)};
  const wait=async test=>{
    const until=performance.now()+15000;
    while(!test()){
      check(performance.now()<until,'timed out');
      await new Promise(resolve=>setTimeout(resolve,10));
    }
  };
  const RealWorker=Worker, calls=[],held=[];
  let created=0,closed=0,failures=0,writes=0;
  const put=CanvasRenderingContext2D.prototype.putImageData;
  CanvasRenderingContext2D.prototype.putImageData=function(...args){
    writes++;
    return put.apply(this,args);
  };
  window.Worker=function(url,options){
    if(url.pathname.endsWith('/reload-worker.js'))throw Error('isolate first draw');
    check(url.pathname.endsWith('/equip-worker.js'),'worker URL');
    const number=++created;
    if(mode==='blocked')throw new DOMException('Worker unavailable','SecurityError');
    const worker=new RealWorker(mode==='missing'?'/absent-worker.js':url,options);
    const terminate=worker.terminate.bind(worker),post=worker.postMessage.bind(worker);
    worker.terminate=()=>{closed++;terminate()};
    worker.postMessage=data=>{calls.push([number,data.team,data.slot,data.scale]);post(data)};
    worker.addEventListener('error',event=>{failures++;event.preventDefault()});
    worker.addEventListener('message',event=>{
      if(number===1 && held.length===0 && (mode==='late'||mode==='racing')){
        event.stopImmediatePropagation();
        held.push(worker.onmessage.bind(worker,event));
      }
    });
    return worker;
  };
  const slots=[19,35,18,33,27];
  if(expanded||allFirearms)slots.push(24,26,30,25);
  if(allFirearms)slots.push(20,21,22,23,28,29,31,32,34);
  function person(slot,team='amber'){
    const tile=deviceTiles[slot-1];
    const equippedSkinIdsBySlot=Object.fromEntries(slots.map(s=>{
      const key=deviceTiles[s-1].key;
      return [s,team==='amber'?finishFamily(key).finishes[0].id:key+'-base'];
    }));
    return {id:'T',modelId:'fitter',team,deviceKey:tile.key,activeSlot:slot,
      spawnSequence:1,pulseSequence:0,x:0,y:0,z:0,grounded:true,lastLongUse:null,
      equippedSkinIdsBySlot,activeSkinId:equippedSkinIdsBySlot[slot]};
  }
  const draw=(slot,team)=>{
    const p=person(slot,team);
    view.observe(null,0);
    const kick=view.observe(p,500);
    return view.frame(ctx,p,500,1,kick).sprite;
  };
  if(mode==='partial'){
    // Leave the desired starter as the oldest entry in a nearly full cache.
    // Reusing it must survive loading the remaining amber loadout.
    const starter=draw(19);
    for(const slot of slots)draw(slot,'cyan');
    const oldWrites=writes;
    view.prepareLoadout(person(19),canvas,true);
    await wait(()=>closed===1);
    check(draw(19)===starter,'active starter evicted');
    check(oldWrites===slots.length+1,'initial population');
    writes-=oldWrites-1;
  }else if(mode==='late'){
    view.prepareLoadout(person(35,'cyan'),canvas,false);
    await wait(()=>held.length);
    view.prepareLoadout(null);
    view.prepareLoadout(person(35),canvas,true);
    held[0]();
    await wait(()=>closed===2);
    check(writes===slots.length-1 && calls.length===slots.length,'stale pixels');
  }else if(mode!=='baseline'){
    view.prepareLoadout(person(19),canvas,false);
    if(mode==='racing'){
      await wait(()=>held.length);
      const early=draw(19);
      held[0]();
      await wait(()=>closed===1);
      check(draw(19)===early && writes===slots.length,'first draw replaced');
    }else if(mode==='missing'){
      await wait(()=>closed===1);
      check(failures===1,'worker failure');
    }else check(created===1,'blocked');
  }
  const prepared=writes,hashes=[];
  for(const slot of slots){
    const {surface}=draw(slot);
    const pixels=surface.getContext('2d').getImageData(0,0,surface.width,surface.height).data;
    const digest=await crypto.subtle.digest('SHA-256',pixels);
    hashes.push(Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join(''));
  }
  check(writes===slots.length,'expected one surface per slot');
  view.prepareLoadout(person(35),canvas,false);
  check(created===(mode==='late'?2:mode==='baseline'?0:1),'redundant preparation');
  return {created,closed,failures,calls,prepared,writes,hashes};
}"""


def run(game, output, expanded=False, all_firearms=False):
    data = {'server': package.sha((game/package.DLL).read_bytes())}
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(channel='chrome') as browser:
            modes = ['baseline', 'late', 'racing', 'blocked', 'missing']
            if all_firearms:
                modes.append('partial')
            for mode in modes:
                page = browser.new_page()
                page.goto(f'http://127.0.0.1:{server.port}/health')
                data[mode] = page.evaluate(PROBE, dict(mode=mode,expanded=expanded,allFirearms=all_firearms))
                assert data[mode]['hashes'] == data['baseline']['hashes']
                page.close()
                print(mode, data[mode]['calls'])
    with output.open('x', encoding='utf8', newline='\n') as report:
        json.dump(data, report, indent=2)
        report.write('\n')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--expanded',action='store_true',help='Test the nine-slot Escapement queue')
    parser.add_argument('--all-firearms',action='store_true',help='Check all 17 firearms and the primary knife')
    args = parser.parse_args()
    package.require(__debug__ and not args.output.exists(), 'Enable assertions and use a new output file')
    run(args.game.resolve(), args.output.resolve(), args.expanded, args.all_firearms)
