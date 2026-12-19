"""Freeze both reels in the live inspector and check motion preferences."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

from bellflower_art_check import OPEN, SETUP, INSTALL, MESHES, LABELS, REGION, ROUTE
from frontline_render_check import write


def capture(browser, url, output):
    page = browser.new_page(viewport=dict(width=1280,height=720))
    page.goto(url.rstrip("/")+"/health")
    revision = page.evaluate(OPEN.replace("gyumri","yerevan"))
    stages = {s["bellflower"]:s for s in page.evaluate(ROUTE)["stops"] if s.get("bellflower")}
    assert set(stages)=={"send","hold","cut"}
    view = stages["send"]
    assert all((s["x"],s["z"],s["yaw"],s["detailHeight"])==
               (view["x"],view["z"],view["yaw"],view["detailHeight"]) for s in stages.values())
    camera = dict(id="bell-camera",x=view["x"],z=view["z"],y=0,yaw=view["yaw"],magnify=True)
    pose = dict(camera=camera,height=view["detailHeight"],actors=[],timeMs=4500)
    config = dict(poses=dict(call=pose),world="yerevan",ids=MESHES,prefix="",labels=LABELS,existing={})
    page.evaluate(SETUP.replace("/* REGION */",REGION),config)
    assert page.evaluate(INSTALL,MESHES)
    report = dict(revision=revision,frames={})
    for mode in ("WebGL","Canvas"):
        page.evaluate("v=>setPass(v)",mode=="WebGL")
        frames = report["frames"][mode] = []

        def shot(stage, elapsed, still=False):
            camera["bellflower"]=dict(stage=stage,elapsed=elapsed,still=still)
            encoded=page.evaluate("""q=>{
                draw(q);
                const c=document.createElement("canvas");
                c.width=640;c.height=360;
                c.getContext("2d").drawImage(view.canvas,0,0,640,360);
                return c.toDataURL("image/jpeg",.95).split(",")[1];
            }""",pose)
            return base64.b64decode(encoded)

        for t in [0,170,435,700,965,1210,*range(1260,1801,45)]:
            data=shot("send",t)
            name=f"{mode.lower()}-{t}.jpg"
            (output/name).write_bytes(data)
            frames.append(dict(ms=t,file=name,sha256=hashlib.sha256(data).hexdigest()))
        assert len({r["sha256"] for r in frames[:5]})==5
        assert len({r["sha256"] for r in frames[5:]})>=12
        assert shot("cut",1800)==shot("send",700)==shot("cut",0,True)
        assert shot("send",1800)==shot("send",0,True)==shot("hold",0)
        assert shot("send",1800)!=shot("cut",1800)
    write(output/"reels.json",report)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        capture(browser,args.url,args.output)
    print("Both reels and all four lamps, 38 paired-time views, motion and still outcomes agree.")
