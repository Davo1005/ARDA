"""Compare frame pacing of two player archives in a private two-seat Chrome room."""
from argparse import ArgumentParser
from pathlib import Path
from time import time_ns
import json

import bridle_room as room

# Each row describes the animation callback that actually drew one reload
# sample. Script and long-task entries contain numbers only. Chrome has the
# same monotonic clock for both observers and the requestAnimationFrame API.
FIELDS=['callbackUs','vsyncUs','beforeWeaponUs','weaponUs','afterWeaponUs','copyUs','lastStateAgeUs']
PROBE="""async ()=>{
  const clock=()=>Math.round(performance.now()*1000);
  const raf=window.requestAnimationFrame.bind(window);
  const {HeldDeviceView}=await import('/loadout-view.js');
  const proto=HeldDeviceView.prototype,paint=proto.draw;
  let stateAt=0,frame,trace;
  const observe=kind=>new PerformanceObserver(list=>{
    if(trace)for(const e of list.getEntries())trace[kind].push([
      Math.round(e.startTime*1000)-trace.origin,Math.round(e.duration*1000),
      Math.round(1000*(e.scripts?.reduce((n,s)=>n+s.duration,0)??0))]);
  });
  for(const kind of ['longtask','long-animation-frame']){
    if(!PerformanceObserver.supportedEntryTypes.includes(kind))throw Error(kind);
    observe(kind).observe({type:kind});
  }
  window.WebSocket=class extends WebSocket{
    constructor(...args){super(...args);this.addEventListener('message',()=>{stateAt=clock()})}
  };
  const arm=window.arm;
  window.arm=args=>{
    arm(args);
    trace=window.trace={origin:Math.round(1000*bridle.start),frames:[[],[]],
      longtask:[],'long-animation-frame':[]};
  };
  const canvas=CanvasRenderingContext2D.prototype,copy=canvas.drawImage;
  canvas.drawImage=function(...args){
    if(!frame||args[0]!==frame.arena)return copy.apply(this,args);
    const start=clock();
    try{return copy.apply(this,args)}finally{frame.copy+=clock()-start}
  };
  proto.draw=function(...args){
    const [ctx,p]=args;
    if(!frame||!trace||p.team!==bridle.team||!p.longAmmo?.reloading)return paint.apply(this,args);
    frame.arena=ctx.canvas;
    frame.stream=p.longAmmo.reloadStartedSequence-1;
    frame.start=clock();
    try{return paint.apply(this,args)}finally{frame.end=clock()}
  };
  window.requestAnimationFrame=cb=>raf(stamp=>{
    const begin=clock();
    frame={copy:0};
    try{return cb(stamp)}finally{
      if(frame.arena)trace.frames[frame.stream].push([begin-trace.origin,
        Math.round(1000*stamp)-trace.origin,frame.start-begin,frame.end-frame.start,
        clock()-frame.end,frame.copy,begin-stateAt]);
      frame=null;
    }
  });
}"""


def annotate(page):
    return page.evaluate("()=>{const {origin,...rest}=trace;return rest}")


def run(game,out,receipt,control,travel):
    out.mkdir(parents=True,exist_ok=False)
    start=time_ns()//1000000
    result=room.run(game.resolve(),out.resolve(),receipt,control,travel,probe=(PROBE,annotate))
    result.update(interval=[start,time_ns()//1000000],traceFields=FIELDS)
    (out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    room.verify(result,out)
    for row in result['rows']:
        t=row['trace']
        assert list(map(len,t['frames']))==list(map(len,row['actor']['samples']))
        print(row['team'],row['weapon'],max(b[0]-a[0] for s in t['frames'] for a,b in zip(s,s[1:])),
              len(t['longtask']),len(t['long-animation-frame']))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--travel',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and a separate destination')
    run(args.game,args.out,json.loads(args.receipt.read_bytes()),args.reference,args.travel)
