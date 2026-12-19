"""Save the approach to post 93 for a later same-camera comparison."""
import argparse
import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from bellflower_art_check import OPEN, SETUP, REGION, MESHES, LABELS, GAIT, actor, query
from frontline_render_check import write


def record(browser,url,native,output):
    output.mkdir(exist_ok=True,parents=True)
    route = json.loads((native/"after-rosevault-relay.json").read_bytes())
    gaps = json.loads((native/"next-panel.json").read_bytes())
    page = browser.new_page(viewport=dict(width=1280,height=720))
    page.goto(url.rstrip("/")+"/health")
    revision = page.evaluate(OPEN.replace("gyumri","yerevan"))
    assert revision == gaps["mapRevision"] == route["mapRevision"]
    poses,frames = {},{}
    for r in route["assignments"]:
        if r["pair"]!="c5-a3":
            continue
        marks = r["cyanMark"]+r["amberMark"]
        for side,peer,ray in (("cyan","amber","cyanToAmber"),("amber","cyan","amberToCyan")):
            seq=r["samples"][:111]
            moving=page.evaluate(GAIT,[dict(tick=t,actor=actor(s[peer])) for t,s in enumerate(seq)])
            for tick in (108,109,110):
                row=seq[tick]
                cam,aim=actor(row[side]),row[ray]
                key=f"{marks.lower()}-{cam['id']}-{tick}"
                assert tick==row["tick"]
                assert aim["pulseReaches"]==aim["torsoSight"]==(tick==108)
                if tick!=108:
                    assert aim["pulseHit"]["faces"][0]["index"]==93
                poses[key]=query(dict(cam,yaw=aim["aimYaw"]),moving[tick],tick)
                frames[key]=dict(tick=tick,seat=cam["id"],marks=marks,open=aim["pulseReaches"])
    assert len(poses)==12
    page.evaluate(SETUP.replace("/* REGION */",REGION),
                  dict(poses=poses,world="yerevan",ids=MESHES,prefix="",labels=LABELS,existing={}))
    for mode in ("webgl","canvas"):
        page.evaluate("gpu=>setPass(gpu)",mode=="webgl")
        for name,pose in poses.items():
            encoded=page.evaluate("""q=>{
              draw(q);
              const c=document.createElement('canvas');
              c.width=800;c.height=450;
              c.getContext('2d').drawImage(view.canvas,0,0,800,450);
              return c.toDataURL('image/jpeg',.94).split(',')[1];
            }""",pose)
            f=mode+"-"+name+".jpg"
            (output/f).write_bytes(base64.b64decode(encoded))
            frames[name][mode]=f
    page.close()
    write(output/"post.json",dict(revision=revision,frames=frames,poses=poses))
    print("Post 93, two destinations, both cameras, WebGL and Canvas recorded at 108, 109 and 110.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("native",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        record(browser,args.url,args.native,args.output)
