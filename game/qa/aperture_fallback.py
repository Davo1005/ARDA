"""Exercise ARDA's first draw at a new hand scale with and without workers.

Use a fixed input clock during each reload. Timers cover observe, frame and
draw submission only. Readback, independent renders and worker waits are
outside the interval. These numbers are not display latency or measured FPS.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

MODES = ('normal', 'reload-blocked', 'both-blocked')
TEAMS = ('cyan', 'amber')
SLOTS = (19, 24, 25, 26, 30, 33, 27)
PHASES = ('fixed', 'fresh', 'settled', 'return', 'warm')

PRIME = """async ({team,slots,variant})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches)throw Error('prime motion');
  const c=document.createElement('canvas'),ctx=c.getContext('2d');
  const view=new HeldDeviceView(),Native=window.Worker;
  let count=0;
  window.Worker=class extends Native{
    constructor(...args){super(...args);count++}
  };
  for(const slot of slots)for(const scale of [512,720]){
    const {key}=playableTiles.find(t=>t.slot===slot);
    const mismatch=variant==='mismatch'&&scale===(team==='cyan'?512:720);
    const side=mismatch&&slot===19?(team==='cyan'?'amber':'cyan'):team;
    const skin=mismatch&&slot===24?finishFamily(key).finishes[0].id:key+'-base';
    const p={id:'P',team:side,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:skin,
      spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,yaw:0,grounded:true,
      landingSequence:0,weaponReady:true};
    c.width=scale===720?1280:320;c.height=scale===720?540:568;
    const frame=view.frame(ctx,p,1000,1,view.observe(p,1000));
    if(frame.sprite.scale!==scale||frame.motion)throw Error('prime scale');
  }
  window.Worker=Native;
  if(count)throw Error('unexpected reduced motion worker');
}"""


PROBE = """async ({mode,team,reduced,profiles,slots,variant})=>{
  // Explicit memory hints keep the policy tests independent of the host's RAM.
  const memory=variant==='low-memory'?2:variant==='unknown'?undefined:8;
  Object.defineProperty(navigator,'deviceMemory',{value:memory});
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp}=await import('/loadout-model.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {supportForGrip}=await import('/assets/arda/devices/held-firearm.js');
  const {firearmCamera,reloadImages}=await import('/assets/arda/devices/firearm-studio.js');
  const {gloveRig}=await import('/assets/arda/devices/gloves.js');
  const check=(ok,msg)=>{if(!ok)throw Error([mode,team,reduced,msg].join('/'))};
  check(matchMedia('(prefers-reduced-motion: reduce)').matches===reduced,'motion mismatch');
  const c=document.createElement('canvas'),ctx=c.getContext('2d',{willReadFrequently:true});
  document.body.replaceChildren(c);
  const draw=ctx.drawImage.bind(ctx),put=CanvasRenderingContext2D.prototype.putImageData;
  const workers={equip:[],reload:[],denied:[]},pending=new Set();
  const entries=[],reference=new Map(),surfaceHash=new WeakMap(),identity=new WeakMap();
  let sources=[],written=0,serial=0,phase='init';
  ctx.drawImage=(surface,...args)=>{sources.push(surface);draw(surface,...args)};
  CanvasRenderingContext2D.prototype.putImageData=function(image,...args){
    written+=image.data.byteLength;
    return put.call(this,image,...args);
  };
  window.Worker=class extends Worker{
    constructor(url,options){
      const path=new URL(url,location.href).pathname;
      const kind=path.endsWith('/equip-worker.js')?'equip':path.endsWith('/reload-worker.js')?'reload':null;
      if(kind&&(mode==='both-blocked'||(mode==='reload-blocked'&&kind==='reload'))){
        workers.denied.push(kind);
        throw new DOMException('Blocked in isolated test','SecurityError');
      }
      super(url,options);
      this.kind=kind;
      if(kind)this.addEventListener('message',event=>{
        check(event.data,'missing worker output');
        this.job[3]='ok';
        pending.delete(this);
      });
    }
    postMessage(job,...args){
      if(this.kind){
        check(!pending.has(this),'concurrent jobs on one worker');
        this.job=[phase,job.slot,job.scale,'pending'];
        workers[this.kind].push(this.job);
        pending.add(this);
      }
      super.postMessage(job,...args);
    }
    terminate(){
      if(pending.delete(this))this.job[3]='canceled';
      super.terminate();
    }
  };
  async function idle(){
    const limit=performance.now()+45000;
    while(pending.size){
      check(performance.now()<limit,'worker timeout');
      await new Promise(resolve=>setTimeout(resolve,8));
    }
  }
  const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
    b=>b.toString(16).padStart(2,'0')).join('');
  const sign=async list=>hash(new TextEncoder().encode(list.join('/')));
  async function fingerprint(surface){
    if(!surfaceHash.has(surface)){
      const {width:w,height:h}=surface;
      const rgba=surface.getContext('2d').getImageData(0,0,w,h).data;
      surfaceHash.set(surface,await hash(rgba));
    }
    return surfaceHash.get(surface);
  }
  async function expected(slot,team,scale,split){
    const id=[slot,team,scale,split].join('/');
    if(reference.has(id))return reference.get(id);
    const tool=selectedProp(slot,null),grip=supportForGrip(slot);
    const camera=firearmCamera(!!grip,tool.mesh.faces.some(f=>f.magazine),scale);
    const base=camera.render([tool,gloveRig(grip,team)]);
    const images=[base];
    if(split){
      const {magazine,receiver,support}=reloadImages(tool,{scale,team,support:grip});
      images.push(magazine,receiver,support);
    }
    const signature=await sign(await Promise.all(images.map(v=>hash(v.pixels))));
    reference.set(id,signature);
    return signature;
  }
  const primary=team==='cyan'?720:512,secondary=primary===720?512:720;
  function resize(scale){
    const [w,h]=scale===720?[1280,540]:[320,568];
    if(c.width!==w||c.height!==h){c.width=w;c.height=h}
  }
  for(const slot of slots){
    const view=new HeldDeviceView(),{key}=playableTiles.find(t=>t.slot===slot);
    const [capacity,reloadDurationMs]=profiles[slot-18];
    const split=slot!==27&&!reduced;
    const p={id:'A',team,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:key+'-base',
      spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,yaw:0,grounded:true,
      landingSequence:0,weaponReady:true,longAmmo:{loaded:3,capacity,reloadDurationMs,
      reloading:slot!==27,reloadStartedSequence:1,reloadRemainingMs:Math.round(reloadDurationMs*.69)}};
    phase='init';
    resize(primary);
    view.prepareLoadout(p,c,false,[slot]);
    await idle();
    if(variant!=='cold'){
      // A stationary frame lets the current job finish before the live reload.
      phase='rest';
      const rest={...p,longAmmo:{...p.longAmmo,reloading:false,reloadStartedSequence:0,reloadRemainingMs:0}};
      const kick=view.observe(rest,1000),frame=view.frame(ctx,rest,1000,1,kick);
      view.draw(ctx,rest,1000,1,kick,frame);
      await idle();
    }
    const poses={},snapshots=[],firstDisplay={};
    async function paint(tag,wanted){
      phase=tag;
      resize(wanted);
      // Start the same clean backing store even when the dimensions repeat.
      c.width=c.width;
      const w=c.width,h=c.height;
      ctx.clearRect(0,0,w,h);
      sources=[];written=0;
      const start=performance.now(),kick=view.observe(p,2000),frame=view.frame(ctx,p,2000,1,kick);
      const setup=performance.now();
      view.draw(ctx,p,2000,1,kick,frame);
      const end=performance.now(),bytes=written;
      check(frame?.sprite.gun&&ctx.getTransform().isIdentity,'frame');
      check(sources.length===(split?3:1),'layer count '+slot);
      const {surface,scale}=frame.sprite;
      if(!split)check(surface===sources[0],'stale surface');
      const parts=split?[surface,...sources]:[surface];
      for(const part of parts)if(!identity.has(part))identity.set(part,++serial);
      view.resizeLoadout(p,c,[slot]);
      const rgba=ctx.getImageData(0,0,w,h).data;
      let area=0,clear=Infinity,bottom=0;
      for(let i=0;i<w*h;i++)if(rgba[4*i+3]>=96){
        area++;if(i>=w*(h-1))bottom++;
        clear=Math.min(clear,(i%w-w/2)**2+(Math.floor(i/w)-h/2)**2);
      }
      check(area>0&&bottom>0,'invisible hand');
      const row=poses[tag]={scale,ids:parts.map(s=>identity.get(s)),bytes,
        setupUs:Math.round((setup-start)*1000),drawUs:Math.round((end-setup)*1000),
        area,bottom,clear:+Math.sqrt(clear).toFixed(2),display:await hash(rgba)};
      const first=firstDisplay[scale]??=rgba;
      let changed=0,delta=0,alpha=0;
      if(first!==rgba)for(let j=0;j<rgba.length;j+=4){
        if(rgba[j]===first[j]&&rgba[j+1]===first[j+1]&&rgba[j+2]===first[j+2]&&rgba[j+3]===first[j+3])continue;
        changed++;
        for(let k=0;k<4;k++)delta=Math.max(delta,Math.abs(rgba[j+k]-first[j+k]));
        alpha=Math.max(alpha,Math.abs(rgba[j+3]-first[j+3]));
      }
      row.diff=[changed,delta,alpha];
      snapshots.push({parts,row});
      await idle();
    }
    await paint('fixed',primary);
    await paint('fresh',secondary);
    await paint('settled',secondary);
    await paint('return',primary);
    await paint('warm',secondary);
    // Read source pixels only after every presentation in this sequence.
    for(const {parts,row} of snapshots){
      row.actual=await sign(await Promise.all(parts.map(fingerprint)));
      row.expected=await expected(slot,team,row.scale,split);
      check(row.actual===row.expected,'wrong layer pixels '+slot);
    }
    entries.push({slot,poses});
  }
  return {variant,mode,team,reduced,memory:navigator.deviceMemory??null,workers,entries};
}"""


def digest(raw):
    return sha256(raw).hexdigest()


BASELINE = 'f020edaab717d668e23e51bcbe6d239480a1c8b8'
PLAN = tuple(product(('resident', 'cold'), MODES, (False, True), TEAMS)) + tuple(
    product(('mismatch', 'low-memory', 'unknown'), ('normal',), (False,), TEAMS))
# Main thread canvas uploads by shape: receiver + magazine + support for a reload.
HAND_BYTES = {512: (2_159_616, 1_126_680, 1_933_440), 720: (4_266_496, 2_223_360, 3_825_488)}
RELOAD_BYTES = {512: (3_396_608, 2_913_344, 0), 720: (6_711_616, 5_759_744, 0)}


def verify(data, folder):
    """Validate the embedded surface, geometry, worker and upload evidence."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    for key, length in [('commit', 40), ('archiveSha256', 64), ('serverSha256', 64)]:
        assert len(data[key]) == length and all(c in '0123456789abcdef' for c in data[key])
    assert len(data['runs']) == len(PLAN)
    signatures, geometry, displays = {}, {}, {}
    for spec, run in zip(PLAN, data['runs']):
        variant, mode, reduced, team = spec
        assert tuple(run[k] for k in ('variant', 'mode', 'reduced', 'team')) == spec
        assert run['memory'] == {'low-memory': 2, 'unknown': None}.get(variant, 8)
        primary, secondary = (720, 512) if team == 'cyan' else (512, 720)
        slots = SLOTS if variant in ('resident', 'cold') else SLOTS[:2]
        assert tuple(e['slot'] for e in run['entries']) == slots
        cold, enabled = variant == 'cold', mode == 'normal' and not reduced
        speculative = (data['commit'] != BASELINE and enabled and variant in ('resident', 'unknown'))
        denied, equip, reload = [], [], []
        for entry in run['entries']:
            slot, poses = entry['slot'], entry['poses']
            shape = {25: 1, 27: 2}.get(slot, 0)
            split = not reduced and slot != 27
            if cold:
                if mode == 'both-blocked':
                    denied.append('equip')
                else:
                    equip.append(['init', slot, primary, 'ok'])
            if split and enabled:
                reload.append(['fixed' if cold else 'rest', slot, primary, 'ok'])
                reload.append(['fixed' if speculative else 'fresh', slot, secondary, 'ok'])
            elif split and 'reload' not in denied:
                denied.append('reload')
            assert tuple(poses) == PHASES
            assert set(poses['fixed']['ids']).isdisjoint(poses['fresh']['ids'])
            for tag, pose in poses.items():
                original = tag in ('fixed', 'return')
                size = primary if original else secondary
                first = poses['fixed' if original else 'fresh']
                assert pose['scale'] == size and pose['ids'] == first['ids']
                assert len(set(pose['ids'])) == len(pose['ids']) == (4 if split else 1)
                writes = 0
                if tag == 'fixed':
                    if cold and mode == 'both-blocked':
                        writes += HAND_BYTES[size][shape]
                    if split and (cold or not enabled):
                        writes += RELOAD_BYTES[size][shape]
                if tag == 'fresh':
                    if cold or variant == 'mismatch':
                        writes += HAND_BYTES[size][shape]
                    if split and not speculative:
                        writes += RELOAD_BYTES[size][shape]
                key = team, split, slot, size
                assert pose['bytes'] == writes, (spec, slot, tag, pose['bytes'], writes)
                assert min(pose['setupUs'], pose['drawUs']) >= 0
                assert pose['actual'] == pose['expected'] and len(pose['actual']) == 64
                assert signatures.setdefault(key, pose['actual']) == pose['actual']
                metrics = tuple(pose[k] for k in ('area', 'bottom', 'clear'))
                assert metrics[0] > 1000 and metrics[1] > 0 and metrics[2] >= 10
                assert geometry.setdefault(key, metrics) == metrics
                assert len(pose['display']) == 64
                displays.setdefault(key, set()).add(pose['display'])
                # Chrome's 720 TEC-9 blend can round two RGB pixels by one level.
                # Source pixels, alpha and all silhouette metrics remain exact.
                diff = pose['diff']
                if pose['display'] == first['display']:
                    assert diff == [0, 0, 0]
                else:
                    assert split and slot == 25 and size == 720 and diff == [2, 1, 0]
        assert run['workers'] == dict(equip=equip, reload=reload, denied=denied), spec
    for (_, split, slot, size), values in displays.items():
        assert len(values) <= (2 if split and slot == 25 and size == 720 else 1)


def stats(data):
    fresh = [e['poses']['fresh'] for r in data['runs'] if r['variant'] == 'resident'
             and r['mode'] == 'normal' and not r['reduced'] for e in r['entries'] if e['slot'] != 27]
    return dict(uploads=sum(p['bytes'] for p in fresh),
                medianUs=median(p['setupUs']+p['drawUs'] for p in fresh))


def capture(game, receipt, out):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from playwright.sync_api import sync_playwright
    from filament_edges import PROFILES
    import verify_web_package as package
    game, out = game.resolve(), out.resolve()
    record = json.loads(receipt.read_bytes())
    inventory = (game/'SHA256SUMS').read_bytes()
    assert digest(inventory) == record['inventorySha256']
    expected = {line[66:]:line[:64] for line in inventory.decode().splitlines()}
    expected['SHA256SUMS'] = digest(inventory)
    assert package.hashes(game) == expected and expected[package.DLL] == record['serverSha256']
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out) as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            errors = []
            report = dict(commit=record['commit'], archiveSha256=record['sha256'],
                          serverSha256=record['serverSha256'], chrome=browser.version, runs=[])
            for variant, mode, reduced, team in PLAN:
                page = browser.new_page(viewport=dict(width=1280, height=540),
                                        reduced_motion='reduce' if reduced or variant!='cold' else 'no-preference')
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                slots = SLOTS if variant in ('resident', 'cold') else SLOTS[:2]
                if variant != 'cold':
                    page.evaluate(PRIME, dict(team=team, slots=slots, variant=variant))
                    if not reduced:
                        page.emulate_media(reduced_motion='no-preference')
                row = page.evaluate(PROBE, dict(mode=mode, profiles=PROFILES, team=team,
                                                slots=slots, reduced=reduced, variant=variant))
                page.close()
                assert not errors, errors
                report['runs'].append(row)
                print(variant, mode, reduced, team, {k: len(v) for k, v in row['workers'].items()})
    verify(report, out)
    print(stats(report))
    (out/'summary.json').write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('receipt', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    capture(args.game, args.receipt, args.out)
