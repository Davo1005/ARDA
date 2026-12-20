"""Compare full room redraws at the three recorded openings, including the local HUD."""
import argparse
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from playwright.sync_api import sync_playwright

from wickflash_edges import b, LOAD, movement, SALT, ROSE, WORK

PREPARE = """({q,state,walk,mode}) => {
  const {canvas,ctx,heldDevice, longEmitterFeedback:feedback}=view;
  const {prior,now}=state;
  if(!window.hw) window.hw=view.depot;
  if(!window.hw) throw Error('expected hardware path');
  view.depot=mode==='webgl' ? window.hw : null;
  if(view.depot) view.software=null;
  for(const p of now){
    p.walkAmount=walk[p.id]?.walkAmount || 0;
    p.walkPhase=walk[p.id]?.walkPhase || 0;
  }
  const p=now.find(x=>x.id===q.seat), peers=now.filter(x=>x.id!==q.seat);
  const t=4500+1000*q.tick/60;
  if(now.length!==16 || p.lastLongUse.targetId!==q.victim) throw Error('broken case');
  feedback.reset();
  view.scoped=q.zoom===3;
  view.movement.reset();
  heldDevice.observe(null,t-51);
  const send=(players,stamp)=>feedback.update({phase:'playing',roundId:'bench',players},q.seat,{play(){}},stamp);
  send(prior,t-50);
  heldDevice.observe(prior.find(x=>x.id===q.seat),t-50);
  send(now,t);
  const draw=ms=>{
    window.hw.lastView=null;
    view.render(p,peers,p.yaw,ms,true,[],[],[],null);
    if(view.depot) view.depot.gl.finish();
    ctx.getImageData(320,180,1,1);
  };
  draw(t);
  draw(t+105);
  if(canvas.width!==640 || canvas.height!==360 || !!view.software!==(mode==='canvas'))
    throw Error('wrong mode');
  window.timeDraws=n=>{
    const values=[];
    for(let i=0;i<n;i++){
      const start=performance.now();
      draw(t+105);
      values.push(performance.now()-start);
    }
    return values;
  };
}"""


def run(pw, urls, work):
    plans = b.read(work/"after"/"trials.json")
    shots = [b.read(work/s/"room.json")["output"] for s in ("before", "after")]
    samples, revisions = [], {}
    for order in (0, 1):
        with pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
            for world in (SALT, ROSE):
                start = perf_counter()
                pairs = {}
                for side in (order, 1-order):
                    page = browser.new_page(viewport=dict(width=640,height=360),reduced_motion="no-preference")
                    page.goto(urls[side].rstrip("/")+"/health")
                    page.evaluate(b.OPEN)
                    revision = page.evaluate(LOAD,world)
                    revisions.setdefault(world, [None, None])[side] = revision
                    tracks = movement(page)
                    for mode, draws in (("webgl", 4), ("canvas", 2)):
                        for tag, q in plans.items():
                            if q["world"] != world or q["policy"] != "walk" or q["kind"] == "open":
                                continue
                            state = shots[side][tag]
                            assert revision == state["mapRevision"]
                            page.evaluate(PREPARE,dict(q=q, state=state, mode=mode,
                                                       walk=tracks[q["site"]][str(q["tick"])]))
                            pair = pairs.setdefault((tag,mode),dict(tag=tag,mode=mode,loadFirst=order))
                            pair[("before","after")[side]]=page.evaluate("n=>window.timeDraws(n)",draws)
                    page.close()
                    print(order,world,side,round(perf_counter()-start,1),flush=True)
                samples.extend(pairs.values())
    return dict(samples=samples, revisions=revisions, size=[640,360], elapsedMs=105)


def summary(rows):
    def stats(side):
        values = sorted(t for row in rows for t in row[side])
        return dict(n=len(values), median=round(median(values),3), p95=round(values[int(.95*(len(values)-1))],3))
    change = [median(r["after"])-median(r["before"]) for r in rows]
    return dict(before=stats("before"),after=stats("after"),pairedMedianMs=round(median(change),3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    parser.add_argument("--work", type=Path, default=WORK)
    args = parser.parse_args()
    with sync_playwright() as pw:
        result = run(pw, [args.before,args.after], args.work)
    grouped = result["summary"] = {}
    for mode in ("webgl","canvas"):
        rows = [r for r in result["samples"] if r["mode"]==mode]
        assert len(rows)==24
        for kind in ("hit","miss"):
            group = [r for r in rows if "-"+kind+"-" in r["tag"]]
            assert len(group)==len(rows)//2
            grouped[mode+"-"+kind] = summary(group)
        grouped[mode] = summary(rows)
    print(grouped)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_bytes((json.dumps(result,indent=2)+"\n").encode())
