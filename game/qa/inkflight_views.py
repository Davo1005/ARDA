"""Compare the two halves of the press room on both renderers and check the rest of the city."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha
from math import atan2,pi
WORLD = "tokyo"
STOPS = ("loom", "pilot", "fold", "sentry", "bend", "table", "west", "east")
ROUTE = {
    "table": (48, 9.32, 0),
    "dive": (48.02, 10.86, 0),
    "press": (46.44, 10.68, atan2(.44,3.2)),
    "east": (51.24, 10.22, atan2(-2.64,3.6)),
    "return": (49.68, 10.64, atan2(-.35,3.15)),
    "west": (44.64, 10.12, atan2(2.64,3.65)),
    "post": (45.49, 11.1, atan2(-.25,2.75)),
    "gate": (50.44, 11.22, atan2(.16,2.7)),
    "back": (48.18,7.3,0),
    "wall": (48,10.1,pi),
    "exit": (48,10.14,pi/2),
    "pilot": (49.76, 8.52,pi),
    "fold": (48.30, 8.51,pi),
    "sentry": (46.21,8.49,pi),
    "water": (48,9.81,pi),
    "bend": (45.27,9.18,atan2(2.73,-3.06)),
    "ship": (50.66,9.56,atan2(-1.77,-3.42)),
    "loom": (47.99,11.54,pi),
    "tide": (48.09,9.4,pi),
    "entry": (44.25,10.04,pi/2)
}

WORKSHOP = "tokyo-district-interior-print-workshop"
SCENE = (IDENTITY.replace("['goldspoke-repair','courier-yard']", json.dumps([WORKSHOP]))
         .replace("if(!m.decoration)", "if(m.id!=='tokyo-district-interior-print-workshop')")
         .replace("after?2:0","after?1:1")
         .replace("return {digest", "const {extent,light}=view.depot.sunlight; return {sunlight:{extent,light},digest"))

INSPECT = """async ({id,after})=>{
  const room=view.scene.meshes.find(m=>m.id===id);
  const fixture=[], prints=[[],[],[],[],[],[]], materials=new Set();
  for(const f of room.faces){
    const points=f.indices.map(i=>room.vertices[i]);
    // The old proofs were five coloured quadrilaterals over the tilted paper.
    const placeholder=!after&&points.length===4&&points.every(([x,y,z])=>
      x>45.8&&x<50.2&&z>13.44&&z<13.56&&y>1.7&&y<2.22);
    if(!placeholder&&f.material.startsWith("tokyo-district-art-")){
      fixture.push([f.material,points]);
      continue;
    }
    if(!view.scene.materials[f.material])throw Error('Unbound finish '+f.material);
    materials.add(f.material);
    const [x,,z]=points[0], index=z<10?5:Math.round((x-48)/.93)+2;
    if(index<0||index>5)throw Error('Detached print');
    const sign=index===5?1:-1;
    if(after)for(let i=2;i<points.length;i++){
      const [[u,v],[a,b],[c,d]]=[points[0],points[i-1],points[i]];
      if(sign*((a-u)*(d-v)-(b-v)*(c-u))<=0)throw Error("Back-facing triangle "+f.material);
    }
    for(const [u,v,d] of points){
      const inside=index===5
        ? Math.abs(u-48)<2.75&&v>.70&&v<1.90&&d>6.12&&d<6.14
        : Math.abs(u-(48+(index-2)*.93))<.33&&v>1.59+.04*(index%3)&&v<2.43&&d>13.45&&d<13.66;
      if(!inside)throw Error("Art leaves the frame "+[index,u,v,d]);
    }
    prints[index].push(points);
  }
  const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(fixture)));
  const digest=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
  return {fixture:{count:fixture.length,digest},materials:[...materials],
    prints:prints.map(faces=>({faces:faces.length,triangles:faces.reduce((n,v)=>n+v.length-2,0),
      bounds:faces.length?[0,1,2].map(i=>{
        const p=faces.flat().map(v=>v[i]);return [Math.min(...p),Math.max(...p)];
      }):null}))};
}"""


def cameras():
    shots = {key:dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for key,(x,z,yaw) in ROUTE.items()}
    for tag in (*STOPS,"press","return","water","dive"):
        for suffix, low, zoom in [("-low",True,1),("-close",False,2),("-near",True,2)]:
            shots[tag+suffix] = dict(shots[tag], crouch=low, zoom=zoom)
    for i in range(5):
        shots[f"proof{i+1}"] = dict(shots["table"], x=48+.93*(i-2),z=9.35,zoom=2)
    return shots


def capture(browser, url, output, side):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace("view.art.skyline","view.art?.skyline"), WORLD)
    geometry = page.evaluate(SCENE, side=="after")
    geometry["room"] = page.evaluate(INSPECT, {"id":WORKSHOP, "after":side=="after"})
    print(side, geometry["room"]["fixture"], [x["faces"] for x in geometry["room"]["prints"]], flush=True)
    shots = cameras()
    for mode, renderer in [("webgl", ART), ("canvas", CANVAS)]:
        target = output / side / mode
        target.mkdir(parents=True, exist_ok=True)
        keys = list(shots)
        for i in range(0, len(keys), 16):
            batch = {name: shots[name] for name in keys[i:i+16]}
            for tag, pixels in page.evaluate(renderer.replace("v.depot=null;v.software=null;", "v.depot=null;"), batch).items():
                info = {}
                save(target, tag, pixels, info)
                shots[tag][mode] = info["sha256"]
    page.close()
    assert not errors, errors
    return dict(mapRevision=revision, geometry=geometry, shots=shots)


def compare(output, editions):
    old, new = editions["before"], editions["after"]
    assert old["mapRevision"] != new["mapRevision"]
    for key in ("sunlight","digest","retained"):
        assert old["geometry"][key]==new["geometry"][key],key
    a, b = [edition["geometry"]["room"] for edition in (old,new)]
    assert a["fixture"]==b["fixture"]
    assert [p["faces"] for p in a["prints"]]==[1,1,1,1,1,0]
    assert [p["faces"] for p in b["prints"]]==[23,22,48,47,27,195]
    report = dict(editions=editions, changes={})
    for mode in ("webgl", "canvas"):
        changes = report["changes"][mode] = {}
        for name in old["shots"]:
            pictures = []
            for side, data in editions.items():
                path = output / side / mode / (name + ".webp")
                assert sha(path.read_bytes()) == data["shots"][name][mode]
                with Image.open(path) as image:
                    pictures.append(image.convert("RGB"))
            r, g, blue = ImageChops.difference(*pictures).split()
            changes[name] = measure(ImageChops.lighter(r, ImageChops.lighter(g, blue)))
        print(mode,len(changes),{tag:changes[tag]["pixels"] for tag in STOPS},flush=True)
        assert all(changes[tag]["pixels"]>1000 for tag in STOPS)
        assert all(changes[f"proof{i+1}"]["pixels"]>1000 for i in range(5))
    (output / "comparison.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        runs = {side: capture(browser, url, args.out, side)
                for side, url in [("before", args.before), ("after", args.after)]}
    compare(args.out, runs)
