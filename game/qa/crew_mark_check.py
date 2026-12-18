"""Review the 24 enamel plates from a walkable position and the same prior camera."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, FRAME, PAIR, write

VISIT = """async key=>{
  const {crewView}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const {enamelPlate}=await import('/assets/crew-marks.js');
  const arena=await (await fetch('/api/arena?world='+key)).json();
  await view.setArena(arena);
  const stop=crewView(key,view.scene);
  const {x,z,index}=stop;
  const clearance=Math.min(arena.halfSize-Math.max(Math.abs(x),Math.abs(z)),
    ...arena.blocks.map(b=>Math.max(Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)));
  const camera=new SoloCamera(arena,stop);
  if(clearance<=.45 || camera.y!==0)throw Error(key+' blocked crew camera');
  camera.setKey('KeyW',true);
  for(let step=0;step<10;step++)camera.step(1/60);
  const moved=Math.hypot(camera.x-x,camera.z-z);
  if(!(Math.abs(moved-1)<.001))throw Error(key+' cannot step forward');
  const body=view.scene.frontline.cover[0];
  const plate={faces:[],vertices:[]};
  enamelPlate(plate,key,body);
  const sides=[0,0];
  for(const {indices} of plate.faces){
    const [[x,y,z],[u,v],[s,t]]=indices.map(i=>plate.vertices[i]);
    if(!(((u-x)*(t-y)-(s-x)*(v-y))*z>0))throw Error(key+' reversed paint');
    sides[Number(z>0)]++;
  }
  if(!sides[0] || sides[0]!==sides[1])throw Error(key+' missing plate');
  const model=view.scene.meshes.find(m=>m.id==='frontline-salvage');
  if(!model || !plate.vertices.every(([x,y,z])=>Math.abs(x)<=.5 && Math.abs(z)<=.5 && y>=0 && y<=1 &&
      model.vertices.some(([a,b,c])=>a===x && b===y && c===z)))throw Error(key+' plate placement');
  return {stop,clearance,moved,facesPerSide:sides[0],body};
}"""

# Count differences inside the sign's framing area, separately from the rest
# of the vehicle. Use the canvas pixels before JPEG encoding.
SAMPLE = """()=>Array.from(view.ctx.getImageData(320,286,160,164).data)"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("prior")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    rows = []
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        old, new = browser.new_page(), browser.new_page()
        for page, url in [(old, args.prior), (new, args.current)]:
            page.goto(url.rstrip("/") + "/health")
            page.evaluate(OPEN)
        keys = new.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).sectors)")
        assert len(keys) == 24
        for serial, key in enumerate(keys, 1):
            row = new.evaluate(VISIT, key)
            pose = {k: row["stop"][k] for k in ("x", "z", "yaw")}
            frame = dict(world=key, pose=dict(y=0, **pose), software=False, updated=True)
            before, after = [page.evaluate(FRAME, frame) for page in (old, new)]
            assert before["revision"] != after["revision"]
            body = old.evaluate("()=>view.scene.frontline.cover[0]")
            assert body == row["body"]
            a, b = [page.evaluate(SAMPLE) for page in (old, new)]
            changed = sum(max(abs(a[i+j]-b[i+j]) for j in range(3)) >= 20 for i in range(0, len(a), 4))
            assert changed > 500, (key, changed)
            name = after["name"]
            pair = new.evaluate(PAIR, [before["jpeg"], after["jpeg"], name])
            photo = f"crew-{serial:02}.jpg"
            (args.output / photo).write_bytes(base64.b64decode(pair))
            row.update(key=key, name=name, before=before["revision"], after=after["revision"],
                       comparison=photo, changedPixels=changed)
            rows.append(row)
            print("PASS", name, row["stop"]["name"], changed, flush=True)
        assert len({r["stop"]["name"] for r in rows}) == len(keys)
    write(args.output / "crew.json", rows)


if __name__ == "__main__":
    main()
