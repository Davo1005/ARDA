"""Compare isolated baseline and candidate Coil Market builds with stock Chrome.

Run: python game/qa/coil_rack_check.py BEFORE_URL AFTER_URL OUTPUT_DIR
Both servers must serve the same scene except for the parcel truck.
"""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


RACK = r"""async () => {
  const nativeImage=window.Image, pending=[];
  window.Image=class extends nativeImage {
    constructor(...args) {
      super(...args);
      const loaded=new Promise(resolve=>this.addEventListener('load',()=>setTimeout(resolve,0),{once:true}));
      pending.push([this,loaded]);
    }
  };
  const [{ArenaView},{worldTriangles},{SoftwareWorld},{eyeHeight}]=await Promise.all([
    import('/arena.js'),import('/depot-renderer.js'),import('/world-renderer.js'),import('/movement-stance.js')
  ]);
  const canvas=document.createElement('canvas');
  const width=640,height=360;
  canvas.width=width;canvas.height=height;
  const view=new ArenaView(canvas), layout=await(await fetch('/api/arena?world=tokyo')).json();
  await view.setArena(layout);
  await Promise.all(pending.filter(([img])=>img.src).map(([img,ready])=>Promise.all([img.decode(),ready])));
  window.Image=nativeImage;
  const gpu=view.depot, gl=gpu?.gl, extension=gpu?.multiDraw;
  if(!extension)throw Error('WEBGL_multi_draw required for the paired submission paths');
  const target=document.createElement('canvas');
  target.width=width;target.height=height;
  const ctx=target.getContext('2d',{willReadFrequently:true});
  const software=new SoftwareWorld(worldTriangles(view.scene,'tokyo'));
  const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
    b=>b.toString(16).padStart(2,'0')).join('');
  const cover=view.scene.frontline.cover[0], {x,z}=cover;
  const mesh=view.scene.meshes.find(m=>m.id==='frontline-salvage');
  const shadow=new Uint8Array(512*512*4);
  const saved=gl.getParameter(gl.FRAMEBUFFER_BINDING),fb=gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,gpu.sunlight.texture,0);
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Sunlight map incomplete');
  gl.readPixels(0,0,512,512,gl.RGBA,gl.UNSIGNED_BYTE,shadow);
  gl.bindFramebuffer(gl.FRAMEBUFFER,saved);gl.deleteFramebuffer(fb);
  const actors=gpu.mechanics.draw.bind(gpu.mechanics);
  const shots={},masks={},samples={};
  function pixels(renderer,camera,people,lens,eye=1.33) {
    gpu.lastView=null;gpu.stillReady=false;
    ctx.clearRect(0,0,width,height);
    renderer.draw(ctx,camera,people,camera.yaw,4500,height*1.25*lens,eye,[],view.floorAt.heightAt);
    return ctx.getImageData(0,0,width,height).data;
  }
  for(const side of [-1,1]) {
    const camera={id:'observer',x:x-.58,y:0,z:z+side*5.5,yaw:side>0?Math.PI:0};
    // An oblique view resolves the shutter spacing, the side of each slat and the mail seals.
    const oblique={...camera,x:x+.73*side,z:z+side*4.5};
    oblique.yaw=Math.atan2(x-.64-oblique.x,z-oblique.z);
    for(const [path,renderer] of [['multi',gpu],['single',gpu],['canvas',software]]) {
      gpu.multiDraw=path==='multi'?extension:null;
      for(const detail of path==='canvas'?[1]:[1,.5,0]) {
        gpu.environmentDetail=detail;
        for(const lens of [1,2,3])for(const [angle,pose] of [['flat',camera],['oblique',oblique]]) {
          const key=[side,path,detail,lens,angle].join('/');
          shots[key]=await hash(pixels(renderer,pose,[],lens));
        }
        // Check the lower sill and the two bumper corners from the native crouched eye.
        const crouched={...oblique,y:view.floorAt.heightAt(oblique.x,oblique.z),crouching:true};
        for(const lens of [1,2,3]){
          shots[[side,path,detail,lens,'crouched'].join('/')]=await hash(pixels(renderer,crouched,[],lens,eyeHeight(crouched)));
          // Deliberately lower than a native crouched camera to inspect the chassis edge.
          shots[[side,path,detail,lens,'low-inspection'].join('/')]=await hash(pixels(renderer,oblique,[],lens,.38));
        }
        for(const [name,dx,dz,crouching] of [
          ['hidden',-.58,-1.05,true],['edge',-2.15,-1.05,false],['front',0,1.55,false]
        ]) {
          const actor={id:'target',x:x+dx,y:0,z:z+side*dz,yaw:.45,grounded:true,crouching,
            activeSlot:19,team:side>0?'cyan':'amber',modelId:'wayfinder',walkAmount:.2,walkPhase:.2};
          const key=[side,path,detail,name].join('/');
          if(path==='canvas') {
            shots[key]=await hash(pixels(renderer,camera,[actor],1));
            continue;
          }
          const counts=[];
          for(const clearDepth of [false,true]) {
            gpu.mechanics.draw=(...args)=>{
              gl.clear(gl.COLOR_BUFFER_BIT|(clearDepth?gl.DEPTH_BUFFER_BIT:0));
              return actors(...args);
            };
            const rgba=pixels(renderer,camera,[actor],1),mask=new Uint8Array(width*height);
            for(let i=0;i<mask.length;i++)mask[i]=Number(rgba[i*4+3]>0);
            counts.push(mask.reduce((sum,n)=>sum+n,0));
            masks[key+'/'+Number(clearDepth)]=await hash(mask);
          }
          gpu.mechanics.draw=actors;
          samples[key]=counts;
        }
      }
    }
  }
  if(gl.getError())throw Error('GL error after rack probe');
  return {shots,masks,samples,shadow:await hash(shadow),cover,
    triangles:mesh.faces.reduce((s,f)=>s+f.indices.length-2,0),
    module:await hash(await(await fetch('/assets/dispatch-yard.js')).arrayBuffer())};
}"""


def capture(browser, origin):
    fixed_probe = Path(__file__).with_name("frontline_range_probe.js").read_text(encoding="utf-8")
    fixed = {}
    for path in ("multi", "single"):
        page = browser.new_page()
        try:
            page.goto(origin.rstrip("/") + "/health")
            if path == "single":
                page.evaluate("""() => {
                  const get=WebGLRenderingContext.prototype.getExtension;
                  WebGLRenderingContext.prototype.getExtension=function(name) {
                    return name==='WEBGL_multi_draw'?null:get.call(this,name);
                  };
                }""")
            fixed[path] = page.evaluate(fixed_probe, "tokyo")
        finally:
            page.close()
    page = browser.new_page()
    try:
        page.goto(origin.rstrip("/") + "/health")
        return fixed, page.evaluate(RACK)
    finally:
        page.close()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        fixed_a, a = capture(browser, args.before)
        fixed_b, b = capture(browser, args.after)
        version = browser.version
    fixed = {}
    mismatches = []
    for path, rows in fixed_a.items():
        other = fixed_b[path]
        if len(rows) != 20 or len(other) != 20:
            raise ValueError("Expected 20 accepted poses for each submission path")
        for i, (first, second) in enumerate(zip(rows, other)):
            if any(first[k] != second[k] for k in ("x","y","z","yaw","lens","detail","rgbaSha256")):
                mismatches.append(f"fixed/{path}/{i}")
        reverse_pair = [next(r for r in v if r["name"] == "Deck reverse" and r["lens"] == 3)
                        for v in (rows, other)]
        fixed[path] = {
            "reverseDeck3x": {k: [r[k] for r in reverse_pair] for k in ("vertices", "calls", "ranges")},
            "vertices": [sum(r["vertices"] for r in v) for v in (rows, other)],
            "calls": [sum(r["calls"] for r in v) for v in (rows, other)],
            "ranges": [sum(r["ranges"] for r in v) for v in (rows, other)],
            "deltaByView": [v["vertices"]-u["vertices"] for u,v in zip(rows, other)],
            "rgbaSha256": digest([r["rgbaSha256"] for r in rows]),
        }
    for group in ("shots", "masks", "samples"):
        mismatches.extend(f"{group}/{key}" for key in a[group].keys() | b[group].keys()
                          if a[group].get(key) != b[group].get(key))
    if any(path["vertices"][1] >= path["vertices"][0] for path in fixed.values()):
        mismatches.append("submitted-vertex-reduction")
    for key in ("shadow","cover"):
        if a[key] != b[key]:
            mismatches.append(key)
    for key,(visible,total) in a["samples"].items():
        state = key.split("/")[-1]
        if not total or (state == "edge" and not 0 < visible < total) or (state == "hidden" and visible) or (state == "front" and visible != total):
            mismatches.append("actor-control/" + key)
    if fixed["multi"]["ranges"][0] <= fixed["multi"]["calls"][0] or fixed["single"]["ranges"][0] != fixed["single"]["calls"][0]:
        mismatches.append("submission-path-control")
    result = {"world":"Coil Market", "browser":version, "moduleSha256":[a["module"],b["module"]],
              "measurement":"Actual world GL_TRIANGLES submissions at 480x270, including ranges joined by the renderer. Fewer authored truck faces can also change which neighboring triangle chunks are submitted.",
              "truckTriangles":[a["triangles"],b["triangles"]], "cover":a["cover"], "accepted20":fixed,
              "rack":{"size":[640,360], "sides":2, "angles":["normal","oblique","crouched oblique","0.38 m inspection"], "lenses":[1,2,3],
                      "tiers":{"multi":[1,.5,0],"single":[1,.5,0],"canvas":["native shared detail"]},
                      "rgbaFrames":len(a["shots"]),"rgbaSha256":digest(a["shots"])},
              "bakedShadowSha256":a["shadow"], "maskComparisons":len(a["masks"]),
              "masksSha256":digest(a["masks"]),
              "actorControlPixels":{k:v for k,v in a["samples"].items() if "/multi/1/" in k},
              "mismatches":sorted(mismatches)}
    (args.output/"coil-rack.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    if mismatches:
        raise SystemExit(f"{len(mismatches)} parity/control failures: {mismatches[:8]}")
    print("Matched both truck sides, actor masks and shadow map.", fixed["multi"]["vertices"])


if __name__ == "__main__":
    main()
