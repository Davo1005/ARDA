"""Capture deterministic shots of the lit and unlit crest from the published game."""
import argparse
import base64
import hashlib
from pathlib import Path

from playwright.sync_api import sync_playwright

from bellflower_art_check import OPEN, SETUP, INSTALL
from frontline_render_check import write


def capture(browser, url, output):
    page = browser.new_page(viewport=dict(width=1280, height=720))
    page.goto(url.rstrip("/")+"/health")
    revision = page.evaluate(OPEN.replace("gyumri", "cape-town"))
    stops = page.evaluate("""async()=> (await import('/frontline-tour.js')).gullwingStory()
        .views.filter(x=>x.gull)""")
    assert [s["gull"] for s in stops]==[1,2,3]
    view = stops[0]
    for s in stops:
        assert all(view[k]==s[k] for k in ("x","z","yaw","detailHeight"))
    camera = dict(id="gull-camera",x=view["x"],z=view["z"],y=0,yaw=view["yaw"],magnify=True)
    pose = dict(camera=camera,height=view["detailHeight"],actors=[],timeMs=4500)
    page.evaluate(SETUP.replace("/* REGION */","()=>''"),dict(poses=dict(west=pose),
        world="cape-town", ids=[],prefix="",labels=[],existing={}))
    assert page.evaluate(INSTALL.replace("yerevan","cape-town"),["spindle-gullwing"])
    report = dict(revision=revision,frames={},stages={})
    for mode in ("WebGL","Canvas"):
        page.evaluate("v=>setPass(v)",mode=="WebGL")
        frames = report["frames"][mode] = []
        stills = report["stages"][mode] = {}

        def shot(stage, elapsed, still=False):
            if stage:
                camera["gull"]=dict(stage=stage,elapsed=elapsed,still=still)
            else:
                camera.pop("gull",None)
            encoded=page.evaluate("""q=>{
                draw(q);
                const c=document.createElement("canvas");
                c.width=800;c.height=450;
                c.getContext("2d").drawImage(view.canvas,0,0,800,450);
                return c.toDataURL("image/jpeg",.94).split(",")[1];
            }""",pose)
            return base64.b64decode(encoded)

        def save(stage, ms, data):
            name=f"{mode.lower()}-{stage}-{ms}.jpg"
            (output/name).write_bytes(data)
            return dict(ms=ms,file=name,sha256=hashlib.sha256(data).hexdigest())

        empty=shot(None,0)
        stills["empty"]=save("empty",0,empty)
        for stage in (1,2,3):
            sequence=[save(stage,t,shot(stage,t)) for t in range(0,881,110)]
            assert len({r["sha256"] for r in sequence})==len(sequence)
            frames.extend(sequence)
            end=shot(stage,880)
            assert end!=empty and end==shot(stage,0,True)==shot(stage,9000)
            stills[stage]=sequence[-1]
        assert len({r["sha256"] for r in stills.values()})==4
        assert shot(None,0)==empty
    page.close()
    write(output/"lamps.json",report)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        capture(browser,args.url,args.output)
    print("Three pairs of lamps, reduced motion in both renderers and exit verified.")
