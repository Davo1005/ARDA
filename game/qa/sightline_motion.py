"""Measure first-person carry on the extracted player, then exercise a real two-seat room."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright
from goldspoke_checks_masks import OPEN
from prismline_art import LOAD
import stride_match
import verify_web_package as package


# Keep the camera fixed at Coalclay C1. Only the foreground receives the
# scripted movement flags. The separate keyboard test uses the real camera.
REPLAY = """async reference => {
  const {HeldDeviceView} = await import('/loadout-view.js');
  const {playableTiles,isFirearm} = await import('/assets/loadout/ui/device-tiles.js');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const check = (ok,why) => { if (!ok) throw Error(why); };
  const canvas = document.createElement('canvas');
  const w = canvas.width = 960, h = canvas.height = 540;
  const ctx = canvas.getContext('2d',{willReadFrequently:true});
  const player = {id:'C1',team:'cyan',modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,
    yaw:Math.PI/2,pulseSequence:0,landingSequence:0,grounded:true,lastLongUse:null};
  view.canvas.style.cssText='width:960px;height:540px;display:block';
  view.render(player,[],player.yaw,1000,false,[],[],[],null);
  const shots = {}, rows = [];
  const held = new HeldDeviceView();
  let transform;
  const draw = ctx.drawImage.bind(ctx);
  ctx.drawImage = (...args) => { transform = ctx.getTransform(); draw(...args); };
  for (const {slot,key} of playableTiles) {
    const gun = isFirearm(slot);
    const idle = {...player,activeSlot:slot,deviceKey:key,longAmmo:gun?
      {capacity:12,loaded:5,reserve:24,reloading:false,reloadRemainingMs:0,reloadDurationMs:1200}:null};
    const run = {...idle,sprinting:true}, low = {...idle,crouching:true};
    const air = {...idle,grounded:false,y:.42}, ground = {...idle,landingSequence:1};
    const reset = () => held.observe(null,0);
    const frame = (p,t,tag) => {
      const kick = held.observe(p,t);
      const f = held.frame(ctx,p,t,1,kick);
      ctx.clearRect(0,0,w,h);
      transform = null;
      held.draw(ctx,p,t,1,kick,f);
      check(transform && ctx.getTransform().isIdentity && ctx.globalAlpha===1,'canvas '+slot);
      const {a,b,c,d,e,f:dy} = transform;
      const pose = [f.x,f.y,a,b,c,d,e,dy].map(v=>+v.toFixed(5)).join(',');
      if (tag) {
        const bytes=ctx.getImageData(w/2-9,h/2-9,18,18).data;
        check(!bytes.some((v,i)=>i%4===3 && v),'reticle '+slot+' '+tag);
        const x=w/2,y=h/2;
        const rgba=ctx.getImageData(x,y,x,y).data;
        check(rgba.some((v,i)=>i%4===3&&v>180),'missing '+slot+' '+tag);
        if (!reduced && ((slot===19 && ['idle','run','low','air','land','settled'].includes(tag)) ||
          (tag==='run' && [27,33,35].includes(slot)))) {
          ctx.globalCompositeOperation='destination-over';
          draw(view.canvas,0,0);
          ctx.globalCompositeOperation='source-over';
          shots[slot+'-'+tag]=canvas.toDataURL('image/webp',.94);
        }
      }
      return {pose,f,kick};
    };
    reset();
    const rest=frame(idle,0,'idle').pose;
    check(frame(run,10).pose===rest,'sprint entry');
    const mid=frame(run,78).pose;
    const sprint=frame(run,190,'run').pose;
    check(frame(low,200).pose===sprint,'crouch entry');
    const crouch=frame(low,360,'low').pose;
    frame(idle,370);
    check(frame(idle,600).pose===rest,'stand');
    check(frame(air,610).pose===rest,'jump entry');
    const jump=frame(air,695,'air').pose;
    const drop=frame(air,970,'drop').pose;
    check(frame(ground,1020).pose===drop,'landing entry');
    const dip=frame(ground,1092,'land').pose;
    const settle=frame(ground,1320,'settled').pose;
    check(settle===rest && frame(ground,1630).pose===rest,'landing replay');
    const poses=new Set([rest,mid,sprint,crouch,jump,drop,dip]).size;
    check(poses===(reference||reduced?1:7),'postures '+slot+' '+poses);
    reset();
    frame(idle,0);
    frame(run,10);
    for(let t=11;t<78;t+=2) frame(run,t);
    check(frame(run,78).pose===mid && frame(low,78).pose===mid,'interrupted run');
    frame(air,220);
    const short=frame(air,255).pose;
    check(frame(ground,255).pose===short,'short hop');
    frame(ground,293);
    check(frame({...idle,spawnSequence:2},310).pose===rest,'respawn');
    frame(air,320);
    check(frame({...ground,id:'A1'},372).pose===rest,'new player');
    reset();
    check(frame(ground,500).pose===rest,'return');
    const errors=[];
    if (gun) {
      for (const [target,delay] of [[run,200],[low,200],[air,85],[ground,72]]) {
        reset();
        frame(idle,0);
        if(target===ground) frame(air,1);
        frame(target,350);
        const fired={...target,pulseSequence:1,lastLongUse:{sourceId:idle.id,slot,pulseSequence:1,
          outcome:'miss',x:0,y:1,z:8}};
        const {f,kick}=frame(fired,350+delay);
        const [u,v]=f.sprite.longTip;
        const tip=transform.transformPoint({x:f.x+u*f.unit/f.sprite.scale,y:f.y+v*f.unit/f.sprite.scale});
        const focal=650, zoom=1+.016*kick, cam={x:0,z:0};
        ctx.save();
        ctx.translate(w*(1-zoom)/2,0);
        ctx.scale(zoom,zoom);
        const origin=held.takeCarrierOrigin(ctx,f,cam,0,1,focal);
        check(origin && !held.takeCarrierOrigin(ctx,f,cam,0,1,focal),'one launch');
        const [x,y,z]=origin.from;
        const image=ctx.getTransform().transformPoint({x:w/2+x*focal/z,y:h/2-(y-1)*focal/z});
        ctx.restore();
        const error=Math.hypot(image.x-tip.x,image.y-tip.y);
        check(error<.001,'launch '+slot+' '+error);
        errors.push(error);
      }
    }
    rows.push({slot,poses,errors});
  }
  check(rows.length===21,'slot count');
  return {rows,shots};
}"""


def run(game,out,reference):
    out.mkdir(parents=True,exist_ok=False)
    data={'server':package.sha((game/package.DLL).read_bytes()),
          'client':package.sha((game/'wwwroot/loadout-view.js').read_bytes()),'captures':{}}
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server:
            url='http://127.0.0.1:'+str(server.port)
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                data['chrome']=browser.version
                for motion in ('no-preference','reduce'):
                    page=browser.new_page(viewport=dict(width=960,height=540),reduced_motion=motion)
                    page.goto(url+'/health')
                    page.evaluate(OPEN)
                    data['mapRevision']=page.evaluate(LOAD,'gyumri')
                    result=page.evaluate(REPLAY,reference)
                    page.close()
                    errors=[e for r in result['rows'] for e in r['errors']]
                    assert len(errors)==68
                    data[motion]=dict(poses={r['slot']:r['poses'] for r in result['rows']},
                                      launches=len(errors),maxTipErrorPx=max(errors))
                    for key,uri in result['shots'].items():
                        assert uri.startswith('data:image/webp;base64,')
                        picture=b64decode(uri.split(',')[1])
                        (out/(key+'.webp')).write_bytes(picture)
                        data['captures'][key]=sha256(picture).hexdigest()
                if not reference:
                    data['room']=stride_match.run(browser,url,work)
    (out/'checks.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print('Verified 21 weapons in both motion settings and 136 projected shot origins.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    package.require(__debug__,'Enable assertions')
    run(args.game.resolve(),args.out,args.reference)
