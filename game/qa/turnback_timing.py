"""Reproduce an ordered, late reload snapshot at the real renderer's draw boundary."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
import verify_web_package as package


# The extracted package runs unmodified. Supply synthetic render ticks and
# snapshots, then record the actual canvas sources, transforms and positions.
REPLAY = """async ({slot,team,jitter,reduced})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const duration=s=>s===19?1200:1350;
  const d=duration(slot),other=slot===19?33:19;
  const c=document.createElement('canvas');
  c.width=1360;c.height=850;
  const ctx=c.getContext('2d'),draw=ctx.drawImage,refs=new Map();
  const check=(ok,why)=>{if(!ok)throw Error(why)};
  const rounded=x=>+x.toFixed(5);
  let layers;
  ctx.drawImage=function(source,...args){
    if(!refs.has(source))refs.set(source,refs.size);
    const m=this.getTransform();
    layers.push({id:refs.get(source),angle:rounded(Math.atan2(m.b,m.a)),
      pose:[m.a,m.b,m.c,m.d,m.e,m.f,...args].map(rounded)});
    return draw.call(this,source,...args);
  };
  const player={id:'C',team,modelId:'fitter',spawnSequence:1,pulseSequence:1,
    x:0,y:0,z:0,grounded:true,lastLongUse:null};
  function show(view,at,remaining=0,seq=0,activeSlot=slot,extra={}){
    const key=playableTiles.find(t=>t.slot===activeSlot).key;
    const ammo={capacity:12,loaded:11,reserve:24,reloading:remaining>0,reloadRemainingMs:remaining,
      reloadDurationMs:duration(activeSlot),reloadStartedSequence:seq,reloadCompletedSequence:0};
    if(seq===2&&remaining===0)Object.assign(ammo,{loaded:12,reserve:23,reloadCompletedSequence:1});
    const p={...player,activeSlot,deviceKey:key,activeSkinId:key+'-base',
      longAmmo:activeSlot===35?null:Object.freeze(ammo),...extra};
    layers=[];
    ctx.clearRect(0,0,c.width,c.height);
    const kick=view.observe(p,at),f=view.frame(ctx,p,at,1,kick);
    view.draw(ctx,p,at,1,kick,f);
    check(ctx.getTransform().isIdentity,'transform leak');
    check(layers.length===1||layers.length===3,'layer count');
    check(layers.length===1||(!reduced&&p.longAmmo?.reloading),'unexpected split');
    return {at,remaining,slot:activeSlot,seq,ids:layers.map(x=>x.id),angle:layers[0].angle,
      pose:JSON.stringify(layers)};
  }

  // Interrupt a reload with the knife, then draw the original rifle again.
  const hand=new HeldDeviceView(),rows=[];
  const step=(...args)=>{const r=show(hand,...args);rows.push(r);return r};
  step(0);step(200,d,1);step(250,d-50,1);step(550,d-350,1);
  const knife=[800,872,945].map(t=>step(t,0,1,35).angle);
  const rifle=[1200,1300,1400].map(t=>step(t,0,1).angle);
  const end=1600+d;
  const reload=(elapsed,serverElapsed=elapsed)=>step(1600+elapsed,d-serverElapsed,2);
  for(let ms=0;ms<=400;ms+=50)reload(ms);
  // During the drop, a stale packet can reverse hand travel without
  // changing the number or identity of the three submitted surfaces.
  let midHeld=null;
  if(jitter){
    const mid=reload(500,400);
    midHeld=reload(517,450).pose===mid.pose;
    reload(534,500);
  }else{
    reload(450);reload(500);
  }
  for(let ms=550;ms<=d-200;ms+=50)reload(ms);

  // 100 ms on the 200 ms snapshot ends the split (>91%). An ordered
  // packet carrying 150 ms would move it back below 91%, then 100 ms
  // takes it over the boundary again. Delays here are relative to draws.
  let tailHeld=null;
  if(jitter){
    const tail=step(end-100,200,2);
    tailHeld=step(end-83,150,2).pose===tail.pose;
    step(end-66,100,2);
  }else{
    step(end-150,150,2);step(end-100,100,2);
  }
  step(end-50,50,2);step(end,0,2);step(end+160,0,2);
  const surfaces=refs.size;
  const changes=rows.filter((r,i)=>!i||String(r.ids)!==String(rows[i-1].ids))
    .map(({pose,...rest})=>rest);
  const trace=rows.filter(r=>r.at>=end-200).map(({pose,...rest})=>rest);

  // Almost-complete progress from a previous hand must never constrain
  // a fresh action. Compare with the exact pose in a newly created view.
  const resets=[];
  for(const kind of ['sequence','slot','spawn','player','cancel','disconnect']){
    const current=new HeldDeviceView();
    show(current,0,25,3);
    if(kind==='cancel')show(current,50,0,3);
    if(kind==='disconnect')current.observe(null,50);
    const next=kind==='slot'?other:slot;
    const identity=kind==='spawn'?{spawnSequence:2}:kind==='player'?{id:'D'}:{};
    const args=[100,Math.round(.6*duration(next)),kind==='sequence'?4:3,next,identity];
    const observed=show(current,...args);
    const fresh=show(new HeldDeviceView(),...args);
    check(observed.pose===fresh.pose&&observed.ids.length===(reduced?1:3),'stale pose '+kind);
    resets.push(kind);
  }
  return {slot,team,reduced,jitter,duration:d,surfaces,knife,rifle,midHeld,tailHeld,changes,trace,resets};
}"""


def validate(row, reference):
    slot, reduced = row['slot'], row['reduced']
    plain, split = [slot, [0]], [slot, [1, 2, 3]]
    expected = [plain, split, [35, [4]], plain, split, plain]
    if reduced:
        expected = [plain, [35, [1]], plain]
    elif reference and row['jitter']:
        expected.extend([split, plain])
    actual = [[change['slot'], change['ids']] for change in row['changes']]
    row['expected'] = expected
    assert actual == expected, (row['team'], slot, row['jitter'], actual)
    assert row['surfaces'] == (2 if reduced else 5)
    assert row['knife'] == ([0, 0, 0] if reduced else [.16, .08083, 0])
    assert row['rifle'] == ([0, 0, 0] if reduced else [-.12, -.06, 0])
    if row['jitter']:
        assert row['midHeld'] == row['tailHeld'] == (reduced or not reference)
    assert len(row['resets']) == 6


def replay(game, out, reference, compare):
    report = dict(reference=reference, server=package.sha((game/package.DLL).read_bytes()),
                  client=package.sha((game/'wwwroot/loadout-view.js').read_bytes()), rows=[])
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server:
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
                report['chrome'] = browser.version
                for reduced in (False, True):
                    page = browser.new_page(reduced_motion='reduce' if reduced else 'no-preference')
                    page.goto(f'http://127.0.0.1:{server.port}/health')
                    for team in ('cyan', 'amber'):
                        for slot in (19, 33):
                            for jitter in (False, True):
                                config = dict(slot=slot, team=team, jitter=jitter, reduced=reduced)
                                report['rows'].append(page.evaluate(REPLAY, config))
                    page.close()
    out.parent.mkdir(exist_ok=True, parents=True)
    try:
        for row in report['rows']:
            validate(row, reference)
        if compare:
            before = json.loads(compare.read_bytes())
            assert before['reference'] and before['chrome'] == report['chrome']
            for old, new in zip(before['rows'], report['rows'], strict=True):
                for key in ('slot', 'team', 'reduced', 'jitter', 'duration', 'surfaces', 'knife', 'rifle', 'resets'):
                    assert old[key] == new[key], key
                if not new['jitter'] or new['reduced']:
                    assert old == new, new
    finally:
        out.write_bytes((json.dumps(report, indent=2)+'\n').encode())
    print('16 synthetic replays, 96 pose resets,',
          '4 regressions reproduced' if reference else '4 jitter cases held, 12 controls matched')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--reference', action='store_true')
    mode.add_argument('--compare', type=Path)
    args = parser.parse_args()
    package.require(__debug__ and not args.out.exists(), 'Use assertions and a fresh report path')
    replay(args.game.resolve(), args.out.resolve(), args.reference, args.compare)
