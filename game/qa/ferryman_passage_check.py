"""Check the two independent carriers, their clearance and restoration on exit."""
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
  const pose=story.views.find(p=>p.ferry==="load");
  const poses={quay:pose};
  const at=(flaskTravel,active=false)=>s.viewFaces(pose,1.62,{player:{flaskTravel},active})??[];
  if(at(1,true).length || at(undefined).length)throw Error('Carriers outside Explore');
  const faces=at(0);
  if(!faces.length)throw Error('Missing tow');
  const shapes={faces:faces.length,triangles:faces.reduce((n,f)=>n+f.points.length-2,0),samples:121};
  let last=Infinity;
  for(let i=0;i<=120;i++){
    const wave=at(i/120);
    const points=wave.flatMap(f=>f.points);
    if(wave.length!==faces.length || points.some(([x,y,z])=>!(y>0 && y<2.11*.83 && z<-48 && z>-74)))
        throw Error('Hull or wake outside pool or above lip');
    const seals=wave.filter(f=>f.color.join(',')==='249,202,69');
    if(seals.length!==2 || seals[0].points[0][2]>last)throw Error('Unexpected cargo');
    last=seals[0].points[0][2];
    if(i===120 && seals.some((f,j)=>Math.abs(f.points[0][0]-(j?2.52:.12))>.001))
        throw Error('Wrong berth');
  }
  window.nativeGpu=view.depot;
"""
CAPTURE = """({pose,zoom,travel,canvas})=>{
  view.depot=canvas?null:nativeGpu;
  view.exploreMagnified=zoom;
  const eye={...pose,y:zoom?pose.detailHeight:0,id:'ferry-check',flaskTravel:travel??undefined};
  nativeGpu.lastView=null; nativeGpu.stillReady=false;
  view.render(eye,[],pose.yaw,4500,false);
  if(!canvas && nativeGpu.gl.getError()!==0)throw Error('Tow render failed');
  return view.canvas.toDataURL("image/png").split(",")[1];
}"""


def compare(browser, base, output):
    page = browser.new_page()
    page.goto(base.rstrip("/") + "/health")
    page.evaluate(OPEN)
    setup = LOAD.replace("/* CAMERAS */", SETUP)
    state = page.evaluate(setup, dict(world="tideglass-works", weather="rain"))
    results = []
    for canvas in (False, True):
        mode = "canvas" if canvas else "webgl"
        for name, pose in state["poses"].items():
            for zoom in (False, True):
                images, names = [], []
                for i, travel in enumerate((None, 0, .5, 1, None)):
                    data = page.evaluate(CAPTURE, dict(pose=pose, zoom=zoom, travel=travel, canvas=canvas))
                    buf = base64.b64decode(data)
                    images.append(Image.open(io.BytesIO(buf)).convert("RGB"))
                    if i < 4:
                        filename = f"{mode}-{1+int(zoom)}-{i}.png"
                        (output/filename).write_bytes(buf)
                        names.append(filename)
                assert not ImageChops.difference(images[0], images[-1]).getbbox()
                counts = []
                for first, second in zip(images, images[1:]):
                    delta = ImageChops.difference(first, second)
                    r, g, b = delta.split()
                    count = delta.width * delta.height - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]
                    assert count > 25, (mode, name, zoom, count)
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
    (args.output/"passage.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print("Empty, load, tow, arrival and reset", [(s["mode"], s["changed"]) for s in report["samples"]])
