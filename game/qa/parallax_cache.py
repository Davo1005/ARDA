"""Check the idle, immediate and failed worker paths against the same game views."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
import verify_web_package as package


RUN = """async ({mode,reference})=>{
  const calls=[],responses=[];
  let writes=0,created=0,failures=0;
  const check=(ok,msg)=>{if(!ok)throw Error(mode+' '+msg)};
  const put=CanvasRenderingContext2D.prototype.putImageData;
  CanvasRenderingContext2D.prototype.putImageData=function(...args){
    writes++;
    return put.apply(this,args);
  };
  const RealWorker=Worker;
  window.Worker=function(url,options){
    created++;
    if(mode==='blocked')throw new DOMException('Worker blocked','SecurityError');
    check(new URL(url).pathname.endsWith('/reload-worker.js'),'unknown worker');
    const worker=new RealWorker(mode==='offline'?'/missing-worker.js':url,options);
    const post=worker.postMessage.bind(worker);
    worker.postMessage=(data,...rest)=>{calls.push(data.skinId);post(data,...rest)};
    worker.addEventListener('message',()=>responses.push(writes));
    worker.addEventListener('error',e=>{e.preventDefault();failures++});
    return worker;
  };
  const wait=async condition=>{
    const end=performance.now()+8000;
    while(!condition()){
      check(performance.now()<end,'worker timeout '+calls.length+'/'+responses.length);
      await new Promise(resolve=>setTimeout(resolve,8));
    }
  };
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {deviceTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const view=new HeldDeviceView(),c=document.createElement('canvas');
  c.width=960; c.height=540;
  const ctx=c.getContext('2d',{willReadFrequently:true});
  let time=0;
  function frame({slot,id},reloading){
    time+=2200;
    const p={id:'A',modelId:'fitter',team:slot===19?'cyan':'amber',activeSlot:slot,
      activeSkinId:id,deviceKey:deviceTiles[slot-1].key,spawnSequence:1,pulseSequence:0,
      lastLongUse:null,x:0,y:0,z:0,grounded:true,longAmmo:{capacity:12,loaded:8,reserve:9,
        reloading,reloadDurationMs:1000,reloadRemainingMs:reloading?690:0}};
    const kick=view.observe(p,time),f=view.frame(ctx,p,time,1,kick);
    ctx.clearRect(0,0,c.width,c.height);
    view.draw(ctx,p,time,1,kick,f);
    return f.sprite;
  }
  const rows=[];
  function reload(row,expected){
    const start=writes;
    const sprite=frame(row,true);
    check(writes-start===expected,'unexpected layer build '+row.id+' '+(writes-start));
    const rgba=ctx.getImageData(368,135,592,405).data;
    let hash=2166136261;
    for(const n of rgba)hash=Math.imul(hash^n,16777619);
    check((hash>>>0)===row.hashes[2],'pixel mismatch '+row.id);
    rows.push([row.id,hash>>>0]);
    return sprite.reloadLayers();
  }
  if(mode==='async'){
    for(const row of reference){
      view.observe(null,0);
      frame(row,false);
      const start=writes;
      await wait(()=>responses.length>rows.length);
      check(writes===start+3,'incomplete worker reply');
      reload(row,0);
    }
    check(calls.length===22&&responses.length===22,'finish coverage');
  }else if(mode==='swap'){
    const [a,b,c]=[reference[0],reference[11],reference[12]];
    frame(a,false);
    const immediate=reload(a,3);
    frame(b,false);
    frame(c,false);
    await wait(()=>responses.length===2);
    reload(c,0);
    check(reload(a,0)===immediate,'late reply replaced an active layer');
    check(calls.length===2,'superseded request');
    frame(b,false);
    await wait(()=>responses.length===3);
    reload(b,0);
    check(calls[0]===a.id.split('-base')[0]&&calls[1]===c.id&&calls[2]===b.id.split('-base')[0],'wrong dispatch');
  }else{
    for(const row of [reference[1],reference[11]]){
      frame(row,false);
      if(mode==='offline')await wait(()=>failures===1);
      reload(row,3);
      frame(row,false);
      reload(row,0);
    }
    check(!responses.length,'invalid worker reply');
  }
  check(created===1,'unexpected worker count');
  return {created,calls,responses:responses.length,failures,rows};
}"""


def run(game, output, reference=None):
    reference = reference or Path(__file__).resolve().parents[1]/'verification/arda-worlds/breech/finishes.json'
    expected = json.loads(reference.read_bytes())['no-preference']
    data = {'server': package.sha((game/package.DLL).read_bytes())}
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server:
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
                for mode in ('async', 'swap', 'blocked', 'offline'):
                    page = browser.new_page(reduced_motion='no-preference')
                    page.goto(f'http://127.0.0.1:{server.port}/health')
                    data[mode] = page.evaluate(RUN, dict(mode=mode, reference=expected))
                    print(mode, len(data[mode]['rows']), 'matching frames')
                    page.close()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf8', newline='\n') as report:
        json.dump(data, report, indent=2)
        report.write('\n')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--finishes',type=Path,help='Breech finish report for the selected artwork')
    args = parser.parse_args()
    package.require(__debug__ and not args.output.exists(), 'Enable assertions and use a new output file')
    run(args.game.resolve(), args.output.resolve(), args.finishes)
