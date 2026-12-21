"""Check active first-person knives and a held rifle against a fixed Coalclay camera."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from goldspoke_checks_masks import OPEN
from prismline_art import LOAD
import verify_web_package as package

REPLAY = """async reference => {
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {expansionActorView}=await import('/expansion-action-view.js');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const knives=playableTiles.filter(d=>d.slot>=35);
  check(knives.map(x=>x.slot).join()==='35,36,37,38','roster');
  const player={id:'C1',team:'cyan',modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,
    yaw:Math.PI/2,pulseSequence:0,landingSequence:0,grounded:true,lastLongUse:null};
  view.canvas.style.cssText='width:960px;height:540px;display:block';
  view.render(player,[],player.yaw,1000,false,[],[],[],null);
  const shots={},rows=[],sizes=[],held=new HeldDeviceView();
  const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d',{willReadFrequently:true});
  const composite=document.createElement('canvas'), background=composite.getContext('2d');
  composite.width=960;composite.height=540;
  background.drawImage(view.canvas,0,0,960,540);
  let transform;
  const draw=ctx.drawImage.bind(ctx);
  ctx.drawImage=(...args)=>{transform=ctx.getTransform(); draw(...args)};
  const idleHashes=new Set(),outlines=new Set();
  function measure(w,h,strike){
    const pixels=ctx.getImageData(0,0,w,h).data;
    const mask=new Uint8Array(w*h);
    let xmin=w,xmax=0,ymin=h,ymax=0,area=0,hash=2166136261,outline=2166136261;
    for(let i=0;i<w*h;i++){
      if(pixels[i*4+3]<96)continue;
      const x=i%w,y=Math.floor(i/w);
      // A successful knife pulse draws its own small ring at the reticle.
      if(strike&&Math.hypot(x-w/2,y-h/2)<16)continue;
      check(Math.abs(x-w/2)>9||Math.abs(y-h/2)>9,'reticle occluded');
      mask[i]=1;area++;
      outline=Math.imul(outline^i,16777619);
      xmin=Math.min(x,xmin);xmax=Math.max(x,xmax);ymin=Math.min(y,ymin);ymax=Math.max(y,ymax);
      hash=Math.imul(hash^i^pixels[4*i]^(pixels[4*i+1]<<8)^(pixels[4*i+2]<<16),16777619);
    }
    check(area>100,'empty foreground');
    // Largest connected silhouette is a screen-space continuity check across the handle and glove.
    let largest=0;
    const stack=new Int32Array(area);
    for(let i=0;i<mask.length;i++){
      if(!mask[i])continue;
      let top=0,population=0;
      stack[top++]=i;mask[i]=0;
      while(top){
        const at=stack[--top],x=at%w; population++;
        for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
          const j=at+w*dy+dx;
          if(x+dx>=0&&x+dx<w&&mask[j]){mask[j]=0;stack[top++]=j}
        }
      }
      largest=Math.max(largest,population);
    }
    return {bounds:[xmin,ymin,xmax+1,ymax+1],area,connected:+(largest/area).toFixed(5),hash:hash>>>0,outline:outline>>>0};
  }
  for(const [w,h] of [[960,540],[640,360],[844,390],[390,844]]){
    canvas.width=w;canvas.height=h;
    const desktop=w===960;
    const summary={w,h,samples:0,minConnected:1,minArea:w*h,maxArea:0,edge:0,gripSamples:0};
    for(const team of ['cyan','amber'])for(const {slot,key,name} of knives){
      const id=team+'/'+slot, knife={...player,activeSlot:slot,deviceKey:key,team};
      const gun={...knife,activeSlot:19,deviceKey:'m4a4',
        longAmmo:{capacity:12,loaded:7,reserve:24,reloading:false,reloadRemainingMs:0,reloadDurationMs:1200}};
      const reset=()=>held.observe(null,0);
      function frame(p,t,tag){
        const kick=held.observe(p,t),f=held.frame(ctx,p,t,1,kick);
        check(f && f.sprite.surface.width>0 && f.sprite.surface.height>0,'missing '+id);
        ctx.clearRect(0,0,w,h);
        transform=null;
        held.draw(ctx,p,t,1,kick,f);
        check(transform&&ctx.getTransform().isIdentity&&ctx.globalAlpha===1,'transform '+id);
        const tr=[f.x,f.y,transform.a,transform.b,transform.c,transform.d,transform.e,transform.f];
        check(tr.every(Number.isFinite),'non-finite draw '+id);
        const pose=tr.map(x=>x.toFixed(5)).join();
        if(!tag)return {f,pose};
        const m=measure(w,h,tag==='strike');
        summary.samples++;
        if(!reference){
          const {surface,scale,grip}=f.sprite;
          check(grip?.length===2&&grip.every(Number.isFinite),'missing grip '+id);
          const [gx,gy]=grip;
          check(gx>0&&gy>0&&gx<surface.width&&gy<surface.height,'grip outside sprite '+id);
          const p=transform.transformPoint({x:f.x+gx*f.unit/scale,y:f.y+gy*f.unit/scale});
          const x=Math.round(p.x),y=Math.round(p.y);
          const pad=ctx.getImageData(x-1,y-1,3,3).data;
          check(pad.every((v,i)=>i%4!==3||v>=96),'open palm '+id+' '+tag+' '+w+' '+x+','+y);
          m.grip=[x,y];summary.gripSamples++;
        }
        summary.minConnected=Math.min(summary.minConnected,m.connected);
        summary.minArea=Math.min(summary.minArea,m.area);
        summary.maxArea=Math.max(summary.maxArea,m.area);
        if(m.bounds[3]===h||m.bounds[2]===w)summary.edge++;
        if(desktop&&!reduced&&((team==='cyan'&&tag==='idle')||(team==='amber'&&tag==='strike'))){
          ctx.globalCompositeOperation='destination-over';
          draw(composite,0,0);
          ctx.globalCompositeOperation='source-over';
          shots[slot+'-'+tag]=canvas.toDataURL('image/webp',.83);
        }
        return {f,pose,m};
      }
      reset();
      const idle=frame(knife,0,'idle');
      if(desktop){idleHashes.add(idle.m.hash);outlines.add(idle.m.outline)}
      const run={...knife,sprinting:true},low={...knife,crouching:true};
      const air={...knife,grounded:false,y:.42},ground={...knife,landingSequence:1};
      check(frame(run,10).pose===idle.pose,'sprint entry');
      const sprint=frame(run,190,'sprint');
      check(frame(low,200).pose===sprint.pose,'low entry');
      const brace=frame(low,360,desktop?'low':null);
      frame(knife,370);
      check(frame(knife,600).pose===idle.pose,'return');
      frame(air,610);
      const jump=frame(air,695,desktop?'jump':null);
      frame(ground,1020);
      const land=frame(ground,1092,desktop?'land':null);
      check(frame(ground,1320).pose===idle.pose,'settle');
      const strike={...ground,pulseSequence:1,pulseColor:'#94ebff'};
      const effect={sourceId:knife.id,pulseSequence:1,weaponId:key,slot,serverMs:100,startMs:100};
      frame(expansionActorView(strike,[effect],0),1400);
      const action=frame(expansionActorView(strike,[effect],150),1550,'strike');
      if(!reference){
        const [ix,iy]=idle.m.grip,[ax,ay]=action.m.grip;
        check(reduced ? ix===ax&&iy===ay : ax<ix&&ay<iy,'mid-arc grip '+id);
      }
      const poses=new Set([idle,sprint,brace,jump,land,action].map(r=>r.pose)).size;
      check(poses===(reduced?1:6),'motion '+id+' '+poses);
      check((action.m.hash===idle.m.hash)===reduced,'strike motion '+id);
      const settled=frame(strike,1840,'settled');
      check(settled.m.hash===idle.m.hash,'strike residue '+id);
      if(!desktop)continue;
      const finish=finishFamily(key).finishes[0].id;
      reset();
      const painted=frame({...knife,activeSkinId:finish},0,'finish');
      check(painted.m.hash!==idle.m.hash,'paint suppressed '+id);
      reset();
      const rifle=frame(gun,0);
      frame({...gun,longAmmo:{...gun.longAmmo,reloading:true,reloadRemainingMs:600}},100);
      const quick=frame(knife,115,'quick');
      const drawing=!(reference||reduced);
      check((quick.m.hash!==idle.m.hash)===drawing,'draw start '+id);
      const back=frame(gun,130);
      check(back.f.sprite===rifle.f.sprite&&back.f.sprite!==quick.f.sprite,'cache reuse '+id);
      const fired={...gun,pulseSequence:1,lastLongUse:{sourceId:gun.id,slot:19,pulseSequence:1,
        weaponId:gun.deviceKey,skinId:'m4a4-base',outcome:'miss',x:5,y:1,z:-8}};
      const used=frame(fired,160);
      const launch=()=>held.takeCarrierOrigin(ctx,used.f,{x:0,z:0},0,1,650);
      check(launch()&&!launch(),'exactly one launch '+id);
      const returned=frame({...knife,pulseSequence:1,lastLongUse:fired.lastLongUse},170,'swap');
      check(!launch()&&returned.m.hash===quick.m.hash,'reload or shot residue '+id);
      const mid=frame({...knife,pulseSequence:1,lastLongUse:fired.lastLongUse},242,'mid');
      const end=frame({...knife,pulseSequence:1,lastLongUse:fired.lastLongUse},315,'end');
      check(new Set([quick,mid,end].map(r=>r.m.hash)).size===(drawing?3:1),'draw sequence '+id);
      check(end.m.hash===idle.m.hash,'draw residue '+id);
      rows.push({team,slot,name,poses,finish,drawStart:quick.m,idle:idle.m,strike:action.m,sprint:sprint.m});
    }
    check(summary.minConnected>.995,'detached silhouette '+w+' '+summary.minConnected);
    check(summary.edge===summary.samples,'floating sleeve '+w+' '+summary.edge);
    sizes.push(summary);
  }
  check(outlines.size===4,'knife outline changed with team or shared between knives');
  check(idleHashes.size===(reference?4:8),'team or knife reuse '+idleHashes.size);
  return {rows,sizes,shots};
}"""

# Render directly from Chrome captures at the same scale and crop on both sides.
SHEET = """async ({frames,prior})=>{
  const image=async src=>{const img=new Image();img.src=src;await img.decode();return img};
  const c=document.createElement('canvas'),ctx=c.getContext('2d');
  c.width=1080;c.height=1420;
  const title=(s,x,y,color,size,weight=600)=>{
    ctx.fillStyle=color;ctx.font=weight+' '+size+'px Segoe UI, sans-serif';ctx.fillText(s,x,y);
  };
  ctx.fillStyle='#10181d';ctx.fillRect(0,0,c.width,c.height);
  title('ARDA',24,35,'#e8cfa9',22,800);
  title('COALCLAY     /     HELD KNIVES',113,34,'#dce3e6',15);
  title('960 × 540     ·     1× detail',858,34,'#a7b8c1',16);
  for(const col of [0,1]){
    const x=24+col*522;
    const tint=col?'#e8bd80':'#9ddae3';
    ctx.fillStyle=tint;ctx.fillRect(x,55,510,2);
    title((prior?['Handback     ·     Cyan at rest','Gauntlet     ·     Cyan at rest']:
      ['Cyan     ·     At rest','Amber     ·     Mid-strike'])[col],x,83,tint,18);
    for(const [i,label] of ['Crescent','Sail','Spire','Fold'].entries()){
      const y=100+325*i,slot=35+i;
      const src=prior?(col?frames:prior)[slot+'-idle']:frames[slot+(col?'-strike':'-idle')];
      ctx.drawImage(await image(src),450,226,510,314,x,y,510,314);
      const shade=ctx.createLinearGradient(x,y,x,y+90);
      shade.addColorStop(0,'rgba(5,11,13,.8)');shade.addColorStop(1,'rgba(5,11,13,0)');
      ctx.fillStyle=shade;ctx.fillRect(x,y,510,90);
      title('0'+(i+1),x+17,y+32,tint,15);
      title('Chroma '+label,x+49,y+33,'#ffffff',21);
    }
  }
  return c.toDataURL('image/webp',.87);
}"""

def run(game, out, reference, compare):
    out.mkdir(parents=True, exist_ok=True)
    if compare:
        assert compare.resolve() != out, 'Use separate before and after folders'
    data = dict(reference=reference, server=package.sha((game / package.DLL).read_bytes()),
                client=package.sha((game / 'wwwroot/loadout-view.js').read_bytes()), captures={})

    def save(key, uri):
        assert uri.startswith('data:image/webp;base64,')
        picture = b64decode(uri.split(',')[1])
        (out / (key + '.webp')).write_bytes(picture)
        data['captures'][key] = sha256(picture).hexdigest()

    with TemporaryDirectory(dir=out) as scratch:
        work = Path(scratch)
        with package.local_game(work, game, package.environment(work)) as server:
            url = f'http://127.0.0.1:{server.port}'
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                data['chrome'] = browser.version
                for motion in ('no-preference', 'reduce'):
                    page = browser.new_page(viewport=dict(width=960, height=540), reduced_motion=motion)
                    page.goto(url + '/health')
                    page.evaluate(OPEN)
                    data['mapRevision'] = page.evaluate(LOAD, 'gyumri')
                    result = page.evaluate(REPLAY, reference)
                    shots = result.pop('shots')
                    if motion == 'no-preference':
                        assert len(shots) == 8
                        for key, uri in shots.items():
                            save(key, uri)
                        save('poses', page.evaluate(SHEET, dict(frames=shots, prior=None)))
                        if compare:
                            old = json.loads((compare / 'checks.json').read_bytes())
                            assert old['reference'] and old['mapRevision'] == data['mapRevision']
                            prior = {}
                            for slot in range(35, 39):
                                name = f'{slot}-idle'
                                raw = (compare / (name + '.webp')).read_bytes()
                                assert sha256(raw).hexdigest() == old['captures'][name]
                                prior[name] = 'data:image/webp;base64,' + b64encode(raw).decode()
                            save('comparison', page.evaluate(SHEET, dict(frames=shots, prior=prior)))
                    data[motion] = result
                    page.close()
    full, reduced = (data[k] for k in ('no-preference', 'reduce'))
    assert [r['idle'] for r in full['rows']] == [r['idle'] for r in reduced['rows']]
    samples = sum(item['samples'] for group in (full, reduced) for item in group['sizes'])
    assert samples == 384
    data['samples'] = samples
    (out / 'checks.json').write_bytes((json.dumps(data, indent=2)+'\n').encode())
    print(f'PASS {samples} foreground checks, both motion settings, 4 sizes and 16 rifle round trips.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--reference', action='store_true', help='Run against Handback without sprite grip metadata')
    mode.add_argument('--compare', type=Path, help='Directory from the reference run')
    args = parser.parse_args()
    package.require(__debug__, 'Enable Python assertions')
    run(args.game.resolve(), args.out.resolve(), args.reference, args.compare)
