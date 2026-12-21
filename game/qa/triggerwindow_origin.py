"""Check accepted shots and visible first-person origins after reload and weapon changes."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from itertools import product
import json
from math import dist
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from filament_edges import PROFILES, SIZES, SPLIT, TEAMS


CASES = ('complete', 'cancel', 'equip', 'collapsed')
MODES = ('no-preference', 'reduce')
CADENCE = (310, 220, 520, 510, 240, 430, 165, 260, 195, 820, 170, 210, 225, 315, 160, 250, 155)


PROBE = """async ({profiles,cadence,sizes,teams,scenarios,split,mode})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {longEmitterTip}=await import('/world-renderer.js');
  const {playableTiles,isFirearm,knifeSlot}=await import('/assets/loadout/ui/device-tiles.js');
  const guns=playableTiles.filter(t=>isFirearm(t.slot)),knife=playableTiles.find(t=>t.slot===knifeSlot);
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  check(reduced===(mode==='reduce')&&guns.length===17,'motion or roster');
  const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d',{willReadFrequently:true});
  const sheet=document.createElement('canvas'),ink=sheet.getContext('2d');
  sheet.width=1356;sheet.height=1220;
  ink.fillStyle='#111c26';ink.fillRect(0,0,sheet.width,sheet.height);
  function text(x,y,size,color,label){
    ink.font='600 '+size+'px Segoe UI';ink.fillStyle=color;ink.fillText(label,x,y);
  }
  text(18,34,20,'#efdfb9','ARDA     /     FIRST SHOT');
  text(902,34,15,'#b7d2df','COALCLAY     ·     '+(reduced?'REDUCED MOTION':'STANDARD MOTION'));
  for(const [i,title] of ['Reloading in sprint','Before fire','Accepted shot    +16 ms'].entries())
    text(18+446*i,69,16,'#d3e1e7',title);
  const examples=['19/cyan/complete','25/amber/cancel','27/cyan/equip','33/amber/collapsed'];
  const captions=['Reload completed','Switched away and returned','Equipped and fired together','Three shots in one update'];
  const actor={id:'C',team:'cyan',modelId:'fitter',spawnSequence:1,grounded:true,x:-15,y:0,z:-8,
    yaw:Math.PI/2,pulseSequence:0,landingSequence:0,lastLongUse:null};
  view.canvas.style.cssText='display:block;width:960px;height:540px';
  const draw=ctx.drawImage.bind(ctx);
  let layers=[];
  ctx.drawImage=(...args)=>{layers.push({args,matrix:ctx.getTransform()});draw(...args)};
  const rows=[];
  const round=n=>+n.toFixed(5);
  for(const [w,h] of sizes){
    canvas.width=w;canvas.height=h;
    for(const team of teams)for(const {slot,key,name} of guns)for(const scenario of scenarios){
      const id=[slot,team,scenario].join('/'),example=w===960?examples.indexOf(id):-1;
      const camera={x:actor.x,z:actor.z},eye=1.6,focal=Math.min(w*.77,h*1.25);
      const yaw=example>=0?actor.yaw:team==='cyan'?1.15:-.83,cos=Math.cos(yaw),sin=Math.sin(yaw);
      const transforms={camera,yaw,eye,focal,width:w,height:h};
      const held=new HeldDeviceView(),feedback=new LongEmitterFeedback((p,t)=>longEmitterTip(p,t,view.floorAt?.heightAt));
      if(example>=0){
        view.heldDevice=new HeldDeviceView();
        view.longEmitterFeedback=new LongEmitterFeedback((p,t)=>longEmitterTip(p,t,view.floorAt?.heightAt));
      }
      const cues=[],audio={play:tag=>cues.push(tag)};
      const [capacity,duration]=profiles[slot-18],sequence=scenario==='collapsed'?3:1;
      const returned=scenario==='cancel'||scenario==='equip';
      const ammo={capacity,loaded:4,reserve:capacity*2,reloading:false,reloadDurationMs:duration,
        reloadRemainingMs:0,reloadStartedSequence:0,reloadCompletedSequence:0,emptySequence:0};
      const base={...actor,team,yaw,deviceKey:key,activeSlot:slot,activeSkinId:key+'-base',longAmmo:ammo};
      const sprint={...base,sprinting:true};
      const loading=remaining=>({...sprint,longAmmo:{...ammo,reloading:true,
        reloadRemainingMs:remaining,reloadStartedSequence:1}});
      const stages=[],events=[];
      let launch,duplicates=0,firstSurface,steadyOrigin,firstTrace;
      function step(p,time,label,photo=-1){
        feedback.update({roundId:1,phase:'playing',players:[p]},p.id,audio,time);
        const kick=held.observe(p,time);
        ctx.clearRect(0,0,w,h);layers=[];
        // Arena projection is cropped for recoil. The held object is painted
        // after that transform has been restored.
        ctx.save();
        const zoom=1+.016*kick;
        ctx.translate(w*(1-zoom)/2,0);ctx.scale(zoom,zoom);
        const crop=ctx.getTransform();
        const f=held.frame(ctx,p,time,1,kick);
        const take=()=>held.takeCarrierOrigin(ctx,f, camera,yaw,eye,focal);
        const event=take();
        if(take())duplicates++;
        const trace=feedback.faces(time,event,transforms);
        ctx.restore();
        held.draw(ctx,p,time,1,kick,f);
        check(ctx.getTransform().isIdentity&&f,'draw state '+id);
        if(p.activeSlot===slot){
          firstSurface??=f.sprite.surface;
          check(firstSurface===f.sprite.surface,'stale weapon '+id);
        }
        const separate=!reduced&&label==='peak'&&split.includes(slot);
        if(separate){
          const bundle=f.sprite.reloadLayers();
          check(layers.length===3&&['magazine','receiver','support'].every((k,i)=>layers[i].args[0]===bundle[k]),
            'peak layer order '+id);
        }else check(layers.length===1&&layers[0].args[0]===f.sprite.surface,'stale layer '+id+' '+label);
        stages.push([label,layers.length]);
        if(event)events.push([label,event.pulseSequence]);
        if(label==='shot'){
          check(event&&event.sourceId===p.id&&event.pulseSequence===sequence,'missing launch '+id);
          const shot=feedback.shots[0];
          check(feedback.shots.length===1&&shot.carrierAnchored&&trace.length===16,'missing trace '+id);
          // Measure the actual bitmap call, independent of the pose and inverse projection.
          const {args:[surface,x,y,sx,sy],matrix}=layers[0];
          const [tx,ty]=f.sprite.longTip;
          const pixel=matrix.transformPoint({x:x+tx*sx/surface.width,y:y+ty*sy/surface.height});
          function project([x,y,z]){
            const dx=x-camera.x,dz=z-camera.z,d=dx*sin+dz*cos;
            const pos=crop.transformPoint({x:w/2+(dx*cos-dz*sin)*focal/d,y:h/2-(y-eye)*focal/d});
            return [round(pos.x),round(pos.y)];
          }
          const alpha=ctx.getImageData(Math.round(pixel.x)-4,Math.round(pixel.y)-4,9,9).data;
          let opaque=0;
          for(let i=3;i<alpha.length;i+=4)if(alpha[i]>=96)opaque++;
          launch={point:[round(pixel.x),round(pixel.y)],carrier:project(event.from),
            trace:project(trace[0].points[0]),opaque,kick:round(kick),roll:round(f.carryAngle),
            faces:trace.length,anchored:shot.carrierAnchored,hit:shot.hit};
          firstTrace=shot;
          steadyOrigin=[...shot.from];
        }else if(firstTrace&&label!=='settled'){
          check(feedback.shots.length===1&&feedback.shots[0]===firstTrace&&
            firstTrace.born===t&&firstTrace.from.every((v,i)=>v===steadyOrigin[i]),
            'reanchored trace '+id);
        }else check(!feedback.shots.length&&!trace.length,'stale trace '+id+' '+label);
        // Capture the full packaged arena pass independently of the isolated bitmap measurement.
        if(example>=0&&['idle','run','start','peak','away','return','last','shot','next'].includes(label)){
          const now=example*5000+time;
          view.longEmitterFeedback.update({roundId:1,phase:'playing',players:[p]},p.id,{play(){}},now);
          view.render(p,[],yaw,now,true,[],[],[],null);
          if(label==='shot')check(view.longEmitterFeedback.shots[0]?.carrierAnchored,'arena anchor '+id);
        }
        if(photo>=0&&example>=0){
          const x=18+photo*446,y=110+example*278;
          if(!photo)text(18,y-9,15,team==='cyan'?'#97e4f2':'#f4c383',
            name+'    ·    '+team+'    /    '+captions[example]);
          ink.drawImage(view.canvas,261,144,699,396,x,y,428,242);
        }
      }
      const start=260,peak=start+Math.round(duration*.44);
      step(base,0,'idle');
      step(sprint,50,'run');
      step(loading(duration),start,'start');
      step(loading(duration-(peak-start)),peak,'peak',0);
      let t;
      if(returned){
        const away={...sprint,activeSlot:knife.slot,activeSkinId:knife.key+'-base',deviceKey:knife.key,longAmmo:null};
        step(away,peak+16,'away',scenario==='equip'?1:-1);
        if(scenario==='cancel')step({...sprint,longAmmo:{...ammo,reloadStartedSequence:1}},peak+200,'return',1);
        t=peak+216;
      }else{
        step(loading(12),start+duration-12,'last',1);
        t=start+duration+8+(sequence-1)*cadence[slot-18];
      }
      const distance=scenario==='cancel' ? .48 : 9,hit=scenario==='equip';
      const use={sourceId:actor.id,slot,pulseSequence:sequence,weaponId:key,skinId:key+'-base',
        outcome:hit?'hit':'miss',targetId:hit?'R':null,x:camera.x+distance*sin,y:eye,z:camera.z+distance*cos};
      const fire={...base,pulseSequence:sequence,lastLongUse:use,sprinting:false,
        longAmmo:{...ammo,reloadStartedSequence:1,reloadCompletedSequence:returned?0:1,
          loaded:(returned?4:capacity)-sequence,reserve:returned?ammo.reserve:capacity+4}};
      step(fire,t,'shot');
      step({...fire},t,'repeat');
      step({...fire},t+16,'next',2);
      step({...fire},t+40,'recoil');
      step({...fire},t+360,'settled');
      rows.push({slot,team,scenario,w,sequence,stages,events,cues,duplicates,launch,remaining:feedback.shots.length});
    }
  }
  return {rows,sheet:sheet.toDataURL('image/webp',.95)};
}"""


MODULES = ('arena.js', 'world-renderer.js', 'loadout-view.js', 'long-emitter-view.js',
           'long-emitter-feedback.js', 'assets/arda/devices/held-firearm.js')


def verify(report, folder=None):
    """Validate the complete shot matrix and optionally the two arena sheets without launching a browser."""
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    assert set(report['modules']) == set(MODULES)
    assert set(report['modes']) == set(MODES)
    assert set(report['images']) == {mode+'.webp' for mode in MODES}
    assert len(report['commit']) == 40 and set(report['commit']) <= set('0123456789abcdef')
    assert report['chrome']
    for digest in [report['archiveSha256'], report['server'], report['mapRevision'],
                   *report['modules'].values(), *report['images'].values()]:
        assert len(digest) == 64
        assert set(digest) <= set('0123456789abcdef')
    assert len(set(report['images'].values())) == len(MODES)
    if folder is not None:
        for name, digest in report['images'].items():
            data = (Path(folder)/name).read_bytes()
            assert data[8:12] == b'WEBP' and sha256(data).hexdigest() == digest
    cases = frames = split_frames = duplicates = 0
    worst = 0
    sizes = dict(SIZES)
    for mode, rows in report['modes'].items():
        pending = set(product(range(18, 35), TEAMS, sizes, CASES))
        points = {}
        for row in rows:
            slot, team, w, scenario = (row[k] for k in ('slot', 'team', 'w', 'scenario'))
            key = slot, team, w, scenario
            assert key in pending, key
            pending.remove(key)
            seq = 3 if scenario == 'collapsed' else 1
            assert row['sequence'] == seq and row['events'] == [['shot', seq]], key
            assert row['duplicates'] == row['remaining'] == 0, key
            cues = ['pulse']
            if scenario in ('complete', 'collapsed'):
                cues.append('long-reload-complete')
            elif scenario == 'equip':
                cues.append('long-hit')
            assert row['cues'] == cues, key
            separate = slot in SPLIT and mode == 'no-preference'
            middle = {'cancel': ['away', 'return'], 'equip': ['away']}.get(scenario, ['last'])
            stages = ['idle', 'run', 'start', 'peak', *middle, 'shot', 'repeat', 'next', 'recoil', 'settled']
            assert row['stages'] == [[s, 3 if separate and s == 'peak' else 1] for s in stages], key
            launch = row['launch']
            assert launch['faces'] == 16 and launch['anchored'] is True and launch['hit'] is (scenario == 'equip'), key
            if mode == 'reduce':
                assert launch['kick'] == launch['roll'] == 0, key
            else:
                assert 0 < launch['kick'] <= 1 and launch['roll'] == -.135, key
            point = launch['point']
            assert len(point) == 2 and 0 < point[0] < w and 0 < point[1] < sizes[w], key
            assert 1 <= launch['opaque'] <= 81, key
            # An interrupted reload and an equip in this same update must both return to the same muzzle.
            assert points.setdefault((slot, team, w), point) == point, key
            for source in ('carrier', 'trace'):
                drift = dist(point, launch[source])
                assert drift < .01, (key, source, drift)
                worst = max(worst, drift)
            cases += 1
            frames += len(stages)
            split_frames += separate
            duplicates += row['duplicates']
        assert not pending, pending
    return dict(cases=cases, frames=frames, splitFrames=split_frames, duplicateOrigins=duplicates,
                maxErrorPx=round(worst, 6))


def capture(game, out, receipt):
    from playwright.sync_api import sync_playwright
    from goldspoke_checks_masks import OPEN
    from prismline_art import LOAD
    import verify_web_package as package

    game, out = game.resolve(), out.resolve()
    record = json.loads(receipt.read_bytes())
    inventory = (game/'SHA256SUMS').read_bytes()
    assert sha256(inventory).hexdigest() == record['inventorySha256']
    expected = {line[66:]: line[:64] for line in inventory.decode().splitlines()}
    expected['SHA256SUMS'] = record['inventorySha256']
    assert package.hashes(game) == expected and expected[package.DLL] == record['serverSha256']
    report = dict(commit=record['commit'], archiveSha256=record['sha256'], server=record['serverSha256'],
                  modules={k: expected['wwwroot/'+k] for k in MODULES}, images={}, modes={})
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            report['chrome'] = browser.version
            for mode in MODES:
                page = browser.new_page(viewport=dict(width=960, height=540), reduced_motion=mode)
                errors = []
                page.on('pageerror', lambda err: errors.append(str(err)))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                page.evaluate(OPEN)
                report['mapRevision'] = page.evaluate(LOAD, 'gyumri')
                assert report['mapRevision'] == record['worlds']['gyumri']
                result = page.evaluate(PROBE, dict(profiles=PROFILES, cadence=CADENCE, sizes=SIZES, teams=TEAMS,
                                                   scenarios=CASES, split=SPLIT, mode=mode))
                assert not errors, errors
                data = b64decode(result['sheet'].split(',')[1])
                name = mode+'.webp'
                (out/name).write_bytes(data)
                report['images'][name] = sha256(data).hexdigest()
                report['modes'][mode] = result['rows']
                page.close()
    print(verify(report, out))
    (out/'summary.json').write_text(json.dumps(report, separators=(',', ':'))+'\n', encoding='utf8')


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', required=True, type=Path)
    if not __debug__:
        parser.error('Assertions must be enabled')
    capture(**vars(parser.parse_args()))
