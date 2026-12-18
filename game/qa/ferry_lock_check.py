"""Verify Rime Ferry's off-map lock, twin funnels and latch on two published builds.

Usage: python game/qa/ferry_lock_check.py BEFORE_URL AFTER_URL OUT
Requires Playwright and Chrome. Produces native before/after pairs and ferry-lock.json.
"""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, PAIR, write


CAMERAS = [
    {"name": "lane", "x": 0, "z": -22.25, "yaw": math.pi},
    {"name": "dock", "x": 6, "z": -27, "yaw": math.atan2(-6.35, -19)},
]


CAPTURE = r"""async ({poses,canvasMode,required})=>{
  const nativeImage=window.Image,pending=[];
  window.Image=class extends nativeImage{
    constructor(...args){super(...args);const loaded=new Promise(resolve=>this.addEventListener('load',()=>setTimeout(resolve,0),{once:true}));pending.push([this,loaded]);}
  };
  const layout=await(await fetch('/api/arena?world=stockholm')).json();
  await view.setArena(layout);
  await Promise.all(pending.filter(([i])=>i.src).map(([i,r])=>Promise.all([i.decode(),r])));
  window.Image=nativeImage;
  const scene=view.scene, gpu=view.depot;
  if(!gpu?.gl || layout.world!=='stockholm' || scene.atmosphere.weather!=='snow')throw Error('Missing native winter scene');
  if(canvasMode)view.depot=null;
  const time=4500;Date.now=()=>1740000000000;
  const hash=async d=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',d)),b=>b.toString(16).padStart(2,'0')).join('');
  const extent=points=>[0,1,2].map(axis=>[Math.min(...points.map(v=>v[axis])),Math.max(...points.map(v=>v[axis]))]);
  const boat=scene.meshes.find(m=>m.id==='rime-ferry'),lock=scene.meshes.find(m=>m.id==='rime-lock');
  const meshes={},groups=new Map();
  for(const m of [boat,lock].filter(Boolean)){
    const placements=scene.instances.filter(i=>i.mesh===m.id);
    if(placements.length!==1||placements[0].position.some(n=>n!==0)||placements[0].scale.some(n=>n!==1)||placements[0].rotationY!==0)
      throw Error('Expected a single world-coordinate placement for '+m.id);
    const bounds=extent(m.vertices);
    if(!m.faces.length || !bounds.flat().every(Number.isFinite) || bounds[2][1]>=-layout.halfSize)
      throw Error('Scenery reaches the playable boundary: '+m.id+' '+JSON.stringify(bounds));
    meshes[m.id]={bounds,triangles:m.faces.reduce((sum,f)=>sum+f.indices.length-2,0)};
  }
  if(required&&(!boat||!lock))throw Error('Missing rime-ferry or rime-lock');
  if(boat&&lock){
    // Split the upper gold faces only across an actual empty horizontal interval.
    // This preserves each physical stack as a unit irrespective of the vessel's heading.
    const stacks=boat.faces.filter(f=>f.material==='rimeFunnel').map(face=>({face,box:extent(face.indices.map(i=>boat.vertices[i]))}))
      .filter(item=>item.box[1][1]>3);
    let split=null;
    for(const axis of [0,2]){
      const ordered=[...stacks].sort((a,b)=>a.box[axis][0]-b.box[axis][0]);let end=-Infinity;
      for(let i=0;i<ordered.length;i++){
        const gap=ordered[i].box[axis][0]-end;
        if(i&&gap>.02&&(!split||split.gap<gap))split={gap,sets:[ordered.slice(0,i),ordered.slice(i)]};
        end=Math.max(end,ordered[i].box[axis][1]);
      }
    }
    if(!split)throw Error('Upper gold faces do not form two separated funnels');
    split.sets.forEach((set,i)=>groups.set('funnel-'+(i+1),{mesh:boat,faces:new Set(set.map(v=>v.face))}));
    // The two tower lamps share the latch's red paint. Isolate the central
    // hardware by its overlap with the lock's centreline.
    const mid=meshes[lock.id].bounds[0].reduce((a,b)=>a+b,0)/2;
    const red=lock.faces.filter(f=>f.material==='rimeLatch');
    const intervals=red.map(face=>({face,x:extent(face.indices.map(i=>lock.vertices[i]))[0]}))
      .sort((a,b)=>a.x[0]-b.x[0]);
    const islands=[];
    for(const {face,x} of intervals){
      let island=islands.at(-1);
      if(!island||x[0]>island.hi+.001){island={lo:x[0],hi:x[1],faces:[]};islands.push(island);}
      island.hi=Math.max(island.hi,x[1]);island.faces.push(face);
    }
    const centreHardware=islands.find(i=>i.lo<=mid&&mid<=i.hi)?.faces??[];
    groups.set('latch',{mesh:lock,faces:new Set(centreHardware)});
    if(!groups.get('latch').faces.size)throw Error('The lock has no red latch');
  }
  const {SoloCamera}=await import('/solo-camera.js');
  const trials=[],photos={},geometry={};
  for(const [tag,{mesh,faces}] of groups)geometry[tag]=extent([...faces].flatMap(f=>f.indices.map(i=>mesh.vertices[i])));
  for(const p of poses){
    const walk=new SoloCamera(layout,p),support=view.floorAt.heightAt.supportAt?.(p.x,p.z)??0;
    if(Math.max(Math.abs(p.x),Math.abs(p.z))>layout.halfSize-.45 || layout.blocks.some(b=>
        Math.abs(b.x-p.x)<b.w/2+.45&&Math.abs(b.z-p.z)<b.d/2+.45&&support<b.h))throw Error('Occupied camera '+p.name);
    walk.setKey('KeyW',true);const next=walk.step(1/60);
    if(Math.hypot(next.x-p.x,next.z-p.z)<.095)throw Error('Camera cannot move toward lock: '+p.name);
    p.y=support;
    for(const zoom of [1,2])for(const tier of [1,.5,0])trials.push({p,zoom,tier});
  }
  function apply(s){
    view.scene=s;view.software=null;
    if(!canvasMode){gpu.setScene(s,'stockholm');gpu.lastView=null;gpu.stillReady=false;}
  }
  function frame({p,zoom,tier}){
    view.environmentDetail=tier;view.exploreMagnified=zoom===2;
    view.render({id:'ferry-observer',...p},[],p.yaw,time,false);
    return view.ctx.getImageData(0,0,800,450).data;
  }
  function changed(a,b){
    let count=0;
    for(let k=0;k<a.length;k+=4){
      if(Math.abs(a[k]-b[k])>=3||Math.abs(a[k+1]-b[k+1])>=3||Math.abs(a[k+2]-b[k+2])>=3)count++;
    }
    return count;
  }
  const natives=[],rows=[];
  for(const t of trials){
    const image=frame(t);natives.push(image);
    const name=t.p.name+'-'+t.zoom+'x';
    if(t.tier===1)photos[name]=view.canvas.toDataURL('image/jpeg',.95);
    // Shelter disables only the native airborne overlay on these fixed, inactive cameras.
    const sheltered=view.sheltered;
    view.scene={...scene,shelterAt:()=>true};const without=frame(t);view.scene=scene;
    rows.push({camera:t.p.name,zoom:t.zoom,tier:t.tier,sheltered,snowPixels:changed(image,without),
      sha256:await hash(image),features:{}});
  }
  for(const [tag,{mesh,faces}] of groups){
    // Two paints on exactly the same labelled faces preserve their depth and all
    // foreground occluders. The native image supplies the colour at those pixels.
    const tagMaterial='qaLockSurface';
    const models=scene.meshes.map(m=>m===mesh?{...m,faces:m.faces.map(f=>faces.has(f)?{...f,material:tagMaterial}:f)}:m);
    const captures=[];
    for(const color of ['#ff00ff','#00ff00']){
      apply({...scene,materials:{...scene.materials,[tagMaterial]:{color}},meshes:models});
      captures.push(trials.map(frame));
    }
    for(let j=0;j<trials.length;j++){
      const a=captures[0][j],b=captures[1][j],original=natives[j];
      let pixels=0,colored=0,left=800,right=-1,top=450,bottom=-1,sx=0,sy=0;
      for(let k=0;k<a.length;k+=4){
        if(a[k]-b[k]<26||b[k+1]-a[k+1]<26)continue;
        const x=(k>>2)%800,y=Math.floor((k>>2)/800);
        pixels++;sx+=x;sy+=y;left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y);
        const r=original[k],g=original[k+1],blue=original[k+2];
        if(tag==='latch' ? r>g+12&&r>blue+12 : r>blue+12&&g>blue+8)colored++;
      }
      rows[j].features[tag]={pixels,colored,bounds:pixels?[left,top,right,bottom]:null,
        centre:pixels?[+(sx/pixels).toFixed(1),+(sy/pixels).toFixed(1)]:null};
    }
  }
  if(canvasMode&&!view.software || !canvasMode&&gpu.gl.getError())throw Error('Native renderer failed');
  return {poses,meshes,geometry,photos,rows,revision:layout.mapRevision,halfSize:layout.halfSize,
    layoutHash:await hash(new TextEncoder().encode(JSON.stringify([layout.blocks,layout.walkSurfaces])))};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    results, issues = {}, []
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        for mode in ["WebGL", "Canvas"]:
            captures = []
            for required, url in [(False, args.before_url), (True, args.after_url)]:
                page = browser.new_page(viewport={"width": 800, "height": 450}, reduced_motion="no-preference")
                page.goto(url.rstrip("/") + "/health")
                page.evaluate(OPEN)
                captures.append(page.evaluate(CAPTURE, {"poses": CAMERAS, "canvasMode": mode == "Canvas", "required": required}))
                page.close()
            before, after = captures
            if before["layoutHash"] != after["layoutHash"] or before["poses"] != after["poses"]:
                issues.append(f"{mode} playable solids, walks or camera heights changed")
            page = browser.new_page()
            photos = {}
            for key, image in after["photos"].items():
                name = f"{mode.lower()}-lock-{key}.jpg"
                jpg = page.evaluate(PAIR, [before["photos"][key], image, f"Rime Ferry · {key} · {mode}"])
                (args.out/name).write_bytes(base64.b64decode(jpg))
                photos[key] = name
            page.close()
            for edition, sample in [("before", before), ("after", after)]:
                for row in sample["rows"]:
                    where = f"{edition} {mode} {row['camera']} {row['zoom']}x {row['tier']}"
                    moving_snow = row["zoom"] == 1 and row["tier"] > 0
                    if moving_snow != (row["snowPixels"] > 0):
                        issues.append(f"{where}: snow comparison returned {row['snowPixels']} pixels")
                    if edition == "after":
                        funnels = [row["features"][f"funnel-{i}"]["bounds"] for i in (1, 2)]
                        if all(funnels):
                            left, right = sorted(funnels, key=lambda box: box[0])
                            if right[0] <= left[2] + 1:
                                issues.append(f"{where}: the two visible funnel silhouettes overlap horizontally")
                        for tag, feature in row["features"].items():
                            if feature["pixels"] < 6 or feature["colored"] < 4:
                                issues.append(f"{where}: {tag} has {feature['pixels']} visible pixels, {feature['colored']} in its native colour")
            before.pop("photos")
            after.pop("photos")
            results[mode] = {"before": before, "after": after, "photos": photos}
            print(f"{mode} measured both viewpoints, six tier/lens combinations each", flush=True)
        report = {"world": "stockholm", "browser": browser.version, "size": [800, 450],
                  "method": "Both native renderers at the same poses and time. Two diagnostic paints identify visible pixels on each physical funnel and the latch only, with the complete scene and snow present. Their unmodified colour is measured in the original frame. A same-time sheltered control measures airborne snow.",
                  "renderers": results, "issues": issues}
    write(args.out/"ferry-lock.json", report)
    if issues:
        raise SystemExit("\n".join(issues))


if __name__ == "__main__":
    main()
