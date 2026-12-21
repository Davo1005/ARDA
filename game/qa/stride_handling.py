"""Replay authoritative-shaped weapon states in both published clients and capture Glaze Circuit."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/stride/handling'
LABEL = {'18': 'sidearm', '19': 'rifle', '27': 'precision', 'scope': 'scope'}


STATE = """async () => {
  const {HeldDeviceView} = await import('/loadout-view.js');
  const {LongEmitterFeedback} = await import('/long-emitter-feedback.js');
  const {playableTiles,isFirearm} = await import('/assets/loadout/ui/device-tiles.js');
  const view = new HeldDeviceView();
  const ctx = document.createElement('canvas').getContext('2d', {willReadFrequently:true});
  const w = ctx.canvas.width = 640, h = ctx.canvas.height = 360;
  const assert = (ok,why) => { if (!ok) throw Error(why); };
  const stamp = (slot,pulse=0,ammo={},patch={}) => ({
    id:'self',modelId:'fitter',team:'cyan',activeSlot:slot,x:0,y:0,z:0,yaw:0,
    spawnSequence:1,pulseSequence:pulse,lastLongUse:null,grounded:true,
    longAmmo:!isFirearm(slot)?null:{
      capacity:12,loaded:5,reserve:24,reloading:false,reloadRemainingMs:0,reloadDurationMs:1200,
      emptySequence:0,reloadStartedSequence:0,reloadCompletedSequence:0,...ammo
    },...patch
  });
  const strike = (slot,pulse=1) => stamp(slot,pulse,{loaded:4},{lastLongUse:{
    sourceId:'self',slot,pulseSequence:pulse,outcome:'hit',targetId:'rival',x:0,y:1,z:8
  }});
  const reloading = (slot,remaining=1200,duration=1200) => stamp(slot,0,{
    reloading:true,reloadRemainingMs:remaining,reloadDurationMs:duration,reloadStartedSequence:1
  });
  const reset = () => view.observe(null,0);
  function frame(player,t) {
    const kick=view.observe(player,t);
    const f=view.frame(ctx,player,t,1,kick);
    ctx.clearRect(0,0,w,h);
    view.draw(ctx,player,t,1,kick,f);
    assert(ctx.getTransform().isIdentity && ctx.globalAlpha===1,'leaked canvas transform');
    return {kick,f};
  }
  async function pixels(player,t) {
    frame(player,t);
    const bytes=ctx.getImageData(0,0,w,h).data;
    for(let y=h/2-8;y<h/2+8;y++)for(let x=w/2-8;x<w/2+8;x++)
      assert(!bytes[(y*w+x)*4+3],'reticle covered');
    assert(bytes.some((v,i)=>i%4===3 && v>128),'missing sprite');
    const digest=await crypto.subtle.digest("SHA-256",bytes);
    return Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
  }
  function launch(player,t) {
    const {f,kick}=frame(player,t);
    const focal=400, zoom=1+.016*kick;
    ctx.save();
    ctx.translate(w*(1-zoom)/2,0);
    ctx.scale(zoom,zoom);
    const receipt=view.takeCarrierOrigin(ctx,f,{x:0,z:0},0,1,focal);
    assert(!view.takeCarrierOrigin(ctx,f,{x:0,z:0},0,1,focal),'duplicate launch');
    ctx.restore();
    if(!receipt)return {kick};
    const [x,y,z]=receipt.from;
    const [u,v]=f.sprite.longTip, scale=f.unit/f.sprite.scale;
    const error=Math.hypot(w/2+x*focal/z*zoom-(f.x+scale*u),
      (h/2-(y-1)*focal/z)*zoom-(f.y+scale*v));
    return {kick,error};
  }
  const rows=[];
  for (const {slot,key} of playableTiles) {
    reset();
    const idle=stamp(slot);
    const rest=await pixels(idle,0);
    const row={slot,key,rest};
    rows.push(row);
    if (!isFirearm(slot)) {
      const equip=stamp(19);
      reset();
      view.observe(equip,0);
      const draw=await pixels(idle,5);
      const blade=view.frame(ctx,idle,5,1,0).sprite.blade;
      const animates=blade && !matchMedia('(prefers-reduced-motion: reduce)').matches;
      assert((draw!==rest)===!!animates,'knife draw '+slot);
      row.preserved=await pixels(idle,150)===rest;
      continue;
    }
    const fire=strike(slot);
    const accepted=launch(fire,100);
    assert(accepted.error<.001,'tip '+slot+' '+accepted.error);
    row.tipError=accepted.error;
    row.peak=view.observe(fire,140);
    row.recovery=[180,220,260,300,340].map(t=>+view.observe(fire,t).toFixed(4));
    assert(await pixels(fire,355)===rest,'recovery '+slot);
    const repeated=launch(fire,360);
    assert(repeated.kick===0 && repeated.error===undefined,'duplicate');
    view.observe(idle,400);
    row.staleShot=!!launch(fire,450).kick;
    reset();
    view.observe(idle,0);
    row.reload=await pixels(reloading(slot,600),100);
    row.seat=await pixels(reloading(slot,456),244);
    const complete=stamp(slot,0,{loaded:12,reserve:17,reloadCompletedSequence:1});
    assert(await pixels(complete,700)===rest,'completion '+slot);
    view.observe(reloading(slot,1200),800);
    const knife=stamp(35);
    view.observe(knife,900);
    row.draw=await pixels(idle,905);
    assert(await pixels(idle,1150)===rest,'interrupt '+slot);
    const dry=stamp(slot,0,{loaded:0,reserve:0,emptySequence:1});
    row.empty=await pixels(dry,1200);
    assert(await pixels(dry,1325)===rest,'dry repeat');
    view.observe(idle,1330);
    row.staleEmpty=await pixels(dry,1341)!==rest;
    const auto=reloading(slot);
    auto.longAmmo.loaded=0;
    auto.longAmmo.emptySequence=2;
    row.auto=await pixels(auto,1400);
    assert(await pixels({...idle,spawnSequence:2},1425)===rest,'spawn leak');
    reset();
    assert(await pixels(complete,0)===rest,'rejoin leak');
    reset();
    view.observe(knife,0);
    const rapid=launch(fire,5);
    assert(rapid.error<.001,'rapid swap broke tip '+slot);
    row.tipError=Math.max(row.tipError,rapid.error);
    // Recover from an interrupted reload with no lingering pose on the new weapon.
    reset();
    view.observe(reloading(slot,600),0);
    const swapped=await pixels(knife,30);
    reset();
    // Compare the same instant of two draws, with and without a prior reload.
    view.observe(idle,0);
    assert(swapped===await pixels(knife,30),'knife inherits reload '+slot);
    const settled=await pixels(knife,175);
    reset();
    assert(settled===await pixels(knife,175),'knife never settled '+slot);
    const tests=[];
    for(const rate of [30,60,144]){
      reset();
      view.observe(idle,0);
      const reload=reloading(slot);
      for(let i=0;i*1000/rate<600;i++)view.observe(reload,100+i*1000/rate);
      tests.push(await pixels(reload,700));
    }
    row.fixedStep=tests.every(d=>d===row.reload);
    reset();
    const fast=reloading(slot,800,800);
    view.observe(fast,0);
    row.durationScaled=(await pixels(fast,400))===row.reload;
  }
  reset();
  view.observe(stamp(19),0);
  // A Gun Game stage change can pair the credited hit with the NEXT equipped slot.
  const promotion={...strike(19),activeSlot:18};
  Object.assign(promotion.lastLongUse,{weaponId:'m4a4',skinId:'m4a4-base'});
  const swap=launch(promotion,10);
  const events=[];
  const hud=new LongEmitterFeedback(()=>[0,1,0]);
  const updated=(player,index,other=stamp(19),roundId=1)=>{
    const sound={play:(cue,info)=>events.push([index,cue,info.id,info.activeSlot])};
    hud.update({players:[player,{...other,id:'peer'}],phase:'playing',roundId},'self',sound,index*50);
  };
  const dry=slot=>stamp(slot,0,{loaded:0,reloading:true,emptySequence:1});
  const seated=slot=>stamp(slot,0,{loaded:12,emptySequence:1,reloadCompletedSequence:1});
  [stamp(19),dry(19),seated(19),seated(19),stamp(18),dry(18),seated(18),
    stamp(35),seated(19),stamp(19),seated(19)].forEach((p,i)=>updated(p,i));
  updated({...seated(19),spawnSequence:2},11,seated(19),2);
  updated({...seated(19),spawnSequence:2},12,stamp(18),2);
  updated({...seated(19),spawnSequence:2},13,dry(18),2);
  updated({...seated(19),spawnSequence:2},14,seated(18),2);
  hud.reset();
  updated(stamp(19),15);
  updated(promotion,16);
  const promotionTrace=hud.shots.length===1 && hud.localHitAt===-Infinity;
  const oldMagazine={emptySequence:2,reloadCompletedSequence:2};
  // A switched-to magazine may legitimately report a nonzero baseline.
  hud.reset();
  updated(stamp(19),17);
  updated(stamp(18,0,oldMagazine),18);
  updated(stamp(18,0,oldMagazine),19);
  return {rows,events,promotionTrace,promotion:{kick:swap.kick,launched:swap.error!==undefined}};
}"""


SCENE = """async () => {
  const {ArenaView}=await import('/arena.js');
  const layout=await (await fetch('/api/arena?world=seoul')).json();
  const canvas=document.createElement('canvas');
  canvas.style.cssText='width:960px;height:540px';
  document.body.append(canvas);
  const arena=new ArenaView(canvas);
  await arena.setArena(layout);
  const pose=(await import('/assets/sector-profiles.js')).approaches.seoul;
  let held=0;
  const draw=arena.heldDevice.draw;
  arena.heldDevice.draw=function(...args){held++;return draw.apply(this,args)};
  function show(slot,now,kind){
    const player={id:"self",activeSlot:slot,team:"cyan",modelId:"fitter",spawnSequence:1,
      ...pose,y:0,pulseSequence:0,lastLongUse:null,grounded:true,
      longAmmo:{loaded:5,reserve:24,capacity:12,emptySequence:0,reloading:kind==="reload",
         reloadRemainingMs:kind==="reload"?600:0,reloadDurationMs:1200,reloadStartedSequence:kind==="reload"?1:0}};
    arena.render(player,[player],pose.yaw,now,true,[],[],[]);
  }
  show(19,0);
  await new Promise(r=>setTimeout(r,300));
  const pics={}, different=[];
  for(const slot of [18,19,27]){
    arena.heldDevice.observe(null,0);
    show(slot,1000);
    const resting=canvas.toDataURL();
    show(slot,1000,"reload");
    if(canvas.toDataURL()!==resting)different.push(slot);
    pics[slot]=canvas.toDataURL('image/jpeg',.92).split(',')[1];
    if(slot===27){
      const count=held;
      arena.scoped=true;
      show(slot,1125,'reload');
      if(held!==count)throw Error("scope leaked overlay");
      pics.scope=canvas.toDataURL('image/jpeg',.92).split(',')[1];
    }
  }
  return {renderer:arena.depot?"WebGL":"Canvas",pics,pose,different};
}"""


def measure(browser, url, *, reduced=False, scene=False):
    page=browser.new_page(reduced_motion='reduce' if reduced else 'no-preference')
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    try:
        page.goto(url.rstrip('/')+'/health')
        result=page.evaluate(SCENE if scene else STATE)
        assert not errors, errors
        return result
    finally:
        page.close()


def compare(rows):
    firearms = [r for r in rows if r['slot'] < 35]
    return {
        'inventory': [r['key'] for r in rows],
        'rest': sha256(''.join(r['rest'] for r in rows).encode()).hexdigest(),
        'knivesUnchanged': sum(r['preserved'] for r in rows if r['slot']>=35),
        'poseChanges': {event: sum(r[event]!=r['rest'] for r in firearms)
                        for event in ('draw','reload','empty','auto')},
        'seatLift': sum(r['seat']!=r['reload'] for r in firearms),
        'differentPeaks': sorted(set(r['peak'] for r in firearms)),
        'staleShots': sum(r['staleShot'] for r in firearms),
        'staleDry': sum(r['staleEmpty'] for r in firearms),
        'maxTipErrorPx': max(r['tipError'] for r in firearms),
        'frameInvariant': sum(r['fixedStep'] for r in firearms),
        'durationScaled': sum(r['durationScaled'] for r in firearms)
    }


def collect(before,after,directory):
    from playwright.sync_api import sync_playwright
    directory.mkdir(exist_ok=True, parents=True)
    result={'scenes':{},'files':{},'states':{}}
    with sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            result['browser']=browser.version
            for side,url in [('before',before),('after',after)]:
                for mode,reduced in [('normal',False),('reduced',True)]:
                    data=measure(browser,url,reduced=reduced)
                    rows=data.pop('rows')
                    data.update(compare(rows))
                    if mode=='normal' and side=='after':
                        result['profiles']={r['key']:[r['peak'],*r['recovery']] for r in rows if 'peak' in r}
                    result['states'][side+'-'+mode]=data
                    print(side,mode,data['poseChanges'],data['staleShots'],data['events'],flush=True)
        for kind,args in [('WebGL',[]),('Canvas',['--disable-webgl'])]:
            with pw.chromium.launch(channel='chrome',args=['--mute-audio',*args]) as browser:
                for side,url in [('before',before),('after',after)]:
                    data=measure(browser,url,scene=True)
                    assert data['renderer']==kind
                    images=data.pop('pics')
                    if kind=='WebGL':
                        for key,name in LABEL.items():
                            blob=b64decode(images[key])
                            filename=side+'-'+name+'.jpg'
                            result['files'][filename]=sha256(blob).hexdigest()
                            (directory/filename).write_bytes(blob)
                    data['scopeHash']=sha256(b64decode(images['scope'])).hexdigest()
                    result['scenes'][side+'-'+kind]=data
                    print(side,kind,data['different'],data['scopeHash'][:10],flush=True)
    (directory/'handling.json').write_text(json.dumps(result,indent=2)+'\n', encoding='utf-8')


def verify(directory):
    report=json.loads((directory/'handling.json').read_text(encoding='utf-8'))
    states=report['states']
    baseline=states['before-normal']
    assert len(set(baseline['inventory']))==21
    local=[[1,'long-empty','self',19],[2,'long-reload-complete','self',19]]
    additional=[[5,'long-empty','self',18],[6,'long-reload-complete','self',18],
                [13,'long-empty','peer',18],[14,'long-reload-complete','peer',18]]
    shot=[[16,'pulse','self',18],[16,'long-hit','self',18]]
    for side in ('before','after'):
        for mode in ('normal','reduced'):
            state=states[side+'-'+mode]
            assert state['inventory']==baseline['inventory'] and state['rest']==baseline['rest']
            assert state['knivesUnchanged']==4 and state['maxTipErrorPx']<.001
            assert state['frameInvariant']==state['durationScaled']==17
            assert state['promotionTrace']
            assert state['events']==local+(additional if side=='after' else [])+shot+(
                [[18,'long-empty','self',18],[18,'long-reload-complete','self',18]] if side=='before' else [])
            assert state['promotion']['launched']==(side=='before')
            changes=17 if side=='after' and mode=='normal' else 0
            assert state['poseChanges']==dict.fromkeys(('draw','reload','auto','empty'),changes)
            assert state['seatLift']==changes and not state['staleDry']
            if side=='after' or mode=='reduced':
                assert state['staleShots']==0 and state['promotion']['kick']==0
            else:
                assert state['staleShots']==17 and state['promotion']['kick']>0
            if mode=='reduced':
                assert state['differentPeaks']==[0]
        for kind in ('WebGL','Canvas'):
            scene=report['scenes'][side+'-'+kind]
            prior=report['scenes']['before-'+kind]
            assert scene['renderer']==kind and prior['pose']==scene['pose']
            assert prior['scopeHash']==scene['scopeHash']
            assert scene['different']==([18,19,27] if side=='after' else [])
    profiles=report['profiles']
    assert set(profiles)==set(baseline['inventory'][:17])
    assert len(set(map(tuple,profiles.values())))==6
    for curve in profiles.values():
        assert len(curve)==6 and curve==sorted(curve,reverse=True)
        assert 0<curve[0]<=1 and curve[-1]==0
    for label in LABEL.values():
        files=[report['files'][f'{side}-{label}.jpg'] for side in ('before','after')]
        assert (files[0]==files[1])==(label=='scope')
        for side,digest in zip(('before','after'),files):
            assert digest==sha256((directory/f'{side}-{label}.jpg').read_bytes()).hexdigest()
    print('Verified 17 firearm transitions, 4 knife controls, 6 recoil curves, 4 paired views and 2 rendering paths')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='mode',required=True)
    trial=commands.add_parser('collect')
    trial.add_argument('before')
    trial.add_argument('after')
    commands.add_parser('verify')
    parser.add_argument('--out',type=Path,default=ROOT)
    opt=parser.parse_args()
    if opt.mode=='collect':
        collect(opt.before,opt.after,opt.out)
    verify(opt.out)
