"""Check all kiln replies, the iris blink, reduced motion and clean exit in both renderers."""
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
  const poses={},shapes={};
  for(const p of story.views.filter(v=>v.slipmark?.accepted)){
    const {step}=p.slipmark, key="gate"+(step+1);
    poses[key]=p;
    const at=(accepted,elapsed=950,still=false,active=false)=>
      s.viewFaces(p,1.62,{active,player:{slipmark:{step,accepted,elapsed,still}}})??[];
    if(at(true,760,false,true).length || s.viewFaces(p,1.62,{active:false,player:{}})?.length)
      throw Error('Reader in match or ordinary visit');
    shapes[key]=[];
    for(const accepted of [false,true]){
      const final=at(accepted);
      const lights=final.filter(f=>f.color[0]===232).length;
      if(lights!==step+Number(accepted) ||
          JSON.stringify(final)!==JSON.stringify(at(accepted,0,true)) ||
          JSON.stringify(final)===JSON.stringify(at(accepted,330)))throw Error('Signal '+key);
      shapes[key].push({accepted,lights,faces:final.length});
    }
  }
  if(Object.keys(poses).length!==3)throw Error('Expected three readers');
  window.nativeGpu=view.depot;
"""
CAPTURE = """({pose,zoom,signal,canvas})=>{
  view.depot=canvas?null:nativeGpu;
  view.exploreMagnified=zoom;
  const eye={...pose,y:zoom?pose.detailHeight:0,id:'slip-check',slipmark:signal};
  nativeGpu.lastView=null; nativeGpu.stillReady=false;
  view.render(eye,[],pose.yaw,4500,false);
  if(!canvas && nativeGpu.gl.getError()!==0)throw Error('Slipmark render failed');
  return view.canvas.toDataURL("image/png").split(",")[1];
}"""


def compare(browser, base, output):
    page = browser.new_page()
    page.goto(base.rstrip("/") + "/health")
    page.evaluate(OPEN)
    setup = LOAD.replace("/* CAMERAS */", SETUP)
    state = page.evaluate(setup, dict(world="kiln-arcade", weather="ash"))
    results = []
    for canvas in (False, True):
        mode = "canvas" if canvas else "webgl"
        for name, pose in state["poses"].items():
            for zoom in (False, True):
                images, names = [], []
                def frame(accepted, elapsed=760, still=False):
                    return dict(step=pose["slipmark"]["step"], accepted=accepted, elapsed=elapsed, still=still)
                samples = [None, frame(True, 0), frame(True, 330), frame(True), frame(False),
                           frame(True, 0, True), frame(False, 0, True), None]
                for i, signal in enumerate(samples):
                    data = page.evaluate(CAPTURE, dict(pose=pose, zoom=zoom, signal=signal, canvas=canvas))
                    buf = base64.b64decode(data)
                    images.append(Image.open(io.BytesIO(buf)).convert("RGB"))
                    if i in (3, 4):
                        filename = f"{mode}-{name}-{1+int(zoom)}-{i}.png"
                        (output/filename).write_bytes(buf)
                        names.append(filename)
                assert not ImageChops.difference(images[0], images[-1]).getbbox()
                assert not ImageChops.difference(images[3], images[5]).getbbox()
                assert not ImageChops.difference(images[4], images[6]).getbbox()
                counts = []
                for first, second in zip(range(5), (1, 2, 3, 4, 0)):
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
    (args.output/"lights.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print("Three readers, blink, seals, still, exit", [(s["mode"], s["changed"]) for s in report["samples"]])
