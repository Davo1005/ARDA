"""Compare crew plates or machine displays from matching walkable positions across 24 maps."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, FRAME, PAIR, write
from frontline_cover_check import COVER
from switchyard_cover_check import ACTORS

VISIT = """async ([key,machine])=>{
  const {crewView,machineLog}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const {enamelPlate}=await import('/assets/crew-marks.js');
  const arena=await (await fetch('/api/arena?world='+key)).json();
  await view.setArena(arena);
  const stop=(machine?machineLog:crewView)(key,view.scene);
  const {x,z,index}=stop;
  const clearance=Math.min(arena.halfSize-Math.max(Math.abs(x),Math.abs(z)),
    ...arena.blocks.map(b=>Math.max(Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)));
  const camera=new SoloCamera(arena,stop);
  if(clearance<=.45 || camera.y!==0)throw Error(key+' blocked outpost camera');
  camera.setKey('KeyW',true);
  for(let step=0;step<10;step++)camera.step(1/60);
  const moved=Math.hypot(camera.x-x,camera.z-z);
  if(!(Math.abs(moved-1)<.001))throw Error(key+' cannot step forward');
  const body=view.scene.frontline.cover[Number(machine)];
  const plate={faces:[],vertices:[]};
  if(machine){
    const {instrumentFaces}=await import('/assets/machine-panels.js');
    instrumentFaces(plate,key);
  }else enamelPlate(plate,key,body);
  const sides=[0,0];
  for(const {indices} of plate.faces){
    const [[x,y,z],[u,v],[s,t]]=indices.map(i=>plate.vertices[i]);
    if(machine && x===u && u===s){
      const [[,a,b],[,c,d],[,e,f]]=indices.map(i=>plate.vertices[i]);
      if(!(((c-a)*(f-b)-(d-b)*(e-a))*x>0))throw Error(key+' reversed vent');
    }else{
      if(!(((u-x)*(t-y)-(s-x)*(v-y))*z>0))throw Error(key+' reversed paint');
      sides[Number(z>0)]++;
    }
  }
  if(!sides[0] || sides[0]!==sides[1])throw Error(key+' missing plate');
  const model=view.scene.meshes.find(m=>m.id===(machine?'frontline-foundry':'frontline-salvage'));
  if(!model || !plate.vertices.every(([x,y,z])=>Math.abs(x)<=.5 && Math.abs(z)<=.5 && y>=0 && y<=1 &&
      model.vertices.some(([a,b,c])=>a===x && b===y && c===z)))throw Error(key+' plate placement');
  const result={stop,clearance,moved,facesPerSide:sides[0],body};
  if(machine){
    for(let i=0;i<11;i++)camera.step(1/60);
    if(Math.hypot(camera.x-x,camera.z-z)<2)throw Error(key+' blocked actor position');
    result.actor={x:camera.x,z:camera.z};
  }
  return result;
}"""

# Count differences inside the sign's framing area, separately from the rest
# of the vehicle. Use the canvas pixels before JPEG encoding.
SAMPLE = """()=>{
  const pixels=view.ctx.getImageData(320,286,160,164).data;
  let data='';
  for(let i=0;i<pixels.length;i+=8192)data+=String.fromCharCode(...pixels.subarray(i,i+8192));
  return btoa(data);
}"""


# Match the lowered 2x reader pose in Explore. Keep the same yaw and
# frozen simulation time on both builds. Do not carry zoom into actor tests.
DETAIL = """pose=>{
  view.exploreMagnified=true;
  try{
    view.render({id:'field-camera',...pose,y:0,crouching:true},[],pose.yaw,4500,false);
    return view.canvas.toDataURL('image/jpeg',.93);
  }finally{view.exploreMagnified=false;}
}"""


def actor_controls(old, new, row, pose):
    probes = [dict(**row["actor"], crouching=flag) for flag in (False, True)]
    config = dict(camera=dict(id="observer", y=0, **pose), targets=probes)
    before, after = [page.evaluate(ACTORS, config)["samples"] for page in (old, new)]
    assert before == after and len(after) == 6
    assert all(s["visible"] > 0 for s in after)
    row["visiblePixels"] = [s["visible"] for s in after]
    # Five sectors use only the two outposts as cover.
    extra = new.evaluate("()=>view.scene.frontline.cover.length-2")
    row["panels"] = new.evaluate(COVER) if extra else 0
    assert row["panels"] == extra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("prior")
    parser.add_argument("output", type=Path)
    parser.add_argument("--machine", action="store_true", help="Use the opposite outpost and verify foreground actors")
    args = parser.parse_args()
    kind = "machine" if args.machine else "crew"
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
            row = new.evaluate(VISIT, [key, args.machine])
            pose = {k: row["stop"][k] for k in ("x", "z", "yaw")}
            frame = dict(world=key, pose=dict(y=0, **pose), software=False, updated=True)
            before, after = [page.evaluate(FRAME, frame) for page in (old, new)]
            assert before["revision"] != after["revision"]
            body = old.evaluate("i=>view.scene.frontline.cover[i]", int(args.machine))
            assert body == row["body"]
            a, b = [base64.b64decode(page.evaluate(SAMPLE)) for page in (old, new)]
            changed = sum(max(abs(a[i+j]-b[i+j]) for j in range(3)) >= 20 for i in range(0, len(a), 4))
            assert changed > 500, (key, changed)
            name = after["name"]
            pair = new.evaluate(PAIR, [before["jpeg"], after["jpeg"], name])
            photo = f"{kind}-{serial:02}.jpg"
            if args.machine:
                images = [page.evaluate(DETAIL, pose) for page in (old, new)]
                assert images[0] != images[1], key
                detail = new.evaluate(PAIR, [*images, name + "  2×"])
                row["detail"] = f"detail-{serial:02}.jpg"
                (args.output / row["detail"]).write_bytes(base64.b64decode(detail))
                actor_controls(old, new, row, pose)
            (args.output / photo).write_bytes(base64.b64decode(pair))
            row.update(key=key, name=name, before=before["revision"], after=after["revision"],
                       comparison=photo, changedPixels=changed)
            rows.append(row)
            print("PASS", name, row["stop"]["name"], changed, flush=True)
        assert len({r["stop"]["name"] for r in rows}) == len(keys)
    write(args.output / f"{kind}.json", rows)


if __name__ == "__main__":
    main()
