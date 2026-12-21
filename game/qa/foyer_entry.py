"""Check the optional return hint against the local, authoritative hand renderer."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
import verify_web_package as package


PROBE = """async ({team,scale,paint})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const {heldBlade}=await import('/assets/arda/devices/held-blade.js');
  const {playableTiles,knifeSlot}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const view=new HeldDeviceView();
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const ctx=document.createElement('canvas').getContext('2d');
  ctx.canvas.width=scale===720?1280:640;
  ctx.canvas.height=ctx.canvas.width*9/16;
  const transferred=new WeakSet(),surfaces=new WeakSet();
  const put=CanvasRenderingContext2D.prototype.putImageData;
  CanvasRenderingContext2D.prototype.putImageData=function(image,...args){
    if(transferred.has(image.data.buffer))surfaces.add(this.canvas);
    return put.call(this,image,...args);
  };
  let calls=0,finished=0;
  window.Worker=class extends Worker{
    constructor(url,options){
      super(url,options);
      this.equip=url.pathname.endsWith('/equip-worker.js');
      if(this.equip)this.addEventListener('message',({data})=>{
        if(data?.image?.pixels)transferred.add(data.image.pixels.buffer);
      });
    }
    postMessage(data,...args){
      if(this.equip){
        check(Object.keys(data).sort().join(',')==='scale,skin,slot,support,team','worker fields');
        calls++;
      }
      super.postMessage(data,...args);
    }
    terminate(){
      if(this.equip)finished++;
      super.terminate();
    }
  };
  async function hash(canvas){
    const bytes=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
    const digest=await crypto.subtle.digest('SHA-256',bytes);
    return [...new Uint8Array(digest)].map(n=>n.toString(16).padStart(2,'0')).join('');
  }
  const samples=[];
  for(const {slot,key} of playableTiles){
    const skin=paint?finishFamily(key).finishes[0].id:null;
    const player={id:'A',modelId:'fitter',team,deviceKey:key,activeSlot:slot,
      activeSkinId:skin,spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true};
    const hint=view.handHint(player,ctx.canvas);
    check(hint.skin===skin&&hint.slot===slot&&hint.scale===scale,'hint '+slot);
    view.prepareEntry({...hint,team});
    const end=performance.now()+12000;
    while(finished<samples.length+1){
      check(performance.now()<end,'worker completion '+slot);
      await new Promise(resolve=>setTimeout(resolve,8));
    }
    view.observe(null,0);
    const kick=view.observe(player,10),{sprite}=view.frame(ctx,player,10,1,kick);
    check(surfaces.has(sprite.surface)&&sprite.scale===scale,'no worker surface '+slot);
    const render=slot>=knifeSlot?heldBlade:heldFirearm;
    const reference=render(selectedProp(slot,skin),slot,team,scale);
    const digest=await hash(sprite.surface);
    check(digest===await hash(reference.surface),'sprite '+slot);
    samples.push({slot,id:skin??key+'-base',digest});
  }
  check(samples.length===21&&calls===21&&finished===21,'job count');
  return {team,scale,paint,calls,finished,samples};
}"""


SESSION = """async ()=>{
  const {initGameReconnect}=await import('/game-reconnect.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  let record,selection;
  const storage={getItem:()=>record, setItem:(_,value)=>record=value, removeItem:()=>record=undefined};
  const open=()=>{
    const button=document.createElement('button');
    const reconnect=initGameReconnect({storage,button,status:document.createElement('div'),
      join:async data=>{selection=data}});
    return {button,reconnect};
  };
  const hint={slot:30,scale:720,skin:'galil-ar-rain-tapir'};
  const welcome={room:'A',team:'cyan',returnProof:'fixture',roomConfig:{world:'harbor',teamSize:1}};
  const player={name:'Visitor',modelId:'fitter'};
  const first=open().reconnect;
  first.joined(welcome,player);
  first.rememberHand(hint);
  const next=open();
  check(next.reconnect.handHint?.slot===30,'missing hint');
  next.button.click();
  check(selection.team==='cyan'&&!('hand' in selection),'hint entered join fields');
  next.reconnect.joined({...welcome,team:'amber'},player);
  check(!next.reconnect.handHint,'hint survived new welcome');
  next.reconnect.rememberHand(hint);
  next.reconnect.leave();
  check(!record&&!next.reconnect.handHint,'leave');
  next.reconnect.joined(welcome,player);
  next.reconnect.rememberHand(hint);
  next.reconnect.confirmBan();
  check(!record&&!next.reconnect.handHint,'clearing');
  const tasks=[];
  window.Worker=class {
    postMessage(data){tasks.push(data)}
    terminate(){}
  };
  const view=new HeldDeviceView();
  for(const bad of [{},{...hint,team:'cyan',slot:0},{...hint,team:'amber',scale:4096},{...hint,team:'wrong'}])
    view.prepareEntry(bad);
  check(tasks.length===4&&tasks.every(t=>t.slot===19&&t.skin===null),'invalid hint');
  view.prepareEntry({...hint,team:'cyan',skin:'unknown'});
  check(tasks[4].slot===30&&tasks[4].skin===null,'invalid finish');
  return {invalidHints:4,unknownFinish:true,leave:true,cleared:true,separateJoinFields:true};
}"""


def run(game, output):
    data = dict(server=package.sha((game/package.DLL).read_bytes()), cases=[])
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(channel='chrome') as browser:
            page = browser.new_page()
            page.goto(f'http://127.0.0.1:{server.port}/health')
            data['session'] = page.evaluate(SESSION)
            data['chrome'] = browser.version
            page.close()
            for team in ('cyan','amber'):
                for scale in (720,512):
                    for paint in (False,True):
                        page = browser.new_page()
                        page.goto(f'http://127.0.0.1:{server.port}/health')
                        case = page.evaluate(PROBE,dict(team=team,scale=scale,paint=paint))
                        page.close()
                        data['cases'].append(case)
                        print(team,scale,paint,case['calls'],flush=True)
    with output.open('x',encoding='utf8',newline='\n') as dest:
        json.dump(data,dest,indent=2)
        dest.write('\n')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    package.require(__debug__ and not args.output.exists(), 'Enable assertions and use a new output file')
    run(args.game.resolve(),args.output.resolve())
