"""Check the seam, the fallback paths and a complete turn from the station clock."""
import argparse
from urllib.request import urlopen
import json
from math import pi
from pathlib import Path

from playwright.sync_api import sync_playwright
from larkstamp_views import ART, LOAD, OPEN, WORLD, cameras, save

PROBE = """async mode=>{
  const base="/assets/worlds/yerevan/";
  const {loadStationPanorama:load}=await import(base+"station-panorama.js");
  let bitmaps=0, reads=0, size=null;
  const create=window.createImageBitmap, proto=CanvasRenderingContext2D.prototype;
  const get=proto.getImageData;
  proto.getImageData=function(...args) {
    reads++;
    if(mode==="denied")throw new DOMException("Access denied","SecurityError");
    return get.apply(this,args);
  };
  window.createImageBitmap=mode==="missing" ? undefined : function(source,...args) {
    bitmaps++;
    size=[source.width,source.height];
    if(mode==="rejected")return Promise.reject(new Error("unavailable"));
    return create.call(window,source,...args);
  };
  let draw;
  try {
    draw=await load(base+"yerevan-foothills.webp");
  } finally {
    window.createImageBitmap=create;
    proto.getImageData=get;
  }
  if(!draw)throw Error("missing panorama");
  const oldModule=await import("/leafpress-reference.js");
  const old=await oldModule.loadStationPanorama(base+"yerevan-foothills.webp");
  const canvas=document.createElement("canvas");
  const ctx=canvas.getContext("2d",{alpha:false});
  const reference=document.createElement("canvas");
  const other=reference.getContext("2d",{alpha:false});
  const poses=[];
  for(const [w,h] of [[320,568],[641,361],[1440,810]]){
    canvas.width=reference.width=w;canvas.height=reference.height=h;
    for(const zoom of [1,2,3]){
      const seam=-(1086/1911)*Math.PI*2;
      for(const angle of [0,seam-.01,seam,seam+.01,1.71+8*Math.PI]){
        function render(ctx,draw){
        ctx.clearRect(0,0,w,h);
        ctx.save();
        if(zoom===2){ctx.translate(-w/2,-h/2);ctx.scale(2,2)}
        draw(ctx,w,h/2,Math.min(w*.77,h*1.25)*(zoom===3?3:1),angle);
        ctx.restore();
        return ctx.getImageData(0,0,w,h).data;
        }
        const bytes=render(ctx,draw),prior=render(other,old);
        let changed=0,peak=0,sum=0;
        for(let i=0;i<bytes.length;i+=4){
          const d=Math.max(Math.abs(bytes[i]-prior[i]),Math.abs(bytes[i+1]-prior[i+1]),Math.abs(bytes[i+2]-prior[i+2]));
          if(d){changed++;sum+=d;peak=Math.max(peak,d)}
        }
        const hash=await crypto.subtle.digest("SHA-256",bytes);
        const hex=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
        if(!bytes.some(n=>n))throw Error("empty sky");
        poses.push({w,h,zoom,angle,hex,changed,peak,sum});
      }
    }
  }
  const undecodable=await load("data:image/png;base64,AA==");
  if(undecodable!==null)throw Error("scene fallback broken");
  return {bitmaps,reads,size,poses};
}"""


def capture(browser, url, folder):
    page = browser.new_page()
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    version = page.evaluate(LOAD.replace("view.art.skyline","view.art?.skyline"), WORLD)
    views = {f"{i:02}":dict(cameras()["clock"], yaw=i*pi/12) for i in range(24)}
    folder.mkdir(parents=True, exist_ok=True)
    for name, pixels in page.evaluate(ART, views).items():
        save(folder, name, pixels, views[name])
    page.close()
    return dict(version=version, views=views)


def run(browser, before, after, output):
    result = {}
    reference_js = urlopen(before.rstrip("/")+"/assets/worlds/yerevan/station-panorama.js").read()
    for title, url in (("before",before), ("after",after)):
        result[title] = capture(browser, url, output / title)
        for mode in (("standard",) if title=="before" else ("standard","missing","denied","rejected")):
            page = browser.new_page()
            page.route("**/leafpress-reference.js", lambda route: route.fulfill(body=reference_js, content_type="text/javascript"))
            page.goto(url.rstrip("/") + "/health")
            data = page.evaluate(PROBE, mode)
            page.close()
            if title == "after":
                assert data["reads"] == int(mode != "missing")
                assert data["bitmaps"] == int(mode in ("standard","rejected"))
                if data["bitmaps"]:
                    assert data["size"] == [1911,724]
            result[title][mode] = data
    reference = result["before"]["standard"]["poses"]
    for key in ("standard","missing","denied","rejected"):
        actual = result["after"][key]["poses"]
        count = sum(x==y for x,y in zip(reference,actual))
        print(key,count,"of",len(reference),"exact",flush=True)
        print(key, sum(x["changed"] for x in actual), max(x["peak"] for x in actual), sum(x["sum"] for x in actual), flush=True)
        assert len(actual)==len(reference)==45
    assert result["before"]["views"] == result["after"]["views"]
    (output / "ring.json").write_bytes((json.dumps(result,indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        run(browser,args.before,args.after,args.out)
