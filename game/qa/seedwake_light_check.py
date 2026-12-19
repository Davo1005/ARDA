"""Inspect both suspended trays, both loading orders, retries, the three lamps and exit."""
import argparse
import base64
import io
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from equipment_comparison import LOAD, OPEN

SETUP = """
  const crew=t.crewView(k,s),cover=t.coverView(k,s),machine=t.machineLog(k,s);
  const story=t.fieldStory(k,crew,cover,machine,t.platformViews(k,s,cover,false));
  const poses={crane:story.views.find(p=>p.seed==="first")};
  const at=(stage,elapsed,still=false,active=false)=>{
    const load=story.views.find(p=>p.seed===stage).load;
    return s.viewFaces(poses.crane,1.62,{active,player:{nurseryLoad:{...load,stage,elapsed,still}}})??[];
  };
  if(at("done",200,false,true).length || s.viewFaces(poses.crane,1.62,{active:false,player:{}})?.length)
    throw Error('Cargo outside Explore');
  const shapes={};
  for(const key of ["sunSet","firSet","sunBoth","firBoth","done"]){
    const final=at(key,2000);
    // Reduced motion centres the sling exactly. The damped swing at the
    // end of a normal drop can retain under 0.1 mm of lateral displacement.
    const still=at(key,0,true);
    const drift=Math.max(...final.flatMap((f,i)=>f.points.map((p,j)=>
      Math.hypot(...p.map((x,k)=>x-still[i].points[j][k])))));
    if(!final.length || final.length!==still.length || !(drift<.0001) ||
       JSON.stringify(final)===JSON.stringify(at(key,280)))throw Error('Static pose '+key);
    for(let t=0;t<=2000;t+=20)for(const f of at(key,t)){
      if(!f.points.every(([x,y,z])=>x>-2.2 && x<1.5 && y>1.19 && y<3.42 && z>=-43.01 && z<-41.33))
        throw Error('Cargo outside bow at '+key);
    }
    shapes[key]={drift,faces:final.length,triangles:final.reduce((n,f)=>n+f.points.length-2,0)};
  }
  window.manifest=Object.fromEntries(story.views.filter(p=>p.load).map(p=>[p.seed,p.load]));
  window.nativeGpu=view.depot;
"""
CAPTURE = """({pose,zoom,signal,canvas})=>{
  view.depot=canvas?null:nativeGpu;
  view.exploreMagnified=zoom;
  const eye={...pose,y:zoom?pose.detailHeight:0,id:'tray-check',
    nurseryLoad:signal?{...manifest[signal.stage],...signal}:null};
  nativeGpu.lastView=null; nativeGpu.stillReady=false;
  view.render(eye,[],pose.yaw,4500,false);
  if(!canvas && nativeGpu.gl.getError()!==0)throw Error('Cargo render failed');
  return view.canvas.toDataURL("image/png").split(",")[1];
}"""


def compare(browser, base, output):
    page = browser.new_page()
    page.goto(base.rstrip("/") + "/health")
    page.evaluate(OPEN)
    setup = LOAD.replace("/* CAMERAS */", SETUP)
    state = page.evaluate(setup, dict(world="stockholm", weather="snow"))
    results = []
    for canvas in (False, True):
        mode = "canvas" if canvas else "webgl"
        for name, pose in state["poses"].items():
            for zoom in (False, True):
                images, names = [], []
                def frame(stage, elapsed=2000, still=False):
                    return dict(stage=stage, elapsed=elapsed, still=still)
                samples = [None, frame("first"), frame("sunPick"), frame("sunMiss"),
                           frame("sunSet", 420), frame("sunSet"), frame("firLast"), frame("firFull"),
                           frame("firBoth", 0, True), frame("done"), frame("firPick"), frame("firSet"),
                           frame("sunLast"), frame("sunBoth", 0, True), frame("done", 0, True), None]
                for i, signal in enumerate(samples):
                    data = page.evaluate(CAPTURE, dict(pose=pose, zoom=zoom, signal=signal, canvas=canvas))
                    buf = base64.b64decode(data)
                    images.append(Image.open(io.BytesIO(buf)).convert("RGB"))
                    if i < 14:
                        filename = f"{mode}-{name}-{1+int(zoom)}-{i}.png"
                        (output/filename).write_bytes(buf)
                        names.append(filename)
                assert not ImageChops.difference(images[0], images[-1]).getbbox()
                assert not ImageChops.difference(images[9], images[14]).getbbox()
                assert not ImageChops.difference(images[8], images[13]).getbbox()
                counts = []
                for first, second in zip(range(13), range(1, 14)):
                    delta = ImageChops.difference(images[first], images[second])
                    r, g, b = delta.split()
                    count = delta.width * delta.height - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]
                    assert count > 10, (mode, name, zoom, first, second, count)
                    counts.append(count)
                results.append(dict(camera=name, zoom=1+int(zoom), mode=mode, files=names, changed=counts))
    page.close()
    return dict(revision=state["revision"], geometry=state["shapes"], samples=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        report = compare(browser, args.origin, args.output)
    (args.output/"trays.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print("Two lowering orders, held, reply, still, exit", [(s["mode"], s["changed"]) for s in report["samples"]])
