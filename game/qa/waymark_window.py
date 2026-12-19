"""Capture the platform window and compare still and animated gestures."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

from bellflower_art_check import OPEN, SETUP, INSTALL
from frontline_render_check import write


def capture(browser, url, output):
    page = browser.new_page(viewport=dict(width=1280,height=720))
    page.goto(url.rstrip("/")+"/health")
    revision = page.evaluate(OPEN.replace("gyumri","yerevan"))
    view = page.evaluate("""async()=> (await import('/frontline-tour.js')).waymarkStory()
        .views.find(x=>x.scarf==='wipe')""")
    camera = dict(id="thread-camera",x=view["x"],z=view["z"],y=0,yaw=view["yaw"],magnify=True)
    pose = dict(camera=camera,height=view["detailHeight"],actors=[],timeMs=4500)
    config = dict(poses=dict(rider=pose),world="yerevan",ids=[],prefix="",labels=[],existing={})
    page.evaluate(SETUP.replace("/* REGION */", "()=>''"),config)
    assert page.evaluate(INSTALL,["rosevault-waymark"])
    report = dict(revision=revision,frames={})
    for mode in ("WebGL","Canvas"):
        page.evaluate("v=>setPass(v)",mode=="WebGL")
        frames = report["frames"][mode] = []

        def shot(elapsed, still=False):
            camera["scarf"]=dict(elapsed=elapsed,still=still)
            encoded=page.evaluate("""q=>{
                draw(q);
                const c=document.createElement("canvas");
                c.width=800;c.height=450;
                c.getContext("2d").drawImage(view.canvas,0,0,800,450);
                return c.toDataURL("image/jpeg",.95).split(",")[1];
            }""",pose)
            return base64.b64decode(encoded)

        for t in [0,280,600,880,1100,1350,1600,1850,2030,2380,2600,2820,3040,3220,3400]:
            data=shot(t)
            name=f"{mode.lower()}-{t}.jpg"
            (output/name).write_bytes(data)
            frames.append(dict(ms=t,file=name,sha256=hashlib.sha256(data).hexdigest()))
        assert len({r["sha256"] for r in frames})>=11
        assert shot(3400)==shot(0,True)==shot(600,True)
        assert shot(3400)!=shot(0)
        assert hashlib.sha256(shot(0)).hexdigest()==frames[0]["sha256"]
    write(output/"window.json",report)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        capture(browser,args.url,args.output)
    print("Both window sequences recorded, replay and still pose verified.")
