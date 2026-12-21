"""Check all active firearms against a fixed Coalclay camera."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

REPLAY = """async ({reference,compact,pendulum}) => {
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles,isFirearm}=await import('/assets/loadout/ui/device-tiles.js');
  const roster=playableTiles.filter(d=>isFirearm(d.slot));
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  check(roster.length===17&&roster.every(({slot},i)=>slot===18+i),'roster');
  const player={id:'C1',team:'cyan',modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,
    yaw:Math.PI/2,pulseSequence:0,landingSequence:0,grounded:true,lastLongUse:null,
    longAmmo:{capacity:20,loaded:6,reserve:60,reloading:false,reloadRemainingMs:0,reloadDurationMs:1000}};
  const shots={},rows=[],sizes=[],cuts=[],sweeps=[],replay=new HeldDeviceView();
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
  function magazinePadding(surface){
    const {width:w,height:h}=surface;
    const rgba=surface.getContext('2d').getImageData(0,0,w,h).data;
    let left=w,right=w,top=h,bottom=h;
    for(let i=0;i<w*h;i++)if(rgba[i*4+3]){
      const x=i%w,y=Math.floor(i/w);
      left=Math.min(left,x);right=Math.min(right,w-1-x);
      top=Math.min(top,y);bottom=Math.min(bottom,h-1-y);
    }
    check(left<w&&top<h&&Math.min(left,right,top,bottom)>0,'magazine image is empty or cut');
    return {w,h,left,right,top,bottom};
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
      const rifle=slot===19||slot===33;
      const bridle=rifle||slot===24||slot===26;
      const added=slot===25||slot===30;
      const focus=pendulum ? bridle||added : compact ? bridle : rifle;
      const layered=reference ? (pendulum ? bridle : compact&&rifle) : focus;
      const id=[slot,w,team].join('/');
      const row={poses:{}};
      let held=replay;
      held.observe(null,0);
      function frame(p,t,tag,sample){
        const kick=held.observe(p,t),f=held.frame(ctx,p,t,1,kick);
        check(f?.sprite.gun&&f.sprite.longTip.every(Number.isFinite),'sprite '+id);
        if(!tag)return f;
        ctx.clearRect(0,0,w,h);
        matrix=null;layers=[];
        held.draw(ctx,p,t,1,kick,f);
        check(matrix&&ctx.getTransform().isIdentity,'transform '+id);
        const m=measure(w,h,f);
        const sweeping=sample!==undefined;
        const split=layered&&(sweeping ? sample>=2&&sample<=58 :
          ['reload','runningReload','seat','runningSeat'].includes(tag));
        check(layers.length===(split?3:1),'unexpected layers '+id+' '+tag);
        if(layers.length===3){
          const expected=f.sprite.reloadLayers();
          const [mag,receiver,support]=layers.map(l=>l.args);
          check(mag[0]===expected.magazine&&receiver[0]===expected.receiver&&support[0]===expected.support,
            'wrong reload layers '+id);
          m.magazineY=+(mag[2]-receiver[2]).toFixed(2);
          m.supportY=+(support[2]-receiver[2]).toFixed(2);
          if(sweeping){
            m.magazineX=+(mag[1]-receiver[1]).toFixed(2);
            m.supportX=+(support[1]-receiver[1]).toFixed(2);
          }
        }
        if(sweeping)return m;
        row.poses[tag]=m;
        size.samples++;
        size.minClear=Math.min(size.minClear,m.clear);
        size.minArea=Math.min(size.minArea,m.area);size.maxArea=Math.max(size.maxArea,m.area);
        if(m.cuts){size.croppedFrames++;cuts.push({w,slot,team,tag,pixels:m.cuts})}
        if(m.box[2]===w||m.box[3]===h)size.edgeContact++;
        check(m.area>w*h*.02&&m.clear>=12,'visibility '+id+' '+tag+' '+JSON.stringify(m));
        check(m.tip[0]>0&&m.tip[0]<w&&m.tip[1]>0&&m.tip[1]<h,'tip offscreen '+id);
        if(w===1280&&slot===(pendulum?25:compact?26:19)&&team==='cyan'&&['reload','runningReload'].includes(tag)){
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
      if(layered){
        for(const [a,b] of [[turn,seat],[row.poses.runningReload,row.poses.runningSeat]]){
          const drop=a.magazineY-b.magazineY;
          check(drop>10&&Math.abs(a.supportY-b.supportY-drop)<.03,'support drift '+id);
        }
      }
      check([row.poses.return,settled,cancelled].every(p=>p.hash===hip.hash),'pose residue '+id+' '+[hip,row.poses.return,settled,cancelled].map(p=>[p.hash,p.area].join('/')));
      check(new Set([hip,run,turn,seat,bang,fire].map(p=>p.hash)).size===6,'static transition '+id);
      rows.push({slot,name,team,w,hip:hip.hash,clear:Math.min(...Object.values(row.poses).map(p=>p.clear)),
        poses:(w===960||compact||pendulum)&&focus ? row.poses : undefined});
      // The stationary checkpoints above cannot expose every clipped sleeve.
      // Walk and sprint through the complete reload, with real snapshot durations.
      if(pendulum&&added)for(const sprinting of [false,true]){
        const [capacity,duration]=slot===25?[15,1030]:[16,1350];
        const sweep={slot,team,w,sprinting,duration,samples:0,cuts:0,edgeContact:0,
          minArea:w*h,minClear:w,offsets:[],clipped:[],hashes:[]};
        // Each simulated walk has a new time origin and its own gait clock.
        held=new HeldDeviceView();
        frame(gun,0);
        frame({...gun,sprinting,x:gun.x+.05},100);
        for(let i=0;i<=64;i++){
          const ms=Math.round(duration*i/64);
          const x=gun.x+.25+ms*(sprinting ? .005 : .003);
          const longAmmo={...gun.longAmmo,capacity,reloading:true,reloadStartedSequence:1,
            reloadDurationMs:duration,reloadRemainingMs:duration-ms};
          const m=frame({...gun,x,sprinting,longAmmo},400+ms,'sweep '+i,i);
          if(i===28&&layers.length===3)sweep.padding=magazinePadding(layers[0].args[0]);
          sweep.samples++;sweep.cuts+=m.cuts;
          if(m.cuts)sweep.clipped.push([i,m.cuts]);
          if(m.box[2]===w||m.box[3]===h)sweep.edgeContact++;
          sweep.minArea=Math.min(sweep.minArea,m.area);
          sweep.minClear=Math.min(sweep.minClear,m.clear);
          sweep.hashes.push(m.hash);
          if(m.magazineY!==undefined)sweep.offsets.push([i,m.magazineX,m.magazineY,m.supportX,m.supportY]);
          if(i===28&&w===1280&&slot===25&&team==='cyan'&&sprinting){
            ctx.globalCompositeOperation='destination-over';draw(bg,0,0);ctx.globalCompositeOperation='source-over';
            shots['wide-runningReload']=canvas.toDataURL('image/webp',.93);
          }
        }
        check((reference||!sweep.cuts)&&sweep.edgeContact===65,'moving edge '+id+' '+JSON.stringify(sweep.clipped));
        sweeps.push(sweep);
      }
    }
    check(size.samples===size.edgeContact,'floating firearm '+w);
    check(new Set(rows.filter(r=>r.w===w&&r.team==='cyan').map(r=>r.hip)).size===17,'duplicate weapon '+w);
    sizes.push(size);
  }
  check((reference&&!compact&&!pendulum)||!cuts.length,'visible sprite cut '+JSON.stringify(cuts.slice(0,5)));
  return {rows,shots,sizes,cuts,...(pendulum?{sweeps}:{})};
}"""

# Unscaled details from two independently served builds with a common camera.
SHEET = """async ({frames,prior,compact,pendulum})=>{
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
    const guns=pendulum?['Tec-9','Galil AR']:compact?['MP5-SD','UMP-45']:['M4A4','AK-47'];
    const slots=pendulum?[25,30]:compact?[24,26]:[19,33];
    const editions=pendulum?['Escapement','Pendulum']:compact?['Anchor','Bridle']:['Gauntlet','Breech'];
    text((prior?editions:guns)[col],x,84,color,20);
    const states=prior?[
      ...slots.flatMap((slot,i)=>[[slot+'-cyan-hip',guns[i]+'    /    Hip'],
        [slot+'-amber-reload',guns[i]+'    /    Reload']]),
      ['wide-runningReload',pendulum?'Tec-9    /    Moving reload     ·     Sprint':
        guns[compact?1:0]+'    /    Sprint and reload     ·     Stock detail']
    ]:[['cyan-hip','Cyan    /    Hip'],['amber-sprint','Amber    /    Sprint'],
       ['cyan-reload','Cyan    /    Reload'],['amber-fire','Amber    /    Recoil']];
    for(const [i,[key,label]] of states.entries()){
      const y=97+i*314;
      const img=await decode(prior?(col?frames:prior)[key]:frames[slots[col]+'-'+key]);
      ctx.drawImage(img,img.width-564,img.height-300,564,300,x,y,564,300);
      const shade=ctx.createLinearGradient(x,y,x,y+60);
      shade.addColorStop(0,'rgba(7,12,16,.84)');shade.addColorStop(1,'rgba(7,12,16,0)');
      ctx.fillStyle=shade;ctx.fillRect(x,y,564,60);
      text(label,x+(i===4?155:268),y+27,'#fff',16);
    }
  }
  return canvas.toDataURL('image/webp',.88);
}"""


COMPACT_MODULES = ('loadout-view.js', 'long-emitter-view.js', 'assets/arda/devices/reload-worker.js',
                   'assets/arda/devices/bases/mp5-sd.js', 'assets/arda/devices/bases/ump-45.js')
PENDULUM_MODULES = ('loadout-view.js', 'long-emitter-view.js', 'assets/arda/devices/reload-worker.js',
                    'assets/arda/devices/firearm-studio.js', 'assets/arda/devices/bases/tec-9.js',
                    'assets/arda/devices/bases/galil-ar.js')


def verify_sweeps(report):
    """Check every moving layer on the two new weapons, including the top edge of the Tec-9."""
    sizes = {960: 540, 640: 360, 1280: 540}
    sweeps = report['sweeps']
    assert len(sweeps) == 24
    assert {(r['slot'], r['team'], r['w'], r['sprinting']) for r in sweeps} == {
        (s, t, w, run) for s in (25, 30) for t in ('cyan', 'amber') for w in sizes for run in (False, True)}
    for row in sweeps:
        w = row['w']
        assert row['duration'] == (1030 if row['slot'] == 25 else 1350)
        assert row['samples'] == row['edgeContact'] == len(row['hashes']) == 65
        assert row['minClear'] >= 12 and row['minArea'] > w*sizes[w]*.02
        assert row['cuts'] == sum(n for _, n in row['clipped'])
        assert all(0 <= i < 65 and n > 0 for i, n in row['clipped'])
        assert len(set(row['hashes'])) > 50
        if report['reference']:
            assert not row['offsets'] and 'padding' not in row
            expected = (6, 39) if w == 640 else (9, 82)
            if row['slot'] != 25 or not row['sprinting']:
                expected = (0, 0)
            assert (len(row['clipped']), row['cuts']) == expected
            continue
        assert not row['clipped']
        pad = row['padding']
        assert (pad['w'], pad['h']) == ((256, 320) if w == 640 else (360, 450))
        assert min(pad[k] for k in ('left', 'right', 'top', 'bottom')) > 0
        assert pad['top'] + pad['bottom'] < pad['h'] and pad['left'] + pad['right'] < pad['w']
        assert [p[0] for p in row['offsets']] == list(range(2, 59))
        positions = {i: p for i, *p in row['offsets']}
        mx, my, sx, sy = positions[40]
        assert mx - positions[28][0] > 10 and positions[28][1] - my > 10
        for i in range(15, 44):
            x, y, hand_x, hand_y = positions[i]
            assert abs((x-mx) - (hand_x-sx)) < .03
            assert abs((y-my) - (hand_y-sy)) < .03


def verify_pendulum(report, before=None):
    assert 'sweeps' in report
    verify(report, before)


def verify(report, before=None):
    """Check Bridle or Pendulum replay data offline against its optional control."""
    reference = report['reference']
    pendulum = 'sweeps' in report
    if pendulum:
        verify_sweeps(report)
    assert type(reference) is bool and set(report['modules']) == set(PENDULUM_MODULES if pendulum else COMPACT_MODULES)
    assert report['client'] == report['modules']['loadout-view.js']
    assert report['samples'] == 1122 and report['cuts'] == []
    sizes = {960: 540, 640: 360, 1280: 540}
    teams = ('cyan', 'amber')
    tracked = (19, 24, 25, 26, 30, 33) if pendulum else (19, 24, 26, 33)
    added = (25, 30) if pendulum else (24, 26)
    for (w, h), size in zip(sizes.items(), report['sizes'], strict=True):
        assert (size['w'], size['h']) == (w, h)
        assert size['samples'] == size['edgeContact'] == 374 and not size['croppedFrames']
        assert size['minClear'] >= 12 and size['minArea'] > w*h*.02
    rows = report['rows']
    assert len(rows) == 102
    assert {(r['w'], r['slot'], r['team']) for r in rows} == {
        (w, s, t) for w in sizes for s in range(18, 35) for t in teams}
    for row in rows:
        slot, w = row['slot'], row['w']
        assert row['clear'] >= 12
        assert (row.get('poses') is not None) == (slot in tracked)
        if slot not in tracked:
            continue
        poses = row['poses']
        assert len(poses) == 11
        assert all(poses[k]['hash'] == row['hip'] for k in ('hip', 'return', 'settled', 'cancelled'))
        assert len({poses[k]['hash'] for k in ('hip', 'sprint', 'reload', 'seat', 'shot', 'fire')}) == 6
        layered = not reference or slot not in added
        for tag, pose in poses.items():
            assert pose['cuts'] == 0 and pose['clear'] >= 12 and pose['area'] > w*sizes[w]*.02
            split = layered and tag in ('reload', 'runningReload', 'seat', 'runningSeat')
            assert ('magazineY' in pose) == ('supportY' in pose) == split
        if layered:
            for turn, seat in [('reload', 'seat'), ('runningReload', 'runningSeat')]:
                a, b = poses[turn], poses[seat]
                drop = a['magazineY'] - b['magazineY']
                assert drop > 10 and abs(a['supportY'] - b['supportY'] - drop) < .03
    expected = {f'{s}-{t}-{tag}' for s in tracked for t in teams
                for tag in ('hip', 'sprint', 'fire', 'reload')}
    expected.update(('wide-reload', 'wide-runningReload', 'poses'))
    if before is not None:
        verify(before)
        assert ('sweeps' in before) == pendulum
        assert before['reference'] and not reference and before['mapRevision'] == report['mapRevision']
        if not pendulum:
            assert before['sizes'] == report['sizes']
        else:
            for prev, now in zip(before['sweeps'], report['sweeps'], strict=True):
                assert all(prev[k] == now[k] for k in ('slot', 'team', 'w', 'sprinting'))
                assert prev['hashes'][28] != now['hashes'][28]
        expected.add('comparison')
        for old, new in zip(before['rows'], rows, strict=True):
            for k in ('slot', 'w', 'team', 'name'):
                assert old[k] == new[k], (new['slot'], k)
            if new['slot'] not in added:
                assert old == new, (new['slot'], new['w'])
                continue
            for tag, pose in (new.get('poses') or {}).items():
                prior = old['poses'][tag]
                if tag in ('reload', 'runningReload', 'seat', 'runningSeat'):
                    assert pose['hash'] != prior['hash'], (new['slot'], tag)
                elif new['slot'] == 25:
                    assert pose == prior, tag
                else:
                    # Chrome can resample the taller backing canvas at slightly
                    # different subpixels. The muzzle and silhouette must stay put.
                    assert all(pose[k] == prior[k] for k in ('tip', 'box', 'clear'))
                    assert abs(pose['area'] - prior['area']) <= 2
    elif not reference and 'comparison' in report['captures']:
        expected.add('comparison')
    assert set(report['captures']) == expected


def run(game, out, reference, compare, compact=False, pendulum=False):
    from playwright.sync_api import sync_playwright
    from goldspoke_checks_masks import OPEN
    from prismline_art import LOAD
    import verify_web_package as package

    out.mkdir(parents=True, exist_ok=True)
    if compare:
        assert compare.resolve() != out, 'Use separate before and after folders'
    data = dict(reference=reference, server=package.sha((game / package.DLL).read_bytes()),
                client=package.sha((game / 'wwwroot/loadout-view.js').read_bytes()), captures={})

    art = game / 'wwwroot/assets/arda/devices'
    for name in ('held-firearm.js', 'gloves.js'):
        data[name] = package.sha((art / name).read_bytes())
    if compact or pendulum:
        data['modules'] = {name: package.sha((game / 'wwwroot' / name).read_bytes())
                           for name in (PENDULUM_MODULES if pendulum else COMPACT_MODULES)}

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
                options = dict(compact=compact, pendulum=pendulum)
                result = page.evaluate(REPLAY, dict(reference=reference, **options))
                shots = result.pop('shots')
                for key, uri in shots.items():
                    save(key, uri)
                assert len(shots) == (50 if pendulum else 34 if compact else 18)
                save('poses', page.evaluate(SHEET, dict(frames=shots, prior=None, **options)))
                if compare:
                    before = json.loads((compare / 'checks.json').read_bytes())
                    assert before['reference'] and before['mapRevision'] == data['mapRevision']
                    prior = {}
                    slots = (25, 30) if pendulum else (24, 26) if compact else (19, 33)
                    keys = [f'{s}-{tag}' for s in slots for tag in ('cyan-hip', 'amber-reload')]
                    for name in [*keys, 'wide-runningReload']:
                        raw = (compare / (name + '.webp')).read_bytes()
                        assert sha256(raw).hexdigest() == before['captures'][name]
                        prior[name] = 'data:image/webp;base64,' + b64encode(raw).decode()
                    save('comparison', page.evaluate(SHEET, dict(frames=shots, prior=prior, **options)))
                data.update(result)
    samples = sum(s['samples'] for s in data['sizes'])
    assert samples == 17 * 2 * 3 * 11
    data['samples'] = samples
    if compact or pendulum:
        verify(data, before if compare else None)
    (out / 'checks.json').write_bytes((json.dumps(data, indent=2)+'\n').encode())
    print(f'{samples} foreground samples across 17 guns, both teams and 3 sizes. '
          f'{len(data["cuts"])} frames with visible sprite cuts.')
    if pendulum:
        sweeps = data['sweeps']
        print(f'{sum(s["samples"] for s in sweeps)} walking and sprinting samples. '
              f'{sum(len(s["clipped"]) for s in sweeps)} frames with visible sprite cuts.')


if __name__ == '__main__':
    import verify_web_package as package
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    edition = parser.add_mutually_exclusive_group()
    edition.add_argument('--compact-reloads', action='store_true',
                         help='Compare the two rifle reloads against rifles plus MP5-SD and UMP-45')
    edition.add_argument('--pendulum', action='store_true',
                         help='Check six split reloads and sweep Tec-9 and Galil AR through motion')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--reference', action='store_true', help='Collect the previous build, allowing visible sprite cuts')
    mode.add_argument('--compare', type=Path, help='Directory from the reference run')
    args = parser.parse_args()
    package.require(__debug__, 'Enable Python assertions')
    run(args.game.resolve(), args.out.resolve(), args.reference, args.compare, args.compact_reloads, args.pendulum)
