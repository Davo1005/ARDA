"""Verify the passenger lamp, three-note answers, frozen poses and both renderer paths."""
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
  const poses={watch:crew.alternate,reply:machine.alternate};
  if(!story || story.views.filter(p=>p.reply?.length===3 && p.name==="Return flash").length!==8)
    throw Error('Missing reply');
  const at=(key,stage,code,elapsed,still=false,active=false)=>
    s.viewFaces(poses[key],1.62,{active,player:{rescueLamp:{stage,code,elapsed,still}}})??[];
  if(at('watch','watch','sls',100,false,true).length || s.viewFaces(poses.watch,1.62,{active:false,player:{}})?.length)
     throw Error('Lamp outside Explore');
  const shapes={};
  for(const key of Object.keys(poses)){
    const lit=at(key,key,'sls',200);
    const off=at(key,key,'sls',720);
    const hold=at(key,key,'sls',0,true);
    if(lit.length<=off.length || JSON.stringify(lit)!==JSON.stringify(hold))throw Error('Invalid intensity');
    const edge=key==="watch"?-1:1, intervals=[];
    let begin;
    for(let ms=0;ms<=6500;ms+=10){
      const frames=at(key,key,'sls',ms);
      if(!frames.every(f=>f.points.every(([x,y,z])=>x>20.8&&x<23.36&&y>6.05&&y<8.7&&
        (z+13.45)*edge>=1.198 && (z+13.45)*edge<1.24)))throw Error('Outside cabin');
      if(frames.length>off.length){begin??=ms;}
      else if(begin!=null){intervals.push([begin,ms]);begin=null;}
      if(ms%100===0 && JSON.stringify(at(key,key,'sls',ms,true))!==JSON.stringify(hold))throw Error('Reduced motion');
    }
    if(JSON.stringify(intervals)!=='[[10,470],[850,1980],[2360,2820]]')throw Error('Unexpected shutter order');
    shapes[key]={faces:lit.length,triangles:lit.reduce((n,f)=>n+f.points.length-2,0),intervals};
  }
  window.nativeGpu=view.depot;
"""
CAPTURE = """({pose,zoom,signal,canvas})=>{
  view.depot=canvas?null:nativeGpu;
  view.exploreMagnified=zoom;
  const eye={...pose,y:zoom?pose.detailHeight:0,id:'rescue-check',rescueLamp:signal};
  nativeGpu.lastView=null; nativeGpu.stillReady=false;
  view.render(eye,[],pose.yaw,4500,false);
  if(!canvas && nativeGpu.gl.getError()!==0)throw Error('Lamp render failed');
  return view.canvas.toDataURL("image/png").split(",")[1];
}"""


def compare(browser, base, output):
    page = browser.new_page()
    page.goto(base.rstrip("/") + "/health")
    page.evaluate(OPEN)
    setup = LOAD.replace("/* CAMERAS */", SETUP)
    state = page.evaluate(setup, dict(world="kestrel-cableway", weather="snow"))
    results = []
    for canvas in (False, True):
        mode = "canvas" if canvas else "webgl"
        for name, pose in state["poses"].items():
            for zoom in (False, True):
                images, names = [], []
                def frame(stage, elapsed=0, code="sls", still=False):
                    return dict(stage=stage, elapsed=elapsed, code=code, still=still)
                samples = [None, frame(name, 720), frame(name, 190), frame(name, still=True),
                           frame("safe"), frame("miss", code="lls"), None]
                for i, signal in enumerate(samples):
                    data = page.evaluate(CAPTURE, dict(pose=pose, zoom=zoom, signal=signal, canvas=canvas))
                    buf = base64.b64decode(data)
                    images.append(Image.open(io.BytesIO(buf)).convert("RGB"))
                    if i in (0, 1, 2, 4, 5):
                        filename = f"{mode}-{name}-{1+int(zoom)}-{i}.png"
                        (output/filename).write_bytes(buf)
                        names.append(filename)
                assert not ImageChops.difference(images[0], images[-1]).getbbox()
                assert not ImageChops.difference(images[2], images[3]).getbbox()
                counts = []
                for first, second in [(1, 2), (2, 4), (4, 5)]:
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
    (args.output/"lamp.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print("Lamp rhythm, reduced motion, clear, missed and reset", [(s["mode"], s["changed"]) for s in report["samples"]])
