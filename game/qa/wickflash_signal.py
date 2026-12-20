"""Replay local and remote shot sequences against each published feedback module."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

PROBE = """async after => {
  const {LongEmitterFeedback} = await import('/long-emitter-feedback.js');
  const {scopeSlot, knifeSlot} = await import('/assets/loadout/ui/device-tiles.js');
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 80;
  const ctx = canvas.getContext('2d', {willReadFrequently: true});
  const results = {}, audio = [], traces = [], frames = {};
  const sounds = {play(name, info) { audio.push([name, info.effectId]); }};
  const hud = new LongEmitterFeedback(() => [0, 1, 0]);
  const stamp = (pulse, outcome = 'hit', id = 'self', slot = 19) => ({
    id, activeSlot:slot, spawnSequence:1, pulseSequence:pulse, team:'cyan',
    longAmmo:{}, lastLongUse:pulse ? {
      sourceId:id, slot, targetId:outcome === 'hit' ? 'opponent' : null,
      x:2, y:1, z:4, pulseSequence:pulse, outcome
    } : null
  });
  const observe = (self, t = 100, other = stamp(0,'miss','ally'), extra = {}) => {
    hud.update({players:[self,other], roundId:1, phase:'playing', ...extra}, self.id, sounds, t);
    traces.push(hud.faces(t+105));
    return self;
  };
  const begin = (p = stamp(0)) => { hud.reset(); observe(p, 50); };
  function pixels(p,t) {
    ctx.clearRect(0,0,80,80);
    if (after) hud.drawHit(ctx,t,p);
    const data=ctx.getImageData(0,0,80,80).data;
    const mask=[];
    let sum=0;
    for (let i=0;i<6400;i++) {
      const a=data[i*4+3];
      if (!a) continue;
      const x=i%80-39.5,y=Math.floor(i/80)-39.5;
      if (Math.hypot(x,y)<=8 || Math.abs(x)<5 || Math.abs(y)<5) throw Error('reticle overlap');
      mask.push(i);
      sum+=a;
    }
    if (ctx.globalAlpha!==1 || !ctx.getTransform().isIdentity) throw Error('state leak');
    return {pixels:mask.length,alpha:sum};
  }
  function check(name,p,expected,t=105) {
    if (!after) return;
    const entry=results[name]=pixels(p,t);
    if ((entry.pixels>0)!==expected) throw Error(name+' '+entry.pixels);
  }
  const hit=stamp(1);
  begin();
  observe(hit);
  check('fresh hit',hit,true);
  if (after) {
    for (const age of [0,16,60,105,115,145,170,174,175,190,250]) {
      const sample=pixels(hit,100+age);
      frames[age]={...sample, png:canvas.toDataURL().split(',')[1]};
    }
    if (frames[0].alpha!==frames[115].alpha ||
        !(frames[115].alpha>frames[145].alpha && frames[145].alpha>frames[174].alpha &&
          frames[174].alpha>0 && frames[175].alpha===0)) throw Error('lifetime');
  }
  check('negative age',hit,false,99);
  check('duplicate within hold',observe(hit,170),true,175);
  check('duplicate cannot extend',observe(hit,269),false,275);
  check('next pulse',observe(stamp(2),280),true,280);
  check('next miss',observe(stamp(3,'miss'),304),false,305);
  check('stale pulse',observe(hit,305),false,307);
  check('old high water',observe(stamp(3),310),false,315);
  hud.reset();
  check('join',observe(hit),false);
  check('new round',observe(stamp(2),105,undefined,{roundId:2}),false,110);
  begin();
  check('waiting',observe(hit,100,undefined,{phase:'waiting'}),false);
  check('first after wait',observe(stamp(2)),false);
  begin();
  check('finished',observe(hit,100,undefined,{phase:'finished'}),false);
  begin();
  check('other shooter',observe(stamp(0),100,stamp(1,'hit','ally')),false);
  begin();
  observe(hit);
  check('other viewer',stamp(1,'hit','ally'),false);
  check('switched identity',observe(stamp(1,'hit','next')),false);
  for (const [name,patch] of Object.entries({
    'wrong shooter':{sourceId:'rival'}, 'wrong receipt':{pulseSequence:4},
    'wrong slot':{slot:scopeSlot}, 'missing recipient':{targetId:null},
    'self recipient':{targetId:'self'}, 'unknown outcome':{outcome:'pending'}
  })) {
    begin();
    check(name,observe({...hit,lastLongUse:{...hit.lastLongUse,...patch}}),false);
  }
  for (const [name,state] of Object.entries({
    'cleared receipt':{...hit,lastLongUse:null},
    'respawn':{...hit,spawnSequence:2}, 'switch':{...hit,activeSlot:scopeSlot},
    'empty':{...hit,longAmmo:{emptySequence:1}}, 'knife':stamp(1,'hit','self',knifeSlot)
  })) {
    begin();
    observe(hit);
    check(name,observe(state,110),false,115);
  }
  begin();
  observe(hit);
  const reload={...hit,longAmmo:{reloading:true,reloadStartedSequence:1}};
  check('reload does not erase fresh hit',observe(reload,121),true,122);
  check('reload does not renew hit',observe(reload,240),false,275);
  check('reload completed',observe({...hit,longAmmo:{reloadCompletedSequence:1}},290),false,292);
  begin(stamp(0,'miss','self',scopeSlot));
  check('scope hit',observe(stamp(1,'hit','self',scopeSlot)),true);
  begin();
  check('miss',observe(stamp(1,'miss')),false);
  check('late receipt on same sequence',observe(hit),false);
  begin();
  observe(hit);
  hud.reset();
  check('reset',hit,false);
  return {results,audio,traces,frames};
}"""


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def test(browser, origin, after):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin.rstrip("/") + "/health")
    result = page.evaluate(PROBE, after)
    page.close()
    assert not errors
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        before = test(browser, args.before, False)
        after = test(browser, args.after, True)
    for key in ("audio", "traces"):
        assert before[key] == after[key] and before[key], key
    args.out.mkdir(exist_ok=True, parents=True)
    for age, data in after["frames"].items():
        blob = base64.b64decode(data.pop("png"))
        data["sha256"] = hashlib.sha256(blob).hexdigest()
        (args.out / f"{age}.png").write_bytes(blob)
    report = dict(results=after["results"], frames=after["frames"],
                  identical={k: dict(count=len(after[k]), sha256=digest(after[k])) for k in ("audio", "traces")})
    (args.out / "signal.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
    print(len(report["results"]), "HUD conditions, matching audio and trace callbacks", report["identical"])
