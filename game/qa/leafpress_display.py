"""Compare normal panorama draws and repeated raw pixel access on the same canvas."""
import argparse
import json
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
from leafpress_ring import PROBE, OPEN, LOAD, WORLD, ART, cameras, save
from PIL import Image,ImageChops

# Inspect a copy without forcing the source canvas into a read-heavy path.
DISPLAY = PROBE.replace("return ctx.getImageData(0,0,w,h).data;", """
        const readout=document.createElement("canvas");
        readout.width=w;
        readout.height=h;
        const reader=readout.getContext("2d",{alpha:false,willReadFrequently:true});
        reader.drawImage(ctx.canvas,0,0);
        return reader.getImageData(0,0,w,h).data;
""")

# Keep a histogram for the stressed case. An opaque room is made separately.
STRESS = PROBE.replace("let changed=0", "const positions=[];let strong=0,darkOld=0,darkNew=0;let changed=0").replace(
    "if(d){", """if(d>16) {
            if(positions.length<5)positions.push([(i/4)%w,Math.floor(i/4/w),prior[i],bytes[i]]);
            strong++;
            if(Math.max(...prior.subarray(i,i+3))<30)darkOld++;
            if(Math.max(...bytes.subarray(i,i+3))<30)darkNew++;
          }
          if(d){""").replace("peak,sum});","peak,sum,strong,darkOld,darkNew,positions});")


def inspect_walk(browser, url, dest):
    page=browser.new_page()
    page.goto(url.rstrip("/")+"/health")
    page.evaluate(OPEN)
    page.evaluate(LOAD.replace("view.art.skyline","view.art?.skyline"), WORLD)
    # Warm the actual display canvas with the same number of readbacks. Only
    # a solid swatch is needed for this step, avoiding the cost of 105 rooms.
    page.evaluate("""()=>{
      const {canvas,ctx}=view;
      canvas.width=640;canvas.height=360;
      for(let i=0;i<105;i++){
        ctx.fillStyle=i%2?"red":"blue";
        ctx.fillRect(0,0,640,360);
        ctx.getImageData(320,180,1,1);
      }
    }""")
    poses=cameras()
    turn={k:poses[k] for k in ("clock","bench","entry","north-close")}
    turn["seam"]=dict(turn["clock"],yaw=-1086/1911*6.283185307179586)
    shots=page.evaluate(ART,turn)
    dest.mkdir(exist_ok=True,parents=True)
    for name,png in shots.items():
        save(dest,name,png,turn[name])
    page.close()
    return turn


def check(browser, args):
    old = urlopen(args.before.rstrip("/") + "/assets/worlds/yerevan/station-panorama.js").read()
    results = {}
    for label, script in (("display",DISPLAY),("stress",STRESS)):
        page = browser.new_page()
        page.route("**/leafpress-reference.js", lambda route: route.fulfill(body=old,content_type="text/javascript"))
        page.goto(args.after.rstrip("/")+"/health")
        rows = page.evaluate(script,"standard")["poses"]
        page.close()
        results[label] = rows
        assert len(rows)==45
        print(label, sum(x["changed"] for x in rows), max(x["peak"] for x in rows),
              {k:sum(x.get(k,0) for x in rows) for k in ("strong","darkOld","darkNew")},flush=True)
    work=args.work
    early=inspect_walk(browser,args.before,work / "before")
    late=inspect_walk(browser,args.after,work / "after")
    results["walk"]={}
    for name in early:
        with Image.open(work / "before" / (name+".webp")) as a, Image.open(work / "after" / (name+".webp")) as b:
            diff=ImageChops.difference(a.convert("RGB"),b.convert("RGB"))
            red,green,blue=diff.split()
            hist=ImageChops.lighter(red,ImageChops.lighter(green,blue)).histogram()
            results["walk"][name]=dict(before=early[name],after=late[name],
                changed=sum(hist[1:]),strong=sum(hist[17:]),bounds=diff.getbbox(),
                peak=max(i for i,count in enumerate(hist) if count))
            print(name,sum(hist[1:]),sum(hist[17:]),diff.getbbox(),flush=True)
    args.out.write_bytes((json.dumps(results, indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    parser.add_argument("--work",type=Path,default=Path(".local-check/leafpress-display"))
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        check(browser, args)
