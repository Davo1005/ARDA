"""Check the open brass ring, pull and release, running lights and clean exits in both renderers."""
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
  const story=t.fieldStory(k,crew,cover,machine);
  const poses={cord:story.views.find(p=>p.tram==="ready"),signal:machine.alternate};
  const at=(key,stage,pulls,elapsed,still=false,active=false)=>
    s.viewFaces(poses[key],1.62,{active,player:{bellCord:{stage,pulls,elapsed,still}}})??[];
  const shapes={};
  for(const [key,stage,pulls] of [['cord','one',1],['signal','answer',2]]){
    if(at(key,stage,pulls,100,false,true).length || s.viewFaces(poses[key],1.62,{active:false,player:{}})?.length)
      throw Error('Signal outside Explore');
    const start=at(key,stage,pulls,0),end=at(key,stage,pulls,2000),mid=at(key,stage,pulls,200);
    if(!end.length || JSON.stringify(end)!==JSON.stringify(at(key,stage,pulls,0,true)) ||
       JSON.stringify(mid)===JSON.stringify(start) || JSON.stringify(mid)===JSON.stringify(end))
      throw Error('Invalid motion '+key);
    for(let t=0;t<=2000;t+=20)for(const f of at(key,stage,pulls,t)){
      if(!f.points.every(([x,y,z])=>key==='cord'?
         x>-6.06 && x<-5.99 && y>.58 && y<1.36 && z>-5.5 && z<-5:
         x>-3.1 && x<-.45 && y>3.5 && y<5.5 && z<-.24 && z>-.28))
        throw Error('Outside fixture '+key);
    }
    shapes[key]={faces:end.length,triangles:end.reduce((n,f)=>n+f.points.length-2,0)};
  }
  window.nativeGpu=view.depot;
"""
CAPTURE = """({pose,zoom,signal,canvas})=>{
  view.depot=canvas?null:nativeGpu;
  view.exploreMagnified=zoom;
  const eye={...pose,y:zoom?(pose.detailHeight??0):0,crouching:!!(zoom&&pose.lowPanel),id:'bell-check',bellCord:signal};
  nativeGpu.lastView=null; nativeGpu.stillReady=false;
  view.render(eye,[],pose.yaw,4500,false);
  if(!canvas && nativeGpu.gl.getError()!==0)throw Error('Bell render failed');
  return view.canvas.toDataURL("image/png").split(",")[1];
}"""


def compare(browser, base, output):
    page = browser.new_page()
    page.goto(base.rstrip("/") + "/health")
    page.evaluate(OPEN)
    setup = LOAD.replace("/* CAMERAS */", SETUP)
    state = page.evaluate(setup, dict(world="depot", weather="ash"))
    results = []
    for canvas in (False, True):
        mode = "canvas" if canvas else "webgl"
        for name, pose in state["poses"].items():
            for zoom in (False, True):
                images, names = [], []
                def frame(stage, pulls, elapsed=2000, still=False):
                    return dict(stage=stage, pulls=pulls, elapsed=elapsed, still=still)
                if name == "cord":
                    samples = [None, frame("ready", 0), frame("one", 1, 200), frame("one", 1),
                               frame("two", 2), frame("three", 3), frame("safe", 2), frame("one", 1, 0, True), None]
                else:
                    samples = [None, frame("wait", 1), frame("answer", 2, 200), frame("answer", 2),
                               frame("halt", 3), frame("answer", 2, 550), frame("answer", 2, 0),
                               frame("answer", 2, 0, True), None]
                for i, signal in enumerate(samples):
                    data = page.evaluate(CAPTURE, dict(pose=pose, zoom=zoom, signal=signal, canvas=canvas))
                    buf = base64.b64decode(data)
                    images.append(Image.open(io.BytesIO(buf)).convert("RGB"))
                    if i < 7:
                        filename = f"{mode}-{name}-{1+int(zoom)}-{i}.png"
                        (output/filename).write_bytes(buf)
                        names.append(filename)
                assert not ImageChops.difference(images[0], images[-1]).getbbox()
                assert not ImageChops.difference(images[3], images[7]).getbbox()
                counts = []
                for first, second in zip(range(6), range(1, 7)):
                    delta = ImageChops.difference(images[first], images[second])
                    r, g, b = delta.split()
                    count = delta.width * delta.height - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]
                    assert count > 5, (mode, name, zoom, first, second, count)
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
    (args.output/"cord.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print("Cord pull, return, halt, two lights, reduced motion and exit", [(s["mode"], s["changed"]) for s in report["samples"]])
