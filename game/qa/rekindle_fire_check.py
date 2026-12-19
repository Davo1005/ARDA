"""Check the local kiln effect with identical cameras, clock and materials in both renderers."""
import argparse
import base64
import io
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from equipment_comparison import LOAD, OPEN

SETUP = """
  const poses={};
  const crew=t.crewView(k,s),cover=t.coverView(k,s),machine=t.machineLog(k,s);
  const story=t.fieldStory(k,crew,cover,machine);
  for(const p of story.views.filter(p=>p.kiln==="fired"))poses[p.name]=p;
  if(Object.keys(poses).length!==2)throw Error('Both firing poses required');
  const player={kilnFired:true};
  function fire(active,now,who=player){
    return s.viewFaces(poses["Feather kiln"],2.8,{player:who,active,now})??[];
  }
  const still={...player,kilnStill:true};
  if(fire(true,1000).length||fire(false,1000,{}).length||
    JSON.stringify(fire(false,1000))===JSON.stringify(fire(false,1300))||
    JSON.stringify(fire(false,1000,still))!==JSON.stringify(fire(false,1300,still)))
      throw Error('Unexpected in-game or motion state');
  const files=fire(false,1000);
  if(!files.length || files.some(f=>f.points.some(([x,y,z])=>
    x<a.halfSize || y<0 || y>4.5 || Math.abs(z+31.56)>.88*2.67/2)))
      throw Error('Fire outside right kiln');
  const shapes={faces:files.length,triangles:files.reduce((n,f)=>n+f.points.length-2,0)};
  window.nativeGpu=view.depot;
"""
CAPTURE = """({pose,zoom,fired,canvas})=>{
  view.depot=canvas?null:nativeGpu;
  view.exploreMagnified=zoom;
  const eye={...pose,id:'kiln-check',kilnFired:fired,kilnStill:true};
  nativeGpu.lastView=null; nativeGpu.stillReady=false;
  view.render(eye,[],pose.yaw,4500,false);
  if(!canvas && nativeGpu.gl.getError()!==0)throw Error('Fire render failed');
  return view.canvas.toDataURL("image/png").split(",")[1];
}"""


def compare(browser, base, output):
    page = browser.new_page()
    page.goto(base.rstrip("/") + "/health")
    page.evaluate(OPEN)
    setup = LOAD.replace("/* CAMERAS */", SETUP)
    state = page.evaluate(setup, dict(world="gyumri", weather="snow"))
    results = []
    for canvas in (False, True):
        mode = "canvas" if canvas else "webgl"
        for name, pose in state["poses"].items():
            for zoom in (False, True):
                images, names = [], []
                for i, fired in enumerate((False, True, False)):
                    data = page.evaluate(CAPTURE, dict(pose=pose, zoom=zoom, fired=fired, canvas=canvas))
                    buf = base64.b64decode(data)
                    images.append(Image.open(io.BytesIO(buf)).convert("RGB"))
                    if i < 2:
                        tag = "all" if name == "Cold kilns" else "right"
                        filename = f"{mode}-{tag}-{1+int(zoom)}-{'lit' if fired else 'cold'}.png"
                        (output/filename).write_bytes(buf)
                        names.append(filename)
                assert not ImageChops.difference(images[0], images[2]).getbbox()
                delta = ImageChops.difference(images[0], images[1])
                r, g, b = delta.split()
                count = delta.width * delta.height - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]
                assert count >= 20, (mode, name, zoom, count)
                results.append(dict(camera=name, zoom=1+int(zoom), mode=mode, files=names,
                                    changed=count, bounds=delta.getbbox()))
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
    (args.output/"fire.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print("Cold, lit and restored", [(s["mode"], s["changed"]) for s in report["samples"]])
