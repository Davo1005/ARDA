"""Measure cached canvas RGBA storage under ARDA equipment changes in Chrome.

Only retained first-person sprite surfaces are counted. This excludes reload
layers, worker/transient pixels, canvas backing copies and the browser heap.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

# width, height, team, non-base finishes, draws while in flight
STEPS = (
    ('wide', 1280, 540, 'cyan', False, [19]),
    ('narrow', 320, 568, 'cyan', False, [19, 27]),
    ('return', 1280, 540, 'cyan', False, [19]),
    ('finish', 1280, 540, 'cyan', True, []),
    ('team', 1280, 540, 'amber', True, [19]),
    ('rotate', 568, 320, 'amber', True, [19]),
    ('restore', 1280, 540, 'amber', True, [19]),
    ('repeat', 1280, 540, 'amber', True, [19]),
)
PAINTED = (19, 25, 27, 33)
SLOTS = tuple(range(18, 36))

PROBE = """async ({steps,painted,profiles})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {playableTiles,isFirearm,knifeSlot}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {supportForGrip}=await import('/assets/arda/devices/held-firearm.js');
  const {firearmCamera}=await import('/assets/arda/devices/firearm-studio.js');
  const {gloveRig}=await import('/assets/arda/devices/gloves.js');
  const {bladeImage}=await import('/assets/arda/devices/held-blade.js');
  const check=(condition,msg)=>{if(!condition)throw Error(msg)};
  const slots=playableTiles.filter(t=>isFirearm(t.slot)||t.slot===knifeSlot);
  const c=document.createElement('canvas'),ctx=c.getContext('2d',{willReadFrequently:true});
  document.body.replaceChildren(c);
  const hash=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),
      b=>b.toString(16).padStart(2,'0')).join('');
  const view=new HeldDeviceView(),rows=[],catalog=[],expected=new Map(),ids=new WeakMap();
  const bytes=s=>4*s.surface.width*s.surface.height;
  let cache,peak=0,limit=0,serial=0,writes=0,clock=0;
  const total=()=>cache?[...cache.values()].reduce((n,s)=>n+bytes(s),0):0;
  // Observe actual inserts. A delete + reinsert for priority is not an eviction.
  const set=Map.prototype.set;
  Map.prototype.set=function(k,v){
    const ret=set.call(this,k,v);
    if(typeof k==='string'&&/^(512|720)[/](cyan|amber)[/]/.test(k)&&v?.surface){
      cache??=this;
      check(cache===this,'multiple hand caches');
      if(!ids.has(v)){
        ids.set(v,++serial);writes++;
        catalog.push([k,v.surface.width,v.surface.height]);
      }
      peak=Math.max(peak,total());limit=Math.max(limit,cache.size);
    }
    return ret;
  };
  const WorkerBase=window.Worker;
  let worker,delay=false,active=0,maxActive=0;
  window.Worker=class extends WorkerBase{
    constructor(url,options){
      super(url,options);
      if(!new URL(url,location.href).pathname.endsWith('/equip-worker.js'))return;
      worker=this;this.jobs=[];this.replies=0;
      maxActive=Math.max(maxActive,++active);
      this.done=new Promise(resolve=>this.finish=resolve);
      this.held=new Promise(resolve=>this.hold=resolve);
      this.addEventListener('message',event=>{
        check(event.data?.image,'worker returned no surface');
        this.replies++;
        if(delay){event.stopImmediatePropagation();this.hold(event)}
      });
    }
    postMessage(job,...rest){
      if(this.jobs)this.jobs.push([job.slot,job.scale,job.team,job.skin??'']);
      super.postMessage(job,...rest);
    }
    terminate(){
      if(this.finish&&!this.stopped){this.stopped=true;active--;this.finish()}
      super.terminate();
    }
  };
  async function bounded(wait){
    let timer;
    try{return await Promise.race([wait,new Promise((_,fail)=>{
      timer=setTimeout(()=>fail(Error('worker timeout')),90000);
    })])}finally{clearTimeout(timer)}
  }
  function player(team,finish,slot){
    const equippedSkinIdsBySlot={};
    for(const t of slots){
      equippedSkinIdsBySlot[t.slot]=finish&&painted.includes(t.slot)?
        finishFamily(t.key).finishes[0].id:t.key+'-base';
    }
    const [capacity,reloadDurationMs]=profiles[slot-18]??[0,0];
    return {id:'A',team,modelId:'fitter',activeSlot:slot,deviceKey:slots.find(t=>t.slot===slot).key,
      activeSkinId:equippedSkinIdsBySlot[slot],equippedSkinIdsBySlot,spawnSequence:1,
      pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,yaw:0,grounded:true,landingSequence:0,
      weaponReady:true,longAmmo:capacity?{loaded:capacity,capacity,reloadDurationMs,
      reloading:false,emptySequence:0}:null};
  }
  const keyFor=(p,scale)=>[scale,p.team,p.activeSlot,skinForPlayerDevice(p)].join('/');
  function paint(p,scale){
    const now=clock+=300, kick=view.observe(p,now);
    const frame=view.frame(ctx,p,now,1,kick);
    ctx.clearRect(0,0,c.width,c.height);
    view.draw(ctx,p,now,1,kick,frame);
    check(frame?.sprite===cache?.get(keyFor(p,scale))&&frame.sprite.scale===scale,
      'wrong cache key '+keyFor(p,scale));
    return frame.sprite;
  }
  // Hold a real worker message until after the next preparation has taken over.
  c.width=320;c.height=568;delay=true;
  view.prepareLoadout(player('amber',true,19),c,false);
  const previous=worker,event=await bounded(previous.held);
  delay=false;
  for(const [name,w,h,team,finish,early] of steps){
    c.width=w;c.height=h;
    const scale=w===1280?720:512,players=slots.map(t=>player(team,finish,t.slot));
    const before=cache?new Map([...cache].map(([k,v])=>[k,ids.get(v)])):new Map();
    const resident=players.filter(p=>before.has(keyFor(p,scale))).map(p=>p.activeSlot);
    const start=writes;
    worker=null;
    const current=player(team,finish,19),resize=['narrow','return','rotate','restore','repeat'].includes(name);
    const ahead=[];
    if(resize){
      ahead.push(ids.get(paint(current,scale)));
      view.resizeLoadout?.(current,c);
    }else{
      view.prepareLoadout(current,c,false);
    }
    if(!rows.length){
      check(previous.stopped&&worker,'worker was not replaced');
      previous.onmessage(event);
      check(!cache?.size&&previous.jobs.length===1,'canceled reply wrote to cache');
    }
    const pending=worker;
    if(resize||name==='wide'||name==='team'){
      view.prioritizeEquip?.(28);
      view.prioritizeEquip?.(29);
    }
    for(const slot of early.slice(ahead.length))ahead.push(ids.get(paint(player(team,finish,slot),scale)));
    c.width=w-2;
    view.resizeLoadout?.(current,c);
    c.width=w;
    view.resizeLoadout?.(current,c);
    check(worker===pending,'same-scale resize restarted queue');

    if(worker){
      await bounded(worker.done);
      check(worker.jobs.length===worker.replies,'incomplete preparation '+name);
      for(const [slot,res,side,skin] of worker.jobs){
        check(res===scale&&side===team&&skin===(skinForPlayerDevice(player(team,finish,slot))??''),
          'wrong worker request '+name);
      }
    }
    const prepared=total(),ready=[...cache.values()].map(v=>ids.get(v));
    const hits=[],drawn=[],actual=[],reference=[];
    for(const p of players){
      const k=keyFor(p,scale);
      if(cache.has(k))hits.push(p.activeSlot);
      const sprite=paint(p,scale),surface=sprite.surface;
      drawn.push(ids.get(sprite));
      if(early.includes(p.activeSlot))
        check(ids.get(sprite)===ahead[early.indexOf(p.activeSlot)],'overwrote early surface');
      const rgba=surface.getContext('2d').getImageData(0,0,surface.width,surface.height).data;
      actual.push(await hash(rgba));
      if(!expected.has(k)){
        const tool=selectedProp(p.activeSlot,skinForPlayerDevice(p)),grip=supportForGrip(p.activeSlot);
        const image=sprite.blade?bladeImage(tool,p.activeSlot,team,scale):
          firearmCamera(!!grip,tool.mesh.faces.some(f=>f.magazine),scale).render([tool,gloveRig(grip,team)]);
        expected.set(k,await hash(image.pixels));
      }
      reference.push(expected.get(k));
      check(actual.at(-1)===reference.at(-1),'wrong team or finish '+k);
    }
    const signature=list=>hash(new TextEncoder().encode(list.join('/')));
    rows.push({name,resident,ready,jobs:worker?.jobs.map(j=>j[0])??[],ahead,drawn,hits,
      retained:[...cache.values()].map(v=>ids.get(v)),created:writes-start,
      prepared,bytes:total(),actual:await signature(actual),expected:await signature(reference)});
  }
  Map.prototype.set=set;window.Worker=WorkerBase;
  return {rows,catalog,peak,limit,resizeHook:!!view.resizeLoadout,priorityHook:!!view.prioritizeEquip,
    capacity:playableTiles.length,maxActive,active,
    canceled:{jobs:previous.jobs.length,replies:previous.replies,stopped:previous.stopped}};
}"""


def digest(raw):
    return sha256(raw).hexdigest()


PRIORITY = (19, 35, 18, 33, 27, 24, 26, 30, 25, 20, 21, 22, 23, 28, 29, 31, 32, 34)
FINISH = dict(zip(PAINTED, ('m4a4-cable-crossing', 'tec-9-glass-dragonfly',
                             'awp-tern-flight', 'ak-47-soundings')))
RESIZES = ('narrow', 'return', 'rotate', 'restore')


def verify(data, folder, *, retain_active=False):
    """Replay cache inserts and FIFO eviction using only the exported measurements."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    assert data['capacity'] == data['limit'] == 21
    assert data['maxActive'] == 1 and data['active'] == 0
    assert data['canceled'] == dict(jobs=1, replies=1, stopped=True)
    assert data['resizeHook'] is data['priorityHook'] and type(data['resizeHook']) is bool
    for key, length in [('commit', 40), ('archiveSha256', 64), ('serverSha256', 64)]:
        assert len(data[key]) == length and all(c in '0123456789abcdef' for c in data[key])
    catalog, cache, sizes, signatures = data['catalog'], {}, {}, {}
    assert len(data['rows']) == len(STEPS)
    index = peak = 0

    def storage():
        return sum(sizes[key] for key in cache)

    def insert(key):
        nonlocal index, peak
        if key not in cache:
            if len(cache) == data['capacity']:
                del cache[next(iter(cache))]
            actual, w, h = catalog[index]
            assert key == actual and 0 < w <= 2048 and 0 < h <= 2048
            assert sizes.setdefault(key, 4*w*h) == 4*w*h
            index += 1
            cache[key] = index
            peak = max(peak, storage())
        return cache[key]

    for spec, row in zip(STEPS, data['rows']):
        name, width, height, team, painted, early = spec
        scale = 720 if min(.48*width, .76*height) >= 400 else 512
        keys = {s: f"{scale}/{team}/{s}/" + (FINISH.get(s, '') if painted else '') for s in SLOTS}
        resize = name in RESIZES or name == 'repeat'
        start = index
        assert row['name'] == name
        assert row['resident'] == [s for s in SLOTS if keys[s] in cache]
        if retain_active and name in RESIZES:
            # The visible starter is still cached at the old size before
            # the first new-size frame, including its equipped finish.
            prior = ('512' if scale == 720 else '720') + keys[19][3:]
            cache[prior] = cache.pop(prior)
        ahead = [insert(keys[19])] if resize else []
        queue = []
        if not resize or (data['resizeHook'] and name != 'repeat'):
            for slot in PRIORITY:
                k = keys[slot]
                if k in cache:
                    cache[k] = cache.pop(k)
                else:
                    queue.append(slot)
        # The first job is in flight. The most recent intent leads remaining work.
        if data['priorityHook'] and name != 'finish':
            for slot in (28, 29):
                if slot in queue[2:]:
                    queue.remove(slot)
                    queue.insert(1, slot)
        ahead.extend(insert(keys[s]) for s in early[len(ahead):])
        assert row['ahead'] == ahead
        jobs = [s for i, s in enumerate(queue) if not i or keys[s] not in cache]
        assert row['jobs'] == jobs, name
        for s in jobs:
            insert(keys[s])
        assert row['ready'] == list(cache.values()) and row['prepared'] == storage()
        hits, drawn = [], []
        for s, key in keys.items():
            if key in cache:
                hits.append(s)
            drawn.append(insert(key))
        assert row['hits'] == hits and row['drawn'] == drawn
        assert [drawn[SLOTS.index(s)] for s in early] == ahead
        assert row['retained'] == list(cache.values()) and row['bytes'] == storage()
        assert row['created'] == index-start
        assert row['actual'] == row['expected'] and len(row['actual']) == 64
        assert signatures.setdefault((scale, team, painted), row['actual']) == row['actual']
    assert len(set(signatures.values())) == len(signatures)
    assert index == len(catalog) and peak == data['peak']


def capture(game, receipt, out, *, retain_active=False):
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
            page = browser.new_page(viewport=dict(width=1280, height=540), reduced_motion='reduce')
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.port}/health')
            report = page.evaluate(PROBE, dict(steps=STEPS, painted=PAINTED, profiles=PROFILES))
            assert not errors, errors
            report.update(commit=record['commit'], archiveSha256=record['sha256'],
                          serverSha256=record['serverSha256'], chrome=browser.version)
    verify(report, out, retain_active=retain_active)
    changed = [r for r in report['rows'] if r['name'] in RESIZES]
    hits = sum(len(r['hits']) for r in changed)
    print(f"{hits}/72 resize hits, {len(report['catalog'])-report['limit']} evictions, "
          f"{report['peak']} peak cached RGBA bytes")
    (out/'summary.json').write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', required=True, type=Path)
    parser.add_argument('--retain-active', action='store_true', help='Expect reuse of the equipped hand on rotation back')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    capture(args.game, args.receipt, args.out, retain_active=args.retain_active)
