"""Check all active firearms against a fixed Coalclay camera."""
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
  const {playableTiles,isFirearm}=await import('/assets/loadout/ui/device-tiles.js');
  const roster=playableTiles.filter(d=>isFirearm(d.slot));
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  check(roster.length===17&&roster.every(({slot},i)=>slot===18+i),'roster');
  const player={id:'C1',team:'cyan',modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,
    yaw:Math.PI/2,pulseSequence:0,landingSequence:0,grounded:true,lastLongUse:null,
    longAmmo:{capacity:20,loaded:6,reserve:60,reloading:false,reloadRemainingMs:0,reloadDurationMs:1000}};
  const shots={},rows=[],sizes=[],cuts=[],held=new HeldDeviceView();
  const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d',{willReadFrequently:true});
  const bg=document.createElement('canvas');
  let matrix,layers;
  const draw=ctx.drawImage.bind(ctx);
  ctx.drawImage=(...args)=>{matrix=ctx.getTransform();layers.push({args,matrix});draw(...args)};

  // A nontransparent edge on the sprite is harmless unless projected inside the viewport.
  const borders=new WeakMap();
  function bordersOf(surface){
    if(borders.has(surface))return borders.get(surface);
    const b=[],{width:w,height:h}=surface;
    const c=surface.getContext('2d');
    for(const [x,y,dx,dy] of [[0,0,w,1],[0,h-1,w,1],[0,0,1,h],[w-1,0,1,h]]){
      const rgba=c.getImageData(x,y,dx,dy).data;
      for(let i=0;i<dx*dy;i++)if(rgba[i*4+3]>=96)b.push([x+i%dx,y+Math.floor(i/dx)]);
    }
    borders.set(surface,b);
    return b;
  }
  function measure(w,h,f){
    const pix=ctx.getImageData(0,0,w,h).data;
    let x0=w,x1=0,y0=h,y1=0,area=0,dist=Infinity,hash=2166136261;
    for(let i=0;i<w*h;i++){
      if(pix[4*i+3]<96)continue;
      const x=i%w,y=Math.floor(i/w);
      area++;x0=Math.min(x,x0);y0=Math.min(y,y0);x1=Math.max(x,x1);y1=Math.max(y,y1);
      dist=Math.min(dist,(x-w/2)**2+(y-h/2)**2);
      hash=Math.imul(hash^i^pix[4*i]^(pix[4*i+1]<<8)^(pix[4*i+2]<<16),16777619);
    }
    const factor=f.unit/f.sprite.scale;
    const project=([x,y])=>matrix.transformPoint({x:f.x+x*factor,y:f.y+y*factor});
    const tip=project(f.sprite.longTip);
    let cuts=0;
    for(const {args:[layer,u,v,sx,sy],matrix} of layers){
      for(const [a,b] of bordersOf(layer)){
        const {x,y}=matrix.transformPoint({x:u+a*sx/layer.width,y:v+b*sy/layer.height});
        if(x>=2&&y>=2&&x<w-2&&y<h-2)cuts++;
      }
    }
    return {box:[x0,y0,x1+1,y1+1],area,clear:+Math.sqrt(dist).toFixed(2),cuts,
      tip:[Math.round(tip.x),Math.round(tip.y)],hash:hash>>>0};
  }
  for(const [w,h] of [[960,540],[640,360],[1280,540]]){
    canvas.width=w;canvas.height=h;
    view.canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
    view.render(player,[],player.yaw,1000,false,[],[],[],null);
    bg.width=w;bg.height=h;
    bg.getContext('2d').drawImage(view.canvas,0,0,w,h);
    const size={w,h,samples:0,minClear:w,minArea:w*h,maxArea:0,croppedFrames:0,edgeContact:0};
    for(const {slot,key,name} of roster)for(const team of ['cyan','amber']){
      const gun={...player,team,activeSlot:slot,deviceKey:key};
      const focus=slot===19||slot===33,id=[slot,w,team].join('/');
      const row={poses:{}};
      held.observe(null,0);
      function frame(p,t,tag){
        const kick=held.observe(p,t),f=held.frame(ctx,p,t,1,kick);
        check(f?.sprite.gun&&f.sprite.longTip.every(Number.isFinite),'sprite '+id);
        if(!tag)return f;
        ctx.clearRect(0,0,w,h);
        matrix=null;layers=[];
        held.draw(ctx,p,t,1,kick,f);
        check(matrix&&ctx.getTransform().isIdentity,'transform '+id);
        const m=measure(w,h,f);
        const split=focus&&['reload','runningReload','seat','runningSeat'].includes(tag);
        check(layers.length===((!reference&&split)?3:1),'unexpected layers '+id+' '+tag);
        if(layers.length===3){
          const expected=f.sprite.reloadLayers();
          const [mag,receiver,support]=layers.map(l=>l.args);
          check(mag[0]===expected.magazine&&receiver[0]===expected.receiver&&support[0]===expected.support,
            'wrong reload layers '+id);
          m.magazineY=+(mag[2]-receiver[2]).toFixed(2);
          m.supportY=+(support[2]-receiver[2]).toFixed(2);
        }
        row.poses[tag]=m;
        size.samples++;
        size.minClear=Math.min(size.minClear,m.clear);
        size.minArea=Math.min(size.minArea,m.area);size.maxArea=Math.max(size.maxArea,m.area);
        if(m.cuts){size.croppedFrames++;cuts.push({w,slot,team,tag,pixels:m.cuts})}
        if(m.box[2]===w||m.box[3]===h)size.edgeContact++;
        check(m.area>w*h*.02&&m.clear>=12,'visibility '+id+' '+tag+' '+JSON.stringify(m));
        check(m.tip[0]>0&&m.tip[0]<w&&m.tip[1]>0&&m.tip[1]<h,'tip offscreen '+id);
        if(w===1280&&slot===19&&team==='cyan'&&['reload','runningReload'].includes(tag)){
          ctx.globalCompositeOperation='destination-over';draw(bg,0,0);ctx.globalCompositeOperation='source-over';
          shots['wide-'+tag]=canvas.toDataURL('image/webp',.93);
        }
        if(w===960&&focus&&['hip','fire','reload','sprint'].includes(tag)){
          ctx.globalCompositeOperation='destination-over';draw(bg,0,0);ctx.globalCompositeOperation='source-over';
          shots[[slot,team,tag].join('-')]=canvas.toDataURL('image/webp',.85);
        }
        return f;
      }
      const rest=frame(gun,0,'hip');
      const sprint={...gun,sprinting:true};
      const start=frame(sprint,10);
      check(start.x===rest.x&&start.y===rest.y&&start.carryAngle===0,'snap on sprint '+id);
      frame(sprint,190,'sprint');
      frame(gun,200);
      const reload={...gun,longAmmo:{...gun.longAmmo,reloading:true,reloadRemainingMs:1000}};
      frame(reload,400);
      frame(reload,700,'reload');
      frame(reload,1020,'seat');
      frame(gun,1400,'return');
      const fired={...gun,pulseSequence:1,lastLongUse:{sourceId:gun.id,slot,pulseSequence:1,
        weaponId:key,skinId:key+'-base',outcome:'miss',x:5,y:1,z:-8}};
      const shot=frame(fired,1550,'shot');
      const launch=()=>held.takeCarrierOrigin(ctx,shot,{x:0,z:0},0,1,650);
      const origin=launch();
      check(origin&&!launch(),'single launch '+id);
      const [x,y,z]=origin.from,[u,v]=row.poses.shot.tip;
      check(Math.abs(w/2+x*650/z-u)<.51&&Math.abs(h/2-(y-1)*650/z-v)<.51,'tip mismatch '+id);
      frame(fired,1590,'fire');
      check(!launch(),'duplicate launch '+id);
      frame(fired,1850,'settled');
      frame({...fired,sprinting:true},2000);
      const moving={...fired,sprinting:true,longAmmo:reload.longAmmo};
      frame(moving,2200);
      frame(moving,2500,'runningReload');
      frame(moving,2820,'runningSeat');
      frame(fired,3000);
      frame(fired,3220,'cancelled');
      const {hip,sprint:run,reload:turn,seat,shot:bang,fire,settled,cancelled}=row.poses;
      if(!reference&&focus){
        for(const [a,b] of [[turn,seat],[row.poses.runningReload,row.poses.runningSeat]]){
          const drop=a.magazineY-b.magazineY;
          check(drop>10&&Math.abs(a.supportY-b.supportY-drop)<.03,'support drift '+id);
        }
      }
      check([row.poses.return,settled,cancelled].every(p=>p.hash===hip.hash),'pose residue '+id+' '+[hip,row.poses.return,settled,cancelled].map(p=>[p.hash,p.area].join('/')));
      check(new Set([hip,run,turn,seat,bang,fire].map(p=>p.hash)).size===6,'static transition '+id);
      rows.push({slot,name,team,w,hip:hip.hash,clear:Math.min(...Object.values(row.poses).map(p=>p.clear)),
        poses:w===960&&focus ? row.poses : undefined});
    }
    check(size.samples===size.edgeContact,'floating firearm '+w);
    check(new Set(rows.filter(r=>r.w===w&&r.team==='cyan').map(r=>r.hip)).size===17,'duplicate weapon '+w);
    sizes.push(size);
  }
  check(reference||!cuts.length,'visible sprite cut '+JSON.stringify(cuts.slice(0,5)));
  return {rows,shots,sizes,cuts};
}"""

# Unscaled details from two independently served builds with a common camera.
SHEET = """async ({frames,prior})=>{
  const decode=async src=>{const image=new Image();image.src=src;await image.decode();return image};
  const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
  canvas.width=1192;canvas.height=prior?1676:1362;
  ctx.fillStyle='#10171b';ctx.fillRect(0,0,canvas.width,canvas.height);
  const text=(s,x,y,color,size)=>{
    ctx.fillStyle=color;ctx.font='600 '+size+'px Segoe UI, sans-serif';ctx.fillText(s,x,y);
  };
  text('ARDA',25,37,'#e9cc9c',23);
  text('COALCLAY     /     FIRST PERSON',119,36,'#e7edef',16);
  text('CHROME     ·     1× DETAIL',977,36,'#b3c1ca',14);
  for(const col of [0,1]){
    const x=24+580*col,color=col?'#e4bc84':'#9bd2e4';
    ctx.fillStyle=color;ctx.fillRect(x,54,564,2);
    text((prior?['Gauntlet','Breech']:['M4A4','AK-47'])[col],x,84,color,20);
    const states=prior?[
      ['19-cyan-hip','M4A4    /    Hip'],['19-amber-reload','M4A4    /    Reload'],
      ['33-cyan-hip','AK-47    /    Hip'],['33-amber-reload','AK-47    /    Reload'],
      ['wide-runningReload','M4A4    /    Sprint and reload     ·     Stock detail']
    ]:[['cyan-hip','Cyan    /    Hip'],['amber-sprint','Amber    /    Sprint'],
       ['cyan-reload','Cyan    /    Reload'],['amber-fire','Amber    /    Recoil']];
    for(const [i,[key,label]] of states.entries()){
      const y=97+i*314;
      const img=await decode(prior?(col?frames:prior)[key]:frames[(col?'33-':'19-')+key]);
      ctx.drawImage(img,img.width-564,img.height-300,564,300,x,y,564,300);
      const shade=ctx.createLinearGradient(x,y,x,y+60);
      shade.addColorStop(0,'rgba(7,12,16,.84)');shade.addColorStop(1,'rgba(7,12,16,0)');
      ctx.fillStyle=shade;ctx.fillRect(x,y,564,60);
      text(label,x+(i===4?155:268),y+27,'#fff',16);
    }
  }
  return canvas.toDataURL('image/webp',.88);
}"""


def run(game, out, reference, compare):
    out.mkdir(parents=True, exist_ok=True)
    if compare:
        assert compare.resolve() != out, 'Use separate before and after folders'
    data = dict(reference=reference, server=package.sha((game / package.DLL).read_bytes()),
                client=package.sha((game / 'wwwroot/loadout-view.js').read_bytes()), captures={})

    art = game / 'wwwroot/assets/arda/devices'
    for name in ('held-firearm.js', 'gloves.js'):
        data[name] = package.sha((art / name).read_bytes())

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
                page = browser.new_page(viewport=dict(width=960, height=540))
                page.goto(url + '/health')
                page.evaluate(OPEN)
                data['mapRevision'] = page.evaluate(LOAD, 'gyumri')
                result = page.evaluate(REPLAY, reference)
                shots = result.pop('shots')
                for key, uri in shots.items():
                    save(key, uri)
                assert len(shots) == 18
                save('poses', page.evaluate(SHEET, dict(frames=shots, prior=None)))
                if compare:
                    before = json.loads((compare / 'checks.json').read_bytes())
                    assert before['reference'] and before['mapRevision'] == data['mapRevision']
                    prior = {}
                    for name in ('19-cyan-hip', '19-amber-reload', '33-cyan-hip',
                                 '33-amber-reload', 'wide-runningReload'):
                        raw = (compare / (name + '.webp')).read_bytes()
                        assert sha256(raw).hexdigest() == before['captures'][name]
                        prior[name] = 'data:image/webp;base64,' + b64encode(raw).decode()
                    save('comparison', page.evaluate(SHEET, dict(frames=shots, prior=prior)))
                data.update(result)
    samples = sum(s['samples'] for s in data['sizes'])
    assert samples == 17 * 2 * 3 * 11
    data['samples'] = samples
    (out / 'checks.json').write_bytes((json.dumps(data, indent=2)+'\n').encode())
    print(f'{samples} foreground samples across 17 guns, both teams and 3 sizes. '
          f'{len(data["cuts"])} frames with visible sprite cuts.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--reference', action='store_true', help='Collect the previous build, allowing visible sprite cuts')
    mode.add_argument('--compare', type=Path, help='Directory from the reference run')
    args = parser.parse_args()
    package.require(__debug__, 'Enable Python assertions')
    run(args.game.resolve(), args.out.resolve(), args.reference, args.compare)
