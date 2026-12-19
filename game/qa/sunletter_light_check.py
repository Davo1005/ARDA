"""Check every aim, the turn animation, the receipt and clean exits in both renderers."""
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
  const poses={dial:story.views.find(p=>p.sun==="aim")};
  const at=(hour,stage='aim',elapsed=1000,still=false,active=false)=>
    s.viewFaces(poses.dial,1.62,{active,player:{mirrorSignal:{stage,hour,elapsed,still,turning:true}}})??[];
  if(at(10,'aim',100,false,true).length || s.viewFaces(poses.dial,1.62,{active:false,player:{}})?.length)
     throw Error('Mirror outside Explore');
  const shapes=[];
  for(let h=1;h<=12;h++){
    const lit=at(h), resting=JSON.stringify(lit);
    if(!lit.length || resting!==JSON.stringify(at(h,'aim',0,true))
       || resting===JSON.stringify(at(h,'aim',130)) || resting===JSON.stringify(at(h,'aim',0)))
      throw Error('Mirror turn failed at '+h);
    const result=at(h,h===1?'sent':'blocked');
    if(result.length<=lit.length)throw Error('Missing result at '+h);
    shapes.push({hour:h,faces:lit.length,result:result.length,
      triangles:result.reduce((n,f)=>n+f.points.length-2,0)});
  }
  window.nativeGpu=view.depot;
"""
CAPTURE = """({pose,zoom,signal,canvas})=>{
  view.depot=canvas?null:nativeGpu;
  view.exploreMagnified=zoom;
  const eye={...pose,y:zoom?pose.detailHeight:0,id:'mirror-check',mirrorSignal:signal};
  nativeGpu.lastView=null; nativeGpu.stillReady=false;
  view.render(eye,[],pose.yaw,4500,false);
  if(!canvas && nativeGpu.gl.getError()!==0)throw Error('Mirror render failed');
  return view.canvas.toDataURL("image/png").split(",")[1];
}"""


def compare(browser, base, output):
    page = browser.new_page()
    page.goto(base.rstrip("/") + "/health")
    page.evaluate(OPEN)
    setup = LOAD.replace("/* CAMERAS */", SETUP)
    state = page.evaluate(setup, dict(world="observatory", weather="snow"))
    results = []
    for canvas in (False, True):
        mode = "canvas" if canvas else "webgl"
        for name, pose in state["poses"].items():
            for zoom in (False, True):
                images, names = [], []
                def frame(hour, stage="aim", still=False):
                    return dict(stage=stage, elapsed=0 if still else 1000, hour=hour, still=still, turning=True)
                samples = [None, *[frame(h) for h in range(1, 13)],
                           frame(1, "sent"), frame(12, "blocked"), frame(1, "sent", True), None]
                for i, signal in enumerate(samples):
                    data = page.evaluate(CAPTURE, dict(pose=pose, zoom=zoom, signal=signal, canvas=canvas))
                    buf = base64.b64decode(data)
                    images.append(Image.open(io.BytesIO(buf)).convert("RGB"))
                    if i <= 14:
                        filename = f"{mode}-{name}-{1+int(zoom)}-{i}.png"
                        (output/filename).write_bytes(buf)
                        names.append(filename)
                assert not ImageChops.difference(images[0], images[-1]).getbbox()
                assert not ImageChops.difference(images[13], images[15]).getbbox()
                counts = []
                for first, second in [*zip(range(12), range(1, 13)), (12, 1), (1, 13), (12, 14)]:
                    delta = ImageChops.difference(images[first], images[second])
                    r, g, b = delta.split()
                    count = delta.width * delta.height - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]
                    assert count > 10, (mode, name, zoom, count)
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
    (args.output/"signal.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print("Clockwise dial, reduced motion, receipt, blocked beam and reset", [(s["mode"], s["changed"]) for s in report["samples"]])
