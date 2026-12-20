"""Control for normal variation by running two identical Wickflash processes and a prior Larkstamp process."""
import argparse
import json
from pathlib import Path
from statistics import median
from time import perf_counter
from contextlib import ExitStack
import hashlib
from frontline_load_check import local_build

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
    const a=performance.now();
    view.render(p,peers,p.yaw,ms,true,[],[],[],null);
    const b=performance.now();
    if(view.depot) view.depot.gl.finish();
    const c=performance.now();
    ctx.getImageData(320,180,1,1);
    const d=performance.now();
    return [b-a,c-b,d-c,d-a].map(n=>Math.round(n*100)/100);
  };
  const start=draw(t);
  const first=draw(t+105);
  const warm=view.depot ? 5 : 3;
  for(let i=0;i<warm;i++)draw(t+105);
  if(canvas.width!==640 || canvas.height!==360 || !!view.software!==(mode==='canvas'))
    throw Error('wrong mode');
  const rows=Array.from({length:view.depot ? 10 : 5},()=>draw(t+105));
  return {start,first,warm,rows};
}"""


def run(pw, urls, work):
    plans=b.read(work/"after"/"trials.json")
    shots=[b.read(work/s/"room.json")["output"] for s in ("before","after")]
    samples=[]
    for order,sequence in enumerate([(0,1,2),(2,1,0)]):
        with pw.chromium.launch(channel="chrome",args=["--mute-audio"]) as browser:
            for world in (SALT,ROSE):
                start=perf_counter()
                for side in sequence:
                    page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion="no-preference")
                    page.goto(urls[side]+"/health")
                    page.evaluate(b.OPEN)
                    revision=page.evaluate(LOAD,world)
                    tracks=movement(page)
                    for mode in ("webgl","canvas"):
                        for tag,q in plans.items():
                            if q["world"]!=world or q["policy"]!="walk" or q["kind"]=="open":
                                continue
                            state=shots[int(side>0)][tag]
                            assert revision==state["mapRevision"]
                            draw=page.evaluate(PREPARE,dict(q=q,state=state,mode=mode,
                                walk=tracks[q["site"]][str(q["tick"])]))
                            samples.append(dict(order=order,side=side,mode=mode,tag=tag,**draw))
                    page.close()
                    print(order,world,side,round(perf_counter()-start,2),flush=True)
    assert len(samples)==144
    return samples


def stats(rows):
    def group(side):
        cases=[r for r in rows if r["side"]==side]
        return {k:round(median(values),3) for k,values in {
            "initial":[r["start"][3] for r in cases],
            "first":[r["first"][3] for r in cases],
            **{key:[p[i] for r in cases for p in r["rows"]]
               for i,key in enumerate(("render","finish","read","total"))}}.items()}

    groups=[[r for r in rows if r["side"]==s] for s in range(3)]
    for left,right in zip(groups,groups[1:]):
        assert [(r["order"],r["tag"]) for r in left]==[(r["order"],r["tag"]) for r in right]
    spans=[[median(p[3] for p in r["rows"]) for r in cases] for cases in groups]
    delta=[round(median(v-u for u,v in zip(spans[i],spans[j])),3) for i,j in ((0,1),(0,2),(1,2))]
    return dict(prior=group(0),current=group(1),twin=group(2),pairedDelta=delta)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("before","after","output"):
        parser.add_argument(key,type=Path)
    parser.add_argument("--work",type=Path,default=WORK)
    args=parser.parse_args()
    with ExitStack() as stack:
        packages=[args.before,args.after,args.after]
        urls=[stack.enter_context(local_build(p)) for p in packages]
        with sync_playwright() as pw:
            samples=run(pw,urls,args.work)
    summary={}
    for mode in ("webgl","canvas"):
        rows=[r for r in samples if r["mode"]==mode]
        summary[mode]=stats(rows)
        for key in ("-hit-","-miss-","-1x","-3x","salt-","north-","shelf-"):
            summary[mode+"-"+key.strip("-")]=stats([r for r in rows if key in r["tag"]])
        print(mode,summary[mode])
    hashes=[hashlib.sha256((p/"PrismYard.Server.dll").read_bytes()).hexdigest() for p in packages]
    b.write(args.output,dict(packages=hashes,summary=summary,samples=samples))
