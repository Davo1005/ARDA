"""Instrument native Chrome rAF intervals for an ARDA M4A4 size change.

Each fresh document contains one trial. The simulation clock holds the same
reload pose, while the browser animation clock and callback times are real.
Readback, hashing and independent rendering happen after the final callback.
These timings cover only isolated foreground draws.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

PIVOT = 'f020edaab717d668e23e51bcbe6d239480a1c8b8'
HALFTURN = 'fc2404a5fbaae7ee53440ac6933dd08ef514478e'
MODES = ('cached', 'uncached', 'blocked', 'memory2')
TEAMS = ('cyan', 'amber')
SIZES = {720: (1280, 540), 512: (320, 568)}
REPEATS = 3
TURN = 5
COUNT = 12
CONTROL = 9
# Reverse the middle pass to avoid assigning the same group to every cold start.
GROUPS = tuple(product(MODES, TEAMS, (False, True), SIZES))
PLAN = tuple((iteration, *group) for iteration in range(REPEATS)
             for group in (GROUPS if iteration % 2 == 0 else GROUPS[::-1]))


BOOT = """async ({mode,team,initial,sizes,pivot})=>{
  const memory=mode==='memory2'?2:8;
  Object.defineProperty(navigator,'deviceMemory',{value:memory});
  const {HeldDeviceView}=await import('/loadout-view.js');
  const renderer=await import('/world-renderer.js');
  const legacy=renderer.resizeSurface===undefined;
  if(legacy!==pivot)throw Error('unexpected resize implementation');
  // Pivot's ArenaView.render, arena.js line 275. Later players export this step.
  const resizeSurface=legacy ? function(canvas,width,height){
    if(canvas.width!==width||canvas.height!==height){canvas.width=width;canvas.height=height}
  } : renderer.resizeSurface;
  const c=document.createElement('canvas'),ctx=c.getContext('2d'),slotList=[19];
  document.body.style.margin='0';document.body.replaceChildren(c);
  const guard=(value,msg)=>{if(!value)throw Error(mode+' '+team+' '+msg)};
  guard(matchMedia('(prefers-reduced-motion: reduce)').matches,'prime motion');
  const next=initial===720?512:720,from=sizes[initial],to=sizes[next];
  const base={id:'A',team,modelId:'fitter',activeSlot:19,deviceKey:'m4a4',activeSkinId:'m4a4-base',
    spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,yaw:0,grounded:true,
    landingSequence:0,weaponReady:true,longAmmo:{loaded:3,capacity:12,reloadDurationMs:1200,
    reloading:false,reloadStartedSequence:0,reloadRemainingMs:0}};
  const loading={...base,longAmmo:{...base.longAmmo,reloading:true,
    reloadStartedSequence:1,reloadRemainingMs:828}};
  const pending=new Set(),workers={equip:0,reload:0,denied:0};
  window.Worker=class extends Worker{
    constructor(url,options){
      const path=new URL(url,location.href).pathname;
      const kind=path.endsWith('/equip-worker.js')?'equip':path.endsWith('/reload-worker.js')?'reload':null;
      if(kind&&mode==='blocked'){
        workers.denied++;
        throw new DOMException('Worker unavailable in this trial','SecurityError');
      }
      super(url,options);
      this.kind=kind;
      if(kind)this.addEventListener('message',event=>{
        guard(event.data,'empty reply');pending.delete(this);
      });
    }
    postMessage(job,...rest){
      if(this.kind){workers[this.kind]++;pending.add(this)}
      super.postMessage(job,...rest);
    }
    terminate(){pending.delete(this);super.terminate()}
  };
  async function idle(){
    const end=performance.now()+30000;
    while(pending.size){
      guard(performance.now()<end,'worker timeout');
      await new Promise(resolve=>setTimeout(resolve,5));
    }
  }
  // Render base surfaces without preparing split layers. Use the same page
  // after switching to the trial's actual motion setting.
  const primer=new HeldDeviceView();
  resizeSurface(c,from[0],from[1]);
  if(mode==='blocked')primer.prepareLoadout(base,c,false,slotList);
  let alternate;
  for(const size of mode==='uncached'?[from]:[to,from]){
    resizeSurface(c,size[0],size[1]);
    const frame=primer.frame(ctx,base,1000,1,primer.observe(base,1000));
    guard(frame.sprite.gun&&!frame.motion,'primed motion');
    if(size===to)alternate=frame.sprite;
  }
  guard(!pending.size&&!workers.reload,'prime started worker');
  window.trial={HeldDeviceView,c,ctx,base,loading,slotList,initial,next,from,to,mode,team,
    resizeSurface,guard,idle,workers,alternate,legacy};
}"""


MEASURE = """async ({turn,count,reduced})=>{
  const {HeldDeviceView,c,ctx,base,loading,slotList,initial,next,from,to,mode,team,
    resizeSurface,guard,idle,workers,alternate,legacy}=window.trial;
  guard(matchMedia('(prefers-reduced-motion: reduce)').matches===reduced,'wrong motion');
  const view=new HeldDeviceView();
  function present(player,now){
    const kick=view.observe(player,now),frame=view.frame(ctx,player,now,1,kick);
    view.draw(ctx,player,now,1,kick,frame);
    return frame.sprite;
  }
  view.prepareLoadout(base,c,false,slotList);
  await idle();
  present(base,1000);
  await idle();
  const original=present(loading,2000);
  await idle();
  const before={...workers};
  const stamps=new Float64Array(count),starts=new Float64Array(count);
  const hand=new Float64Array(count),total=new Float64Array(count),sprites=new Array(count);
  // Keep every measured callback identical, including the no-resize controls.
  await new Promise((resolve,reject)=>{
    let i=0;
    function tick(timestamp){
      try{
        const start=performance.now();
        const size=i<turn?from:to;
        resizeSurface(c,size[0],size[1]);
        ctx.clearRect(0,0,size[0],size[1]);
        const begin=performance.now();
        sprites[i]=present(loading,2000);
        const end=performance.now();
        view.resizeLoadout(loading,c,slotList);
        total[i]=performance.now()-start;
        stamps[i]=timestamp;starts[i]=start;hand[i]=end-begin;
        if(++i<count)requestAnimationFrame(tick);else resolve();
      }catch(e){reject(e)}
    }
    requestAnimationFrame(tick);
  });
  await idle();
  guard(document.visibilityState==='visible'&&ctx.getTransform().isIdentity,'document state');
  const changed=sprites[turn];
  guard(original.scale===initial&&changed.scale===next,'wrong scale');
  guard(!alternate||alternate===changed,'prepared hand was replaced');
  guard(sprites.every((sprite,i)=>sprite===(i<turn?original:changed)),'unexpected sprite swap');
  const us=ms=>Math.round(ms*1000);
  const frames=sprites.map((_,i)=>[us(stamps[i]-stamps[0]),us(starts[i]-starts[0]),
    us(hand[i]),us(total[i])]);
  const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
    b=>b.toString(16).padStart(2,'0')).join('');
  const image=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data;
  const visible=image(c);
  let area=0;
  for(let i=3;i<visible.length;i+=4)if(visible[i]>=96)area++;
  guard(area>1000,'empty hand');
  const {selectedProp}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const signature=async sprite=>{
    const parts=[sprite.surface];
    if(!reduced){
      const {magazine,receiver,support}=sprite.reloadLayers();
      parts.push(magazine,receiver,support);
    }
    const digests=await Promise.all(parts.map(s=>hash(image(s))));
    return hash(new TextEncoder().encode(digests.join('/')));
  };
  const actual=await signature(changed);
  const expected=await signature(heldFirearm(selectedProp(19,null),19,team,next));
  guard(actual===expected,'wrong source pixels');
  return {frames,before,workers,area,actual,expected,legacy,display:await hash(visible),
          memory:navigator.deviceMemory};
}"""


def summary(data):
    """Group matched trials. Report callback spacing separately from rAF spacing."""
    results = {}
    for mode, reduced in product(MODES, (False, True)):
        rows = [r['frames'] for r in data['rows'] if r['mode'] == mode and r['reduced'] == reduced]

        def gap(index, column):
            return median(f[index+1][column]-f[index][column] for f in rows)

        results[mode+('-reduced' if reduced else '-standard')] = dict(
            n=len(rows), handUs=median(f[TURN][2] for f in rows),
            controlHandUs=median(f[CONTROL][2] for f in rows),
            rafGapUs=gap(TURN, 0), controlRafGapUs=gap(CONTROL, 0),
            callbackGapUs=gap(TURN, 1), controlCallbackGapUs=gap(CONTROL, 1))
    return results


def verify(data, folder):
    """Offline verification. No timing thresholds are used as correctness gates."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    for key, length in [('commit', 40), ('archiveSha256', 64), ('serverSha256', 64)]:
        assert len(data[key]) == length and all(c in '0123456789abcdef' for c in data[key])
    assert len(data['rows']) == len(PLAN)
    assert data['turn'] == TURN and data['control'] == CONTROL
    assert data['sizes'] == {str(k): list(v) for k, v in SIZES.items()}
    assert data['columns'] == ['rafUs', 'entryUs', 'handUs', 'totalUs']
    signatures = {}
    for spec, row in zip(PLAN, data['rows']):
        _, mode, team, reduced, initial = spec
        assert tuple(row[k] for k in ('repeat', 'mode', 'team', 'reduced', 'initial')) == spec
        assert row['memory'] == (2 if mode == 'memory2' else 8)
        assert row['legacy'] is (data['commit'] == PIVOT)
        if data['commit'] in (PIVOT, HALFTURN):
            # Base hands are resident before the reload at both sizes in
            # cached mode. Only Halfturn prepares the second set of layers
            # before rotation, and only with normal motion and enough RAM.
            enabled = not reduced and mode != 'blocked'
            ahead = data['commit'] == HALFTURN and mode == 'cached'
            assert row['before']['reload'] == (1 + int(ahead) if enabled else 0)
            assert row['workers']['reload'] == (2 if enabled else 0)
        assert row['actual'] == row['expected'] and len(row['actual']) == len(row['display']) == 64
        assert row['area'] > 1000
        assert signatures.setdefault((team, reduced, initial), row['actual']) == row['actual']
        for k in ('before', 'workers'):
            jobs = row[k]
            assert all(isinstance(jobs[t], int) and jobs[t] >= 0 for t in ('reload', 'equip', 'denied'))
            if mode == 'blocked':
                assert jobs['denied'] and not (jobs['reload'] or jobs['equip'])
            else:
                assert not jobs['denied']
            if reduced:
                assert not jobs['reload']
        assert all(row['workers'][k] >= v for k, v in row['before'].items())
        f = row['frames']
        assert len(f) == COUNT and f[0][:2] == [0, 0]
        for i, (raf, entry, hand, total) in enumerate(f):
            assert all(type(x) is int for x in (raf, entry, hand, total))
            assert 0 <= hand <= total
            if i:
                assert raf > f[i-1][0] and entry > f[i-1][1]
    assert data['summary'] == summary(data)


def capture(game, receipt, out):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from playwright.sync_api import sync_playwright
    import verify_web_package as package
    game, out = game.resolve(), out.resolve()
    record = json.loads(receipt.read_bytes())
    inventory = (game/'SHA256SUMS').read_bytes()
    assert sha256(inventory).hexdigest() == record['inventorySha256']
    expected = {line[66:]: line[:64] for line in inventory.decode().splitlines()}
    expected['SHA256SUMS'] = record['inventorySha256']
    assert package.hashes(game) == expected and expected[package.DLL] == record['serverSha256']
    out.mkdir(exist_ok=True, parents=True)
    report = dict(commit=record['commit'], archiveSha256=record['sha256'],
                  serverSha256=record['serverSha256'], turn=TURN, control=CONTROL,
                  sizes={str(k): list(v) for k, v in SIZES.items()},
                  columns=['rafUs', 'entryUs', 'handUs', 'totalUs'], rows=[])
    with TemporaryDirectory(dir=out) as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            report['chrome'] = browser.version
            context = browser.new_context(viewport=dict(width=1280, height=640), reduced_motion='reduce')
            for repeat, mode, team, reduced, initial in PLAN:
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                page.evaluate(BOOT, dict(mode=mode, team=team, initial=initial,
                                         sizes=report['sizes'], pivot=record['commit'] == PIVOT))
                if not reduced:
                    page.emulate_media(reduced_motion='no-preference')
                result = page.evaluate(MEASURE, dict(turn=TURN, count=COUNT, reduced=reduced))
                page.close()
                assert not errors, errors
                report['rows'].append(dict(repeat=repeat, mode=mode, team=team,
                                           reduced=reduced, initial=initial, **result))
                if len(report['rows']) % 8 == 0:
                    print(f"{len(report['rows'])}/{len(PLAN)} trials")
            context.close()
    report['summary'] = summary(report)
    verify(report, out)
    (out/'summary.json').write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())
    print(json.dumps(report['summary'], indent=2))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('receipt', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    capture(args.game, args.receipt, args.out)
