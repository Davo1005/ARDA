"""Capture deterministic shots of the harbour from the published game."""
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
    stops = page.evaluate("""async()=> (await import('/frontline-tour.js')).breaklineStory()
        .views.filter(x=>x.tug)""")
    assert [s["tug"] for s in stops]==["watch","lock","aim","free","home","home"]
    view = stops[0]
    for s in stops:
        assert all(view[k]==s[k] for k in ("x","z","yaw","detailHeight"))
    camera = dict(id="tug-camera",x=view["x"],z=view["z"],y=0,yaw=view["yaw"],magnify=True)
    pose = dict(camera=camera,height=view["detailHeight"],actors=[],timeMs=4500)
    page.evaluate(SETUP.replace("/* REGION */","()=>''"),dict(poses=dict(west=pose),
        world="cape-town", ids=[],prefix="",labels=[],existing={}))
    assert page.evaluate(INSTALL.replace("yerevan","cape-town"),["spindle-breakline"])
    report = dict(revision=revision,frames={},stages={})
    for mode in ("WebGL","Canvas"):
        page.evaluate("v=>setPass(v)",mode=="WebGL")
        frames = report["frames"][mode] = []
        stills = report["stages"][mode] = {}

        def shot(stage, elapsed, still=False):
            if stage:
                camera["tug"]=dict(phase=stage,elapsed=elapsed,still=still)
            else:
                camera.pop("tug",None)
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
        for t in range(0,5001,125):
            frames.append(save("free",t,shot("free",t)))
        assert len({r["sha256"] for r in frames})==41
        for stage in ("watch","aim","lock","free","home"):
            end=shot(stage,5000)
            assert end!=empty and end==shot(stage,0,True)==shot(stage,9000)
            stills[stage]=save(stage,5000,end)
        assert shot("free",5000)==shot("home",5000)
        assert shot("watch",0)==shot("free",0)
        assert shot("lock",5000)!=shot("free",5000)
        assert shot(None,0)==empty
    # Time the two renderers only after both sets of images have been
    # captured. Reading the display canvas mid-capture can change how
    # Chrome composites the next set of photographs.
    for mode in ("WebGL","Canvas"):
        page.evaluate("v=>setPass(v)",mode=="WebGL")
        camera.pop("tug",None)
        cost = page.evaluate("""async pose=>{
            const gl=view.depot?.gl,pixel=new Uint8Array(4);
            const rows={empty:[],rescue:[]};
            for(let i=-6;i<48;i++){
                await new Promise(resolve=>requestAnimationFrame(resolve));
                const elapsed=Math.max(i,0)*5000/47;
                for(const test of i%2?["empty","rescue"]:["rescue","empty"]){
                    const camera={...pose.camera};
                    if(test==="rescue")camera.tug={phase:"free",elapsed,still:false};
                    const start=performance.now();
                    draw({...pose,camera,timeMs:4500+elapsed});
                    if(gl){
                        gl.finish();
                        gl.readPixels(640,360,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
                    }
                    if(i>=0)rows[test].push(performance.now()-start);
                }
            }
            if(gl && gl.getError())throw Error("Harbour readback");
            return rows;
        }""",pose)
        for key, values in cost.items():
            times=sorted(round(v,3) for v in values)
            assert len(times)==48 and times[23]>0
            cost[key]=dict(samples=times,median=(times[23]+times[24])/2,p95=times[45])
        report.setdefault("frameMs",{})[mode]=cost
    page.close()
    report["method"]="48 alternating pairs per mode after six warmups, 1280 x 720 output. WebGL includes GPU sync and one pixel. Canvas measures software render and submission. Fixed virtual time, separate display frames between pairs."
    write(output/"rescue.json",report)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        capture(browser,args.url,args.output)
    print("Both rescue sequences, reduced motion for five stages and exit verified.")
