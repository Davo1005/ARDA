"""Hold real ARDA Chrome worker replies over swaps, resizes and hand eviction.

Logical RGBA bytes measure reachable hand canvases and their drawn reload
layers. The test does not estimate JS heap or GPU backing storage.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

CASES = ('plain', 'ready', 'scope', 'leave', 'evicted', 'latest', 'fallback', 'burst', 'pressure', 'retain')

PROBE = """async ({mode,profiles,split})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp}=await import('/loadout-model.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {supportForGrip}=await import('/assets/arda/devices/held-firearm.js');
  const {reloadImages}=await import('/assets/arda/devices/firearm-studio.js');
  const check=(v,msg)=>{if(!v)throw Error(mode+' '+msg)};
  const c=document.createElement('canvas'),ctx=c.getContext('2d',{willReadFrequently:true});
  document.body.replaceChildren(c);
  const view=new HeldDeviceView(),layers=new WeakMap(),steps=[],jobs=[],tests=[];
  const bytes=s=>4*s.width*s.height;
  let reused=null;
  let cache,written=0,clock=0,target='',peak=0,workerId=0,terminated=0,equip=null;
  const put=CanvasRenderingContext2D.prototype.putImageData,set=Map.prototype.set;
  CanvasRenderingContext2D.prototype.putImageData=function(image,...args){
    written+=bytes(image);
    return put.call(this,image,...args);
  };
  Map.prototype.set=function(k,v){
    const r=set.call(this,k,v);
    if(typeof k==='string'&&/^(512|720)[/](cyan|amber)[/]/.test(k)&&v?.surface){
      cache??=this;
      check(cache===this,'cache identity');
      peak=Math.max(peak,cache.size);
    }
    return r;
  };
  function snapshot(scale){
    let base=0,reload=0,count=0;
    for(const sprite of cache.values()){
      base+=bytes(sprite.surface);
      if(layers.has(sprite)){reload+=layers.get(sprite);count++}
    }
    steps.push({scale,base,reload,count,hands:cache.size});
  }
  async function bounded(p){
    let timer;
    try{return await Promise.race([p,new Promise((_,fail)=>{
      timer=setTimeout(()=>fail(Error('worker timeout '+mode)),45000);
    })])}finally{clearTimeout(timer)}
  }
  const pending=[];
  window.Worker=class extends Worker{
    constructor(url,options){
      super(url,options);
      const path=new URL(url,location.href).pathname;
      if(path.endsWith('/equip-worker.js')){
        equip=this;this.done=new Promise(resolve=>this.finish=resolve);
      }
      if(!path.endsWith('/reload-worker.js'))return;
      this.id=++workerId;
      this.addEventListener('message',event=>{
        event.stopImmediatePropagation();
        check(event.data?.magazine,'empty reply');
        this.out.event=event;
        this.out.resolve();
      });
    }
    postMessage(job,...args){
      if(this.id){
        const {scale,team,slot}=job,key=[scale,team,slot,''].join('/');
        const row={id:this.id,slot,scale,onTarget:key===target,cached:cache.has(key)};
        jobs.push(row);
        const out={worker:this,row,key};
        this.out=out;
        out.wait=new Promise(resolve=>out.resolve=resolve);
        pending.push(out);
      }
      super.postMessage(job,...args);
    }
    terminate(){
      if(this.id&&!this.stopped){this.stopped=true;terminated++;this.out?.resolve()}
      this.finish?.();
      super.terminate();
    }
  };
  async function drain(){
    while(pending.length){
      check(jobs.length<80,'excess jobs');
      const out=pending.shift(),{worker,key,row}=out;
      await bounded(out.wait);
      row.stopped=!!worker.stopped;
      row.reply=!!out.event;
      row.resident=cache.has(key);
      row.current=key===target;
      const start=written;
      if(out.event)worker.onmessage?.(out.event);
      row.allocated=written-start;
      if(row.allocated&&row.resident)layers.set(cache.get(key),row.allocated);
      if(worker.out===out)worker.out=null;
    }
  }
  const draw=ctx.drawImage.bind(ctx);
  let sources=[];
  ctx.drawImage=(surface,...args)=>{sources.push(surface);draw(surface,...args)};
  function actor(slot,team,reloading){
    const {key}=playableTiles.find(t=>t.slot===slot),[capacity,reloadDurationMs]=profiles[slot-18];
    return {id:'A',team,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:key+'-base',
      spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,yaw:0,grounded:true,
      landingSequence:0,weaponReady:true,longAmmo:{loaded:3,capacity,reloadDurationMs,
      reloading,reloadStartedSequence:reloading?1:0,reloadRemainingMs:Math.round(reloadDurationMs*.69)}};
  }
  function show(scale,slot,team='cyan',reloading=false){
    c.width=scale===720?1280:320;c.height=scale===720?540:568;
    target=[scale,team,slot,''].join('/');
    const p=actor(slot,team,reloading),now=clock+=200,kick=view.observe(p,now);
    const frame=view.frame(ctx,p,now,1,kick);
    sources=[];view.draw(ctx,p,now,1,kick,frame);
    check(cache.get(target)===frame.sprite&&sources.length===(reloading?3:1),'wrong layers '+slot);
    if(reloading)layers.set(frame.sprite,sources.reduce((sum,s)=>sum+bytes(s),0));
    return p;
  }
  async function fill(scale,team){
    const p=show(scale,27,team);
    equip=null;
    view.prepareLoadout(p,c,false);
    if(equip)await bounded(equip.done);
  }
  const hash=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),
    b=>b.toString(16).padStart(2,'0')).join('');
  async function compare(scale,slot,team='cyan'){
    const p=show(scale,slot,team,true);
    const ref=reloadImages(selectedProp(slot,p.activeSkinId),{support:supportForGrip(slot),scale,team});
    const actual=[],expected=[];
    for(const [i,key] of ['magazine','receiver','support'].entries()){
      const s=sources[i];
      actual.push(await hash(s.getContext('2d').getImageData(0,0,s.width,s.height).data));
      expected.push(await hash(ref[key].pixels));
    }
    check(actual.join()===expected.join(),'wrong pixels '+slot);
    const sign=list=>hash(new TextEncoder().encode(list.join('/')));
    tests.push({scale,slot,team,actual:await sign(actual),expected:await sign(expected)});
  }
  if(mode==='retain'){
    const origin=new WeakSet();
    for(const scale of [720,512,720]){
      const p=show(scale,19);
      equip=null;
      view.resizeLoadout(p,c);
      if(equip)await bounded(equip.done);
      await drain();
      await compare(scale,19);
      const identity=[cache.get(target).surface,...sources];
      if(!steps.length)identity.forEach(s=>origin.add(s));
      else if(scale===720)reused=identity.map(s=>origin.has(s));
      snapshot(scale);
    }
  }else if(mode==='pressure'){
    for(const [scale,team] of [[720,'cyan'],[512,'cyan'],[720,'cyan'],[512,'amber'],[720,'amber']]){
      await fill(scale,team);
      for(const slot of split)await compare(scale,slot,team);
      snapshot(scale);
    }
    await drain();
  }else{
    if(mode==='ready'){
      show(720,33);
      await drain();
    }
    show(720,19);
    await bounded(pending[0].wait);
    check(pending[0].event,'first message not intercepted');
    if(mode==='burst'){
      for(const [scale,slot] of [[512,24],[720,25],[512,26],[720,30],[512,33]]){
        show(scale,slot);
        await bounded(pending.at(-1).wait);
      }
      await drain();
      await compare(512,33);
      await drain();
    }else if(mode==='fallback'){
      await compare(720,19);
      const first=sources;
      await drain();
      await compare(720,19);
      check(first.every((s,i)=>s===sources[i]),'replaced immediate reload');
    }else{
      show(512,24);
      if(mode==='scope'){
        view.observe(actor(27,'cyan',false),clock+=200);
        target='scope';
      }else if(mode==='leave'){
        view.observe(null,clock+=200);
        target='lobby';
      }else if(mode==='evicted'){
        await fill(720,'amber');
        await fill(512,'amber');
        check(!cache.has('720/cyan/19/')&&!cache.has('512/cyan/24/'),'failed to evict');
      }else{
        show(720,mode==='ready'?33:mode==='latest'?30:27);
      }
      await drain();
      if(mode==='ready'||mode==='latest')await compare(720,mode==='ready'?33:30);
      await drain();
    }
    snapshot(c.width===320?512:720);
  }
  return {mode,jobs,steps,tests,peak,workers:workerId,terminated,reused};
}"""


def digest(raw):
    return sha256(raw).hexdigest()


BASELINE = 'dbd8768a3e7d4a1a680c10c1d3c8505e48d2c002'
SPLIT_SLOTS = (19, 24, 25, 26, 30, 33)
STALE_CASES = ('plain', 'ready', 'scope', 'leave', 'evicted')
ROTATIONS = ((720, 'cyan'), (512, 'cyan'), (720, 'cyan'), (512, 'amber'), (720, 'amber'))


def verify(data, folder):
    """Check the self-contained report without opening a browser or player."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    for key, length in [('commit', 40), ('archiveSha256', 64), ('serverSha256', 64)]:
        assert len(data[key]) == length and all(c in '0123456789abcdef' for c in data[key])
    prior = data['commit'] == BASELINE
    assert tuple(r['mode'] for r in data['cases']) == CASES
    signatures = {}
    for case in data['cases']:
        mode, jobs, steps = case['mode'], case['jobs'], case['steps']
        assert case['workers'] == 1 and case['terminated'] == 0
        assert all(j['id'] == 1 and j['reply'] and not j['stopped'] for j in jobs)
        assert case['peak'] == max(s['hands'] for s in steps) <= 21
        assert len(steps) == {'pressure': 5, 'retain': 3}.get(mode, 1)
        if mode != 'retain':
            assert case['reused'] is None
        for job in jobs:
            assert job['scale'] in (512, 720) and job['slot'] in SPLIT_SLOTS
            skip = mode in ('fallback', 'pressure') or (mode == 'evicted' and not prior)
            expected_bytes = {720: 6_711_616, 512: 3_396_608}[job['scale']]
            assert job['allocated'] == (0 if skip else expected_bytes)
        for step in steps:
            assert 0 <= step['count'] <= min(12, step['hands'])
            assert 0 < step['base'] < 100_000_000
            assert 0 <= step['reload'] <= 7_000_000*step['count']
            assert step['reload'] % 4 == step['base'] % 4 == 0
        if mode not in ('pressure', 'retain', 'fallback'):
            assert steps[0]['count'] == sum(j['resident'] for j in jobs)
            assert steps[0]['reload'] == sum(j['allocated'] for j in jobs if j['resident'])
        slots = [j['slot'] for j in jobs]
        assert jobs[0]['scale'] == 720
        if mode in STALE_CASES:
            assert slots == ([33] if mode == 'ready' else []) + [19] + ([24] if prior else [])
            assert sum(not j['onTarget'] for j in jobs) == int(prior)
            assert sum(not j['current'] for j in jobs) == 1+int(prior)
            assert jobs[-1]['scale'] == (512 if prior else 720)
            if mode == 'evicted':
                assert not any(j['resident'] for j in jobs)
                assert sum(j['allocated'] for j in jobs) == (10_108_224 if prior else 0)
                assert steps[0]['reload'] == 0
            else:
                assert all(j['resident'] and j['cached'] for j in jobs)
                assert steps[0]['reload'] == 6_711_616*(1+(mode == 'ready')) + 3_396_608*prior
        elif mode in ('latest', 'burst'):
            assert slots == ([19, 30] if mode == 'latest' else [19, 33])
            assert jobs[-1]['current'] and jobs[-1]['allocated'] > 0
        elif mode == 'fallback':
            assert slots == [19] and not jobs[0]['allocated']
            assert steps[0]['reload'] == 6_711_616
        elif mode == 'pressure':
            assert slots == [19] and not jobs[0]['allocated']
            assert [s['scale'] for s in steps] == [s for s, _ in ROTATIONS]
            assert [s['hands'] for s in steps] == [18, 21, 21, 21, 21]
            for step in steps:
                assert step['count'] == 6
                assert step['reload'] == (39_317_824 if step['scale'] == 720 else 19_896_384)
        elif mode == 'retain':
            assert [s['scale'] for s in steps] == [720, 512, 720]
            assert [j['scale'] for j in jobs] == ([720, 512, 720] if prior else [720, 512])
            assert slots == [19]*len(jobs)
            assert case['reused'] == [not prior]*4
            assert steps[0]['reload'] == 6_711_616
            if not prior:
                assert all(step['reload'] == 10_108_224 for step in steps[1:])
        if not prior:
            assert all(j['onTarget'] and j['cached'] and (j['resident'] or not j['allocated'])
                       for j in jobs)
        checks = {'ready': [(720, 33)], 'latest': [(720, 30)], 'fallback': [(720, 19)]*2,
                  'burst': [(512, 33)], 'retain': [(720, 19), (512, 19), (720, 19)]}
        expected = [(s, slot, 'cyan') for s, slot in checks.get(mode, [])]
        if mode == 'pressure':
            expected = [(s, slot, team) for s, team in ROTATIONS for slot in SPLIT_SLOTS]
        assert [(t['scale'], t['slot'], t['team']) for t in case['tests']] == expected
        for key, test in zip(expected, case['tests']):
            assert test['expected'] == test['actual'] and len(test['actual']) == 64
            assert signatures.setdefault(key, test['actual']) == test['actual']


def capture(game, receipt, out):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from playwright.sync_api import sync_playwright
    from filament_edges import PROFILES, SPLIT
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
                          serverSha256=record['serverSha256'], chrome=browser.version, cases=[])
            for mode in CASES:
                page = browser.new_page(viewport=dict(width=1280, height=540))
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                result = page.evaluate(PROBE, dict(mode=mode, profiles=PROFILES, split=SPLIT))
                page.close()
                assert not errors, errors
                report['cases'].append(result)
                print(mode, [job['slot'] for job in result['jobs']],
                      sum(job['allocated'] for job in result['jobs'] if not job['resident']),
                      max(step['base']+step['reload'] for step in result['steps']))
    verify(report, out)
    (out/'summary.json').write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', required=True, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    capture(args.game, args.receipt, args.out)
