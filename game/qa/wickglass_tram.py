"""Capture deterministic shots of the moving tram and illuminated glass from the published game."""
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
    revision = page.evaluate(OPEN.replace("gyumri", "lisbon"))
    stops = page.evaluate("""async()=> (await import('/frontline-tour.js')).wickglassStory()
        .views.filter(x=>x.wick)""")
    assert [s["wick"] for s in stops]==["spark","spark","wait","alarm","ride","lit","home"]
    view = stops[2]
    for s in stops[2:-1]:
        assert all(view[k]==s[k] for k in ("x","z","yaw","detailHeight"))
    camera = dict(id="wick-camera",x=view["x"],z=view["z"],y=0,yaw=view["yaw"],magnify=True)
    pose = dict(camera=camera,height=view["detailHeight"],actors=[],timeMs=4500)
    page.evaluate(SETUP.replace("/* REGION */","()=>''"),dict(poses=dict(west=pose),
        world="lisbon", ids=[],prefix="",labels=[],existing={}))
    assert page.evaluate(INSTALL.replace("yerevan","lisbon"),["wickglass-marker"])
    report = dict(revision=revision,frames={},stages={})
    for mode in ("WebGL","Canvas"):
        page.evaluate("v=>setPass(v)",mode=="WebGL")
        frames = report["frames"][mode] = []
        stills = report["stages"][mode] = {}

        def shot(stage, elapsed, still=False):
            if stage:
                camera["wick"]=dict(stage=stage,elapsed=elapsed,still=still)
            else:
                camera.pop("wick",None)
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
        for t in range(0,4001,125):
            frames.append(save("ride",t,shot("ride",t)))
        assert len({r["sha256"] for r in frames})>=26
        for stage in ("wait","alarm","ride","lit"):
            end=shot(stage,4000)
            assert end!=empty and end==shot(stage,0,True)==shot(stage,9000)
            stills[stage]=save(stage,4000,end)
        assert shot("wait",0)==shot("ride",0)
        assert shot("ride",4000)==shot("lit",0)
        assert shot("alarm",0)!=shot("alarm",910)
        assert shot(None,0)==empty
        for stage,i in (("spark",0),("home",-1)):
            v=stops[i]
            camera.update(x=v["x"],z=v["z"],yaw=v["yaw"],magnify=not v.get("overview"))
            pose["height"]=v["detailHeight"]
            end=shot(stage,4000)
            assert end!=shot(None,0) and end==shot(stage,0,True)==shot(stage,8900)
            stills[stage]=save(stage,4000,end)
        camera.update(x=view["x"],z=view["z"],yaw=view["yaw"],magnify=True)
        pose["height"]=view["detailHeight"]
    page.close()
    write(output/"tram.json",report)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        capture(browser,args.url,args.output)
    print("Tram and street lamp, reduced motion in both renderers and exit verified.")
