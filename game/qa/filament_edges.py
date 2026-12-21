"""Replay a strafe, sprint interruption and shot in an extracted ARDA player."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory


SPLIT = (19, 24, 25, 26, 30, 33)
SIZES = ((960, 540), (640, 360))
TEAMS = ('cyan', 'amber')
PHASES = (10, 18, 23, 27, 31, 36, 40, 44)
# The same gait and interrupt sequence runs with the packaged capacity and duration.
PROFILES = ((10, 950), (12, 1200), (6, 1450), (7, 1580), (14, 1320), (8, 1250),
            (18, 1100), (15, 1030), (16, 1160), (5, 1780), (18, 1140), (15, 1270),
            (16, 1350), (11, 920), (22, 1430), (12, 1270), (17, 1050))


REPLAY = """async ({sizes,teams,phases,profiles,split,sidearms})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles,isFirearm,scopeSlot}=await import('/assets/loadout/ui/device-tiles.js');
  const check=(ok,msg)=>{if(!ok) throw Error(msg)};
  const hash=async pixels=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',pixels)),
    n=>n.toString(16).padStart(2,'0')).join('');
  const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d',{willReadFrequently:true});
  const sheet=document.createElement('canvas'),ink=sheet.getContext('2d');
  const detail=document.createElement('canvas'),zoom=detail.getContext('2d');
  detail.width=1456;detail.height=932;
  zoom.fillStyle='#101b23';zoom.fillRect(0,0,detail.width,detail.height);
  zoom.imageSmoothingEnabled=false;
  zoom.fillStyle='#f3f7f8';zoom.font='600 17px Segoe UI';
  zoom.fillText('COALCLAY     /     STRAFE TO SPRINT     ·     EXISTING CUFF EDGE     ·     4×',16,29);
  sheet.width=1488;sheet.height=1500;
  ink.fillStyle='#101b23';ink.fillRect(0,0,sheet.width,sheet.height);
  ink.fillStyle='#eef4f5';ink.font='600 20px Segoe UI';
  ink.fillText('ARDA     /     COALCLAY     ·     STRAFE TO SPRINT',20,32);
  ink.font='600 15px Segoe UI';
  for(const [i,team] of teams.entries()){
    ink.fillStyle=i?'#f8cd90':'#abdbf7';
    for(const [j,phase] of [31,44].entries())
      ink.fillText(team.toUpperCase()+'     /     '+phase+'%',20+(2*i+j)*367,65);
  }
  const bg=document.createElement('canvas'),records=[],scopes=[],borders=new WeakMap(),plates={};
  const draw=ctx.drawImage.bind(ctx);
  let layers=[];
  ctx.drawImage=(...args)=>{layers.push({args,matrix:ctx.getTransform()});draw(...args)};
  function edge(surface){
    if(borders.has(surface))return borders.get(surface);
    const {width:w,height:h}=surface,a=surface.getContext('2d'),pixels=[];
    for(const [x,y,sx,sy] of [[0,0,w,1],[0,h-1,w,1],[0,0,1,h],[w-1,0,1,h]]){
      const rgba=a.getImageData(x,y,sx,sy).data;
      for(let i=0;i<sx*sy;i++)if(rgba[i*4+3]>=96)pixels.push([x+i%sx,y+Math.floor(i/sx)]);
    }
    borders.set(surface,pixels);
    return pixels;
  }
  async function measure(frame){
    const {width:w,height:h}=canvas;
    const rgba=ctx.getImageData(0,0,w,h).data,alpha=new Uint8Array(w*h);
    let cuts=0,clear=Infinity,area=0,x0=w,y0=h,x1=0,y1=0;
    let cx=w,cy=h,ux=0,uy=0;
    for(const {args:[layer,u,v,sx,sy],matrix} of layers){
      for(const [a,b] of edge(layer)){
        const {x,y}=matrix.transformPoint({x:u+a*sx/layer.width,y:v+b*sy/layer.height});
        if(x>=2&&y>=2&&x<w-2&&y<h-2){
          cuts++;cx=Math.min(cx,x);cy=Math.min(cy,y);ux=Math.max(ux,x);uy=Math.max(uy,y);
        }
      }
    }
    for(let i=0;i<alpha.length;i++){
      alpha[i]=rgba[i*4+3];
      if(alpha[i]<96)continue;
      const x=i%w,y=Math.floor(i/w);
      area++;clear=Math.min(clear,(x-w/2)**2+(y-h/2)**2);
      x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x+1);y1=Math.max(y1,y+1);
    }
    const {sprite,unit}=frame;
    const [x,y]=sprite.longTip??sprite.grip;
    const point=layers[0].matrix.transformPoint({
      x:frame.x+x*unit/sprite.scale,y:frame.y+y*unit/sprite.scale});
    return {alpha:await hash(alpha),rgba:await hash(rgba),clear:+Math.sqrt(clear).toFixed(2),
      cuts,area,box:[x0,y0,x1,y1],layers:layers.length,point:[+point.x.toFixed(3),+point.y.toFixed(3)],
      ...(cuts?{clip:[Math.floor(cx),Math.floor(cy),Math.ceil(ux),Math.ceil(uy)]}:{})};
  }
  for(const [w,h] of sizes){
    canvas.width=w;canvas.height=h;
    view.canvas.style.cssText='display:block;width:'+w+'px;height:'+h+'px';
    const actor={id:'C',team:'cyan',modelId:'fitter',spawnSequence:1,grounded:true,
      x:-15,y:0,z:-8,yaw:Math.PI/2,pulseSequence:0,landingSequence:0,lastLongUse:null};
    view.scoped=false;
    view.render(actor,[],actor.yaw,1000,false,[],[],[],null);
    bg.width=w;bg.height=h;bg.getContext('2d').drawImage(view.canvas,0,0);
    for(const [index,team] of teams.entries()){
      const optic=playableTiles.find(tile=>tile.slot===scopeSlot);
      view.scoped=true;
      view.render({...actor,team,activeSlot:scopeSlot,deviceKey:optic.key},[],actor.yaw,1100,true,[],[],[],null);
      const scope=view.ctx.getImageData(0,0,w,h).data;
      check(scope[0]===17&&scope[1]===19&&scope[2]===20,'optic mask');
      scopes.push({team,w,sha256:await hash(scope)});
      view.scoped=false;
      for(const {slot,key,name} of playableTiles){
        const gun=isFirearm(slot),tracked=split.includes(slot),id=[slot,team,w].join('/');
        const [capacity,duration]=profiles[slot-18]??[0,0];
        const ammo={capacity,loaded:4,reserve:capacity*2,reloading:false,reloadRemainingMs:0,
          reloadDurationMs:duration,reloadStartedSequence:0,reloadCompletedSequence:0};
        const base={...actor,team,deviceKey:key,activeSlot:slot,activeSkinId:key+'-base',
          longAmmo:gun?ammo:null};
        const held=new HeldDeviceView(),control=new HeldDeviceView(),poses={};
        let first;
        function paint(view,p,t){
          const kick=view.observe(p,t),f=view.frame(ctx,p,t,1,kick);
          check(f?.sprite.scale===(w===960?720:512),'scale '+id);
          ctx.clearRect(0,0,w,h);layers=[];
          view.draw(ctx,p,t,1,kick,f);
          check(ctx.getTransform().isIdentity,'canvas state '+id);
          return f;
        }
        async function sample(tag,p,t){
          const f=paint(held,p,t);
          first??=f.sprite;
          check(f.sprite===first,'sprite changed '+id);
          const layered=tracked&&typeof tag==='number';
          if(layered){
            const cache=first.reloadLayers();
            check(['magazine','receiver','support'].every((k,i)=>layers[i]?.args[0]===cache[k]),
              'split order '+id);
          }else check(layers.length===1&&layers[0].args[0]===first.surface,'residual layer '+id);
          const m=poses[tag]=await measure(f);
          if(sidearms&&tag===44&&[18,31].includes(slot)&&index===Number((slot===31)!==(w===640))){
            ctx.globalCompositeOperation='destination-over';draw(bg,0,0);ctx.globalCompositeOperation='source-over';
            const plate=document.createElement('canvas');
            plate.width=Math.round(.6*w);plate.height=h/2;
            plate.getContext('2d').drawImage(canvas,plate.width-w,plate.height-h);
            plates[[slot,team,w].join('-')]=plate.toDataURL();
          }
          if(m.cuts){
            const col=2*index+Number(tag===44),row=2*Number(w===640)+Number(slot===31);
            const x=16+col*360,y=70+row*218;
            const [x0,y0,x1,y1]=m.clip;
            const left=Math.min(w-86,Math.max(0,Math.round((x0+x1)/2)-43));
            const top=Math.min(h-45,Math.max(0,Math.round((y0+y1)/2)-22));
            ctx.globalCompositeOperation='destination-over';draw(bg,0,0);ctx.globalCompositeOperation='source-over';
            zoom.fillStyle=index?'#f8cd90':'#abdbf7';zoom.font='600 14px Segoe UI';
            zoom.fillText(name+'    '+w+'×'+h+'    '+team+'    '+tag+'%    '+m.cuts+' px',x,y-9);
            zoom.drawImage(canvas,left,top,86,45,x,y,344,180);
            zoom.strokeStyle='#ffcf73';zoom.lineWidth=1;
            zoom.strokeRect(x+4*(x0-left)-5,y+4*(y0-top)-5,4*(x1-x0)+10,4*(y1-y0)+10);
          }
          if(layered&&w===960&&(tag===31||tag===44)){
            ctx.globalCompositeOperation='destination-over';draw(bg,0,0);ctx.globalCompositeOperation='source-over';
            const x=20+(index*2+Number(tag===44))*367,y=82+split.indexOf(slot)*235;
            ink.drawImage(canvas,375,174,585,366,x,y,348,218);
            ink.fillStyle='#11212be6';ink.fillRect(x,y,116,27);
            ink.fillStyle='#f7f9fa';ink.fillText(name,x+8,y+18);
          }
          return f;
        }
        await sample('idle',base,0);
        control.observe(base,0);
        const move=(ms,sprinting)=>({...base,sprinting,z:actor.z+(index?-1:1)*ms*.003,
          x:actor.x+(sprinting?Math.max(0,ms-480)*.003:0)});
        for(const ms of [100,220,340]){
          const p=move(ms,false);
          if(ms===340)await sample('strafe',p,ms);else held.observe(p,ms);
          control.observe(p,ms);
        }
        if(gun){
          for(const phase of [0,...phases]){
            const ms=Math.round(duration*phase/100),t=400+ms;
            const moving=move(t,phase>=18);
            const reloading={...moving,longAmmo:{...ammo,reloading:true,
              reloadStartedSequence:1,reloadRemainingMs:duration-ms}};
            control.observe(moving,t);
            if(!phase)held.observe(reloading,t);
            else await sample(phase,reloading,t);
          }
          const t=416+Math.round(duration*.44);
          const cancel={...move(t,true),longAmmo:{...ammo,reloadStartedSequence:1}};
          await sample('cancel',cancel,t);
          paint(control,cancel,t);
          const clean=await hash(ctx.getImageData(0,0,w,h).data);
          check(clean===poses.cancel.rgba,'stale pose on interruption '+id);
          const stopped={...cancel,sprinting:false};
          held.observe(stopped,t+16);
          await sample('settled',stopped,t+430);
          const fired={...stopped,pulseSequence:1,lastLongUse:{sourceId:base.id,slot,
            pulseSequence:1,weaponId:key,skinId:key+'-base',outcome:'miss',x:5,y:1,z:-8}};
          const frame=await sample('shot',fired,t+500);
          const launch=()=>held.takeCarrierOrigin(ctx,frame,{x:0,z:0},0,1,650);
          const origin=launch();
          check(origin&&!launch(),'one launch '+id);
          const [x,y,z]=origin.from,[u,v]=poses.shot.point;
          check(Math.abs(w/2+x*650/z-u)<.01&&Math.abs(h/2-(y-1)*650/z-v)<.01,'muzzle '+id);
          await sample('recoil',fired,t+540);
          await sample('return',fired,t+900);
          records.push({w,team,slot,poses,clean});
        }else{
          await sample('sprint',move(380,true),380);
          records.push({w,team,slot,poses});
        }
      }
    }
  }
  return {records,scopes,gallery:sheet.toDataURL('image/webp',.96),contact:detail.toDataURL(),
    ...(sidearms?{plates}:{})};
}"""


def digest(raw):
    return sha256(raw).hexdigest()


def verify_images(report, folder):
    assert set(report['images']) == {'gallery.webp','contact.png'}
    for name, wanted in report['images'].items():
        assert digest((Path(folder)/name).read_bytes()) == wanted


def verify_views(report, *, original_cuffs):
    """Check the common coverage and pose invariants for extracted players."""
    records = report['records']
    expected = {(slot, team, w) for slot in range(18, 39) for team in TEAMS for w, _ in SIZES}
    assert len(records) == len(expected)
    assert {(r['slot'], r['team'], r['w']) for r in records} == expected
    assert len(report['scopes']) == 4
    assert {(r['team'], r['w']) for r in report['scopes']} == {(t, w) for t in TEAMS for w, _ in SIZES}
    progress = set(map(str, PHASES))
    actions = {'idle', 'strafe', 'cancel', 'settled', 'shot', 'recoil', 'return'} | progress
    for row in records:
        slot, w, poses = row['slot'], row['w'], row['poses']
        h = dict(SIZES)[w]
        assert set(poses) == (actions if slot < 35 else {'idle', 'strafe', 'sprint'})
        for tag, p in poses.items():
            assert p['layers'] == (3 if slot in SPLIT and tag in progress else 1)
            assert p['area'] > w*h*.004 and p['clear'] >= 10, (slot, w, tag, p)
            # Retain the two pre-existing cuff contacts in the control.
            existing = {(18,960):(11,16), (31,960):(7,16), (18,640):(5,9), (31,640):(2,9)}
            cuts = existing.get((slot,w), (0,0))[tag == '44'] if original_cuffs and tag in ('40','44') else 0
            assert p['cuts'] == cuts and ('clip' in p) == bool(cuts), (slot, w, tag, p['cuts'])
            assert len(p['alpha']) == len(p['rgba']) == 64
            if slot < 35:
                x, y = p['point']
                assert 0 < x < w and 0 < y < h, (slot, w, tag, p['point'])
        assert poses['idle']['rgba'] != poses['strafe']['rgba']
        if slot < 35:
            assert poses['idle'] == poses['settled'] == poses['return'], (slot, w)
            assert poses['cancel']['rgba'] == row['clean']
            assert poses['recoil']['rgba'] != poses['idle']['rgba']
    return expected, progress


def verify(report, before=None):
    """Validate measurements offline, permitting color-only changes in split reload frames."""
    expected, progress = verify_views(report, original_cuffs=True)
    records = report['records']
    if before is None:
        return
    verify(before)
    assert before['reference'] and not report['reference']
    assert report['scopes'] == before['scopes']
    assert report['mapRevision'] == before['mapRevision']
    changed = set()
    for new, old in zip(records, before['records'], strict=True):
        assert {k:v for k,v in new.items() if k != 'poses'} == {k:v for k,v in old.items() if k != 'poses'}
        for tag, pose in new['poses'].items():
            prior = old['poses'][tag]
            if pose == prior:
                continue
            slot = new['slot']
            assert pose['layers'] == 3 and slot in SPLIT and tag in progress, (slot, tag)
            assert pose == dict(prior, rgba=pose['rgba']), (slot, tag, pose, prior)
            changed.add((slot, new['team'], new['w']))
    assert changed == {case for case in expected if case[0] in SPLIT}, changed


def run_browser(game, out, receipt, compare, *, study=None):
    from playwright.sync_api import sync_playwright
    from goldspoke_checks_masks import OPEN
    from prismline_art import LOAD
    import verify_web_package as package

    game, out = game.resolve(), out.resolve()
    assert not compare or out != compare.resolve()
    record = json.loads(receipt.read_bytes())
    inventory = (game/'SHA256SUMS').read_bytes()
    assert digest(inventory) == record['inventorySha256']
    expected = {line[66:]: line[:64] for line in inventory.decode().splitlines()}
    expected['SHA256SUMS'] = digest(inventory)
    assert package.hashes(game) == expected and expected[package.DLL] == record['serverSha256']
    modules = ('arena.js', 'loadout-view.js', 'long-emitter-view.js',
               'assets/arda/devices/firearm-studio.js', 'assets/arda/devices/studio.js',
               'assets/arda/devices/held-firearm.js', 'assets/arda/devices/reload-worker.js')
    report = dict(reference=compare is None, commit=record['commit'], archiveSha256=record['sha256'],
                  server=record['serverSha256'], modules={k: expected['wwwroot/'+k] for k in modules})
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out) as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            report['chrome'] = browser.version
            errors = []
            page = browser.new_page(viewport=dict(width=960, height=540), reduced_motion='no-preference')
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.port}/health')
            page.evaluate(OPEN)
            report['mapRevision'] = page.evaluate(LOAD, 'gyumri')
            assert report['mapRevision'] == record['worlds']['gyumri']
            result = page.evaluate(REPLAY, dict(sizes=SIZES, teams=TEAMS, phases=PHASES,
                                                profiles=PROFILES, split=SPLIT, sidearms=study is not None))
            if study:
                study(page, result)
            assert not errors, errors
    return report, result


def capture(game, out, receipt, compare):
    report, result = run_browser(game, out, receipt, compare)
    pictures = {}
    for key, ext in [('gallery','webp'), ('contact','png')]:
        url = result.pop(key)
        assert url.startswith(f'data:image/{ext};base64,')
        pictures[key+'.'+ext] = b64decode(url.split(',')[1])
    report.update(result, images={k:digest(v) for k,v in pictures.items()})
    previous = json.loads((compare/'summary.json').read_bytes()) if compare else None
    if previous:
        verify_images(previous, compare)
    verify(report, previous)
    for name, raw in pictures.items():
        (out/name).write_bytes(raw)
    verify_images(report, out)
    (out/'summary.json').write_bytes((json.dumps(report, indent=2)+'\n').encode())
    print(f'Checked {len(report["records"])} team and size combinations, '
          f'{sum(len(x["poses"]) for x in report["records"])} held frames and four scoped views.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', required=True, type=Path)
    parser.add_argument('--compare', type=Path, help='Directory with the Pendulum reference run')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    capture(args.game, args.out, args.receipt, args.compare)
