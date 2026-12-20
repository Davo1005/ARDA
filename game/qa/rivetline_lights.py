"""Check the actual active-game light pass, including the Canvas fallback.

The main actor controls isolate body geometry. Here the light pass remains
enabled on a normal frame with held equipment, then only the lights are muted.
"""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from lampline_check import load, write
from rivetline_edges import open_game
from wildleaf_visibility import VIEWS

INSPECT = """({width,height,smooth,gpu,poses,baseline=false})=>{
  const scene=view.scene, renderer=view.depot, gl=renderer.gl, canvas=view.canvas;
  canvas.style.cssText='width:'+width+'px;height:'+height+'px;display:block';
  view.smoothSmallScreens=smooth;
  view.environmentDetail=1;
  view.depot=gpu?renderer:null;
  const surface=document.createElement("canvas");
  surface.width=width;surface.height=height;
  const reader=surface.getContext("2d",{willReadFrequently:true});
  reader.globalCompositeOperation="copy";
  let blending=false, draws=0, lit=true, count=0;
  const effects=renderer.drawEffects, arrays=gl.drawArrays;
  const ids=new Set();
  renderer.drawEffects=function(faces,translucent){
    blending=!!translucent && faces.some(f=>f.rivet!==undefined);
    try { return effects.call(this,faces,translucent); }
    finally { blending=false; }
  };
  gl.drawArrays=function(...args){
    if(blending){
      draws++;
      if(!gl.isEnabled(gl.DEPTH_TEST) || gl.getParameter(gl.DEPTH_WRITEMASK) || !gl.isEnabled(gl.BLEND))
        throw Error('The light pass bypassed depth testing, wrote depth or disabled blending');
    }
    return arrays.apply(this,args);
  };
  view.scene={...scene,viewFaces(camera,eye,context){
    if(!context.active)throw Error('Expected active combat');
    return scene.viewFaces(camera,eye,context).filter(f=>{
      if(f.rivet===undefined)return true;
      if(!(f.opacity>0 && f.opacity<1))throw Error('Solid survey light');
      ids.add(f.rivet);
      count++;
      return lit;
    });
  }};
  function frame(q,rival,lights){
    lit=lights;
    view.movement.reset();
    renderer.lastView=null;
    view.render(q.camera,rival?q.actors:[],q.camera.yaw,q.timeMs,true,[],[],[],null);
    if(canvas.width!==width || canvas.height!==height || gl.getError())throw Error('Invalid viewport');
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,width,height).data;
  }
  const delta=(a,b,i)=>Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
  const results={};
  for(const [key,q] of Object.entries(poses)){
    // The active observer can change team, equipment or position between cases.
    // Let the held-device animation settle before taking the control.
    frame(q,false,false);
    const base=frame(q,false,false), bare=frame(q,true,false);
    const z=gpu?null:view.software.depth.slice();
    const on=frame(q,true,true);
    if(z && !view.software.depth.every((d,i)=>z[i]===d))throw Error('Canvas depth changed at '+key);
    const lights=frame(q,false,true);
    const repeat=frame(q,false,false);
    if(!base.every((v,i)=>v===repeat[i]))throw Error('Unstable control at '+key);
    let before=0,after=0,changed=0,strong=0,tinted=0,lost=0,peak=0;
    for(let i=0;i<bare.length;i+=4){
      const a=delta(base,bare,i), b=delta(lights,on,i), tint=delta(bare,on,i);
      before+=a>0;after+=b>0;
      changed+=tint>0;strong+=tint>=32;tinted+=a>0 && tint>0;lost+=a>0 && b===0;
      if(a>0)peak=Math.max(peak,tint);
    }
    results[key]={before,after,changed,strong,tinted,lost,peak};
  }
  if(baseline ? count!==0 : !count || (gpu&&!draws))throw Error('Unexpected survey lighting state');
  return {blocks:[...ids].sort(),draws,results};
}"""


def previous_canvas(browser, url, work, poses, current):
    """Confirm whether the one-tick Canvas sightline was already hidden on Kitewire."""
    page, rev = open_game(browser, url)
    assert rev == load(work / "edge" / "before.json")["revision"]
    subset = {k: q for k, q in poses.items() if k.startswith("c6-a7-") and k.endswith(("/388", "/389", "/390"))}
    old = page.evaluate(INSPECT, dict(width=640, height=360, smooth=False, gpu=False, poses=subset, baseline=True))
    page.close()
    assert len(subset) == 12 and not old["blocks"]
    for key, r in old["results"].items():
        assert r["before"] == r["after"] and not r["changed"]
        assert bool(r["before"]) == bool(current["results"][key]["after"])
    return dict(revision=rev, contribution={k: r["before"] for k, r in old["results"].items()})


def inspect(before, url, work):
    data = load(work / "edge" / "after.json")
    poses = {k: data["poses"][k] for k, label in data["labels"].items()
             if (label["pair"].split()[0], label["tick"]) in {
                 ("C6/A1", 548), ("C6/A1", 549), ("C1/A1", 365),
                 ("C6/A7", 6), ("C6/A7", 18), ("C6/A7", 25), ("C6/A7", 26),
                 ("C6/A7", 388), ("C6/A7", 389), ("C6/A7", 390),
                 ("C6/A8", 177), ("C8/A8", 8), ("C8/A1", 46)}}
    output = work / "sealed"
    output.mkdir(exist_ok=True, parents=True)
    results, issues = {}, []
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for mode, (width, height, smooth) in {**VIEWS, "canvas": VIEWS["640-off"]}.items():
            page, rev = open_game(browser, url)
            assert rev == data["revision"]
            result = page.evaluate(INSPECT, dict(width=width, height=height, smooth=smooth,
                                                 gpu=mode != "canvas", poses=poses))
            page.close()
            rows = result["results"]
            assert len(rows) == 52 and any(r["changed"] for r in rows.values())
            assert result["blocks"] == [23, 25, 26, 27, 28, 30]
            issues += [(mode, k) for k, r in rows.items() if r["before"] and not r["after"]]
            results[mode] = result
            print(mode, len(rows), "active renders", result["draws"], "blended draws", flush=True)
        prior = previous_canvas(browser, before, work, poses, results["canvas"])
    write(output / "rivetline-lights.json", dict(revision=data["revision"], count=len(poses) * len(results),
          modes=results, priorCanvas=prior, lostActorContribution=issues, method=[
              "Actual active-game renderer with the held weapon. Duplicate a fixed camera frame with and "
              "without its rival, then repeat with only the survey lights suppressed. The same trim stays "
              "in all four frames. Before and after count RGB differences caused by the rival including "
              "its shadow. Changed and strong count pixels the lights affect with the rival present "
              "(one RGB channel changes by at least 1 or 32). Tinted counts such pixels overlapping "
              "the original rival contribution. Lost counts former differences now rounded to zero. "
              "Peak is the maximum light shift on the original contribution.",
              "WebGL light draws must have blending and depth testing enabled with depth writes disabled. "
              "Canvas light-on and light-off depth arrays must be identical. These are additional active "
              "render checks at fixed poses, separate from the solid actor silhouettes.",
              "Compare Canvas to the prior publication at C6/A7 ticks 388–390 on both marks. "
              "Zero contribution means no RGB difference in that view, regardless of whether a shot lands."]))
    assert not issues, issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    inspect(args.before, args.after, args.work)
