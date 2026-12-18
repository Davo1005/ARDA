"""Compare Kiln Arcade trolley finish, actor contrast and occlusion on two native builds.

Usage: python game/qa/kiln_contrast_check.py BEFORE_URL AFTER_URL OUTPUT_DIR
Requires Playwright with Chrome and Pillow.
"""
import argparse
import base64
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


# Cameras stand 5.5 m from the centre of the trolley. Positions are local to its
# long faces. Measuring both colours from each direction avoids confounding team
# appearance with the sunlight direction.
PROBE = r"""async () => {
  const width = 800, height = 450, time = 4500, eye = 1.33, focal = height * 1.25;
  const NativeImage = window.Image, pending = [];
  window.Image = class extends NativeImage {
    constructor(...args) {
      super(...args);
      const loaded = new Promise(resolve => this.addEventListener("load", () => setTimeout(resolve, 0), {once:true}));
      pending.push([this, loaded]);
    }
  };
  const {ArenaView} = await import("/arena.js");
  const canvas = document.createElement("canvas");
  canvas.style.cssText = "width:800px;height:450px;display:block";
  document.body.replaceChildren(canvas);
  const view = new ArenaView(canvas);
  const response = await fetch("/api/arena?world=kiln-arcade");
  if (!response.ok) throw Error("Kiln Arcade layout is unavailable");
  const arena = await response.json();
  await view.setArena(arena);
  await Promise.all(pending.filter(([img]) => img.src).map(([img, loaded]) => Promise.all([img.decode(), loaded])));
  window.Image = NativeImage;

  const renderer = view.depot, gl = renderer?.gl;
  if (!gl) throw Error("Native WebGL required");
  const hash = async data => Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", data)),
    byte => byte.toString(16).padStart(2, "0")).join("");
  const encode = value => new TextEncoder().encode(JSON.stringify(value));
  const model = view.scene.meshes.find(m => m.id === "frontline-screen-3");
  const instance = view.scene.instances.find(i => i.mesh === model?.id);
  if (!model || !instance) throw Error("Casting trolley mesh is missing");
  const [cx, ,cz] = instance.position;
  const mesh = {instance, faces:model.faces.length, triangles:model.faces.reduce((sum,face) => sum + face.indices.length-2, 0),
    bounds:[0,1,2].map(axis => {
      const values = model.vertices.map(p => p[axis]);
      return [Math.min(...values),Math.max(...values)];
    })};
  const {mapRevision, ...layout} = arena;
  const layoutHash = await hash(encode(layout));
  const moduleHash = await hash(await (await fetch("/assets/kiln-trolley.js")).arrayBuffer());

  // Project the full cover box into the native sunlight map. The margin includes
  // its filtered edge. Distant artwork can change other parts of the map.
  const cover = view.scene.frontline.cover[5];
  const {extent, light} = renderer.sunlight;
  function shadowRange(axis, centre, span) {
    const coords = [];
    for (const edge of [-.5,.5]) for (const y of [0,cover.h])
      coords.push((centre+edge*span-y*light[axis]-extent[axis])*extent[axis+2]*512);
    return [Math.max(0,Math.floor(Math.min(...coords))-2), Math.min(512,Math.ceil(Math.max(...coords))+2)];
  }
  const [left,right]=shadowRange(0,cx,cover.w), [bottom,top]=shadowRange(1,cz,cover.d);
  const savedFB = gl.getParameter(gl.FRAMEBUFFER_BINDING), fb = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, renderer.sunlight.texture, 0);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw Error("Sunlight framebuffer incomplete");
  const shadow = new Uint8Array(512*512*4);
  gl.readPixels(0,0,512,512,gl.RGBA,gl.UNSIGNED_BYTE,shadow);
  const localShadow = new Uint8Array((right-left)*(top-bottom)*4);
  gl.readPixels(left,bottom,right-left,top-bottom,gl.RGBA,gl.UNSIGNED_BYTE,localShadow);
  gl.bindFramebuffer(gl.FRAMEBUFFER,savedFB);
  gl.deleteFramebuffer(fb);
  if (gl.getError()) throw Error("Shadow map readback failed");

  const target = document.createElement("canvas");
  target.width = width; target.height = height;
  const ctx = target.getContext("2d", {willReadFrequently:true});
  const actors = renderer.mechanics.draw.bind(renderer.mechanics);
  const photos = {}, spawnViews = {}, rows = [];
  Date.now = () => 1740000000000;
  function renderCamera(camera, people = []) {
    renderer.mechanics.draw = actors;
    view.render(camera, people, camera.yaw, time, false);
  }
  function actorPixels(camera, actor, covered) {
    // Clear the world colour just before the native actor pass. Keep its depth
    // buffer for the occluded image and clear depth for the control image.
    renderer.mechanics.draw = (...args) => {
      gl.clear(gl.COLOR_BUFFER_BIT | (covered ? 0 : gl.DEPTH_BUFFER_BIT));
      return actors(...args);
    };
    renderer.lastView = null;
    renderer.stillReady = false;
    ctx.clearRect(0,0,width,height);
    renderer.draw(ctx,camera,[actor],camera.yaw,time,focal,eye,[],view.floorAt.heightAt);
    return ctx.getImageData(0,0,width,height).data;
  }
  const luma = (pixels,j) => .2126*pixels[j]+.7152*pixels[j+1]+.0722*pixels[j+2];
  function median(values) {
    if (!values.length) return null;
    values.sort((a,b) => a-b);
    const middle = Math.floor(values.length/2);
    const value = values.length%2 ? values[middle] : (values[middle-1]+values[middle])/2;
    return Math.round(value*10)/10;
  }
  async function measure(rgba,backdrop) {
    const mask = new Uint8Array(width*height), differences = [], boundary = [];
    for (let i=0;i<mask.length;i++) mask[i]=rgba[4*i+3] ? 1 : 0;
    for (let i=0;i<mask.length;i++) {
      if (!mask[i]) continue;
      const delta = Math.abs(luma(rgba,i*4)-luma(backdrop,i*4))*rgba[4*i+3]/255;
      differences.push(delta);
      const x=i%width, y=Math.floor(i/width);
      if (x===0 || y===0 || x===width-1 || y===height-1 ||
        !mask[i-1] || !mask[i+1] || !mask[i-width] || !mask[i+width]) boundary.push(delta);
    }
    return {pixels:differences.length, mask:await hash(mask), medianLuma:median(differences),
      outlineMedianLuma:median(boundary)};
  }

  for (const [key,x,z,yaw] of [["cyan",0,-16,0],["amber",0,16,Math.PI]]) {
    const camera={id:"observer",x,y:0,z,yaw};
    renderCamera(camera);
    spawnViews[key]=await hash(view.ctx.getImageData(0,0,width,height).data);
  }
  for (const [side,sign] of [["south",-1],["north",1]]) {
    const camera={id:"observer",x:cx,y:0,z:cz+sign*5.5,yaw:sign===1?Math.PI:0};
    const close={id:"observer",x:cx+(sign===1?2.6:-2.65),y:0,z:cz+(sign===1?4.15:-4.23)};
    close.yaw=Math.atan2(cx-close.x,cz-close.z);
    view.environmentDetail=1;
    renderCamera(close);
    photos[side+"-trolley"]=canvas.toDataURL().split(",")[1];
    for (const [tier,level] of [["high",1],["balanced",.5],["low",0]]) {
      view.environmentDetail=level;
      renderCamera(camera);
      const bg=view.ctx.getImageData(0,0,width,height).data;
      for (const team of ["cyan","amber"]) for (const crouching of [false,true]) {
        const stance=crouching?"crouching":"standing";
        for (const [position,x,z] of [["front",cx-.1,cz+sign*1.55],
          ["front-edge",cx+.57,cz+sign*.92],["behind-edge",cx+1.30,cz-sign*.74],
          ["behind",cx,cz-sign*.75]]) {
          const actor={id:"target",x,y:0,z,yaw:.45,team,modelId:"wayfinder",grounded:true,
            crouching,walkAmount:.2,walkPhase:.2,activeSlot:19};
          const visible=await measure(actorPixels(camera,actor,true),bg);
          const free=actorPixels(camera,actor,false), freeMask=new Uint8Array(width*height);
          let count=0;
          for(let i=0;i<freeMask.length;i++) if(free[4*i+3]){freeMask[i]=1;count++;}
          rows.push({side,team,stance,tier,position,visible,uncovered:{pixels:count,mask:await hash(freeMask)}});
          if(tier==="high" && position==="front"){
            renderCamera(camera,[actor]);
            photos[[side,team,stance].join("-")]=canvas.toDataURL().split(",")[1];
          }
        }
      }
    }
  }
  renderer.mechanics.draw=actors;
  if(gl.getError())throw Error("WebGL error after actor comparison");
  return {world:arena.world,layoutHash,moduleHash,shadowHash:await hash(shadow),mesh,spawnViews,rows,photos,localShadow:{bounds:[left,bottom,right,top],sha256:await hash(localShadow)}};
}"""


def capture(browser, origin):
    page = browser.new_page(viewport={"width": 800, "height": 450})
    try:
        page.goto(origin.rstrip("/") + "/health")
        return page.evaluate(PROBE)
    finally:
        page.close()


def comparison_photo(folder, side, baseline, candidate):
    labels = [("trolley", "Trolley"), ("cyan-standing", "Cyan standing"),
              ("amber-standing", "Amber standing"), ("cyan-crouching", "Cyan crouching"),
              ("amber-crouching", "Amber crouching")]
    sheet = Image.new("RGB", (1000, 5 * 310), "#19232b")
    pen = ImageDraw.Draw(sheet)
    for y, (key, label) in enumerate(labels):
        for x, (edition, pictures) in enumerate([("Before", baseline), ("After", candidate)]):
            image = Image.open(io.BytesIO(base64.b64decode(pictures[f"{side}-{key}"]))).convert("RGB")
            image.thumbnail((500, 281), Image.Resampling.LANCZOS)
            sheet.paste(image, (x * 500, y * 310 + 29))
            pen.text((x * 500 + 10, y * 310 + 8), f"{edition}  |  {side.title()}  |  {label}", fill="white")
    sheet.save(folder / f"kiln-contrast-{side}.jpg", quality=92)


def compare(before, after):
    for field in ["world", "layoutHash", "localShadow"]:
        if before[field] != after[field]:
            raise ValueError(f"Changed {field}")
    for field in ("instance", "bounds"):
        if before["mesh"][field] != after["mesh"][field]:
            raise ValueError(f"Changed trolley {field}")
    if after["mesh"]["triangles"] > before["mesh"]["triangles"]:
        raise ValueError("Trolley exceeds its previous triangle budget")
    samples = []
    for a, b in zip(before["rows"], after["rows"], strict=True):
        sample = {k: a[k] for k in ("side", "team", "stance", "tier", "position")}
        if any(b[k] != v for k, v in sample.items()):
            raise ValueError(f"Mismatched pose {sample}")
        if (a["visible"]["mask"] != b["visible"]["mask"] or a["uncovered"] != b["uncovered"]
                or not b["uncovered"]["pixels"]):
            raise ValueError(f"Changed actor occlusion at {sample}")
        if sample["position"] == "behind-edge" and not 0 < b["visible"]["pixels"] < b["uncovered"]["pixels"]:
            raise ValueError(f"Missing partially visible player at {sample}")
        if sample["position"] in ("front", "front-edge") and b["visible"]["medianLuma"] <= a["visible"]["medianLuma"]:
            raise ValueError(f"Foreground contrast failed to improve at {sample}")
        if sample["position"] in ("front", "front-edge", "behind-edge") and (
                b["visible"]["outlineMedianLuma"] <= a["visible"]["outlineMedianLuma"]):
            raise ValueError(f"Outline contrast failed to improve at {sample}")
        if sample["position"] == "behind" and sample["stance"] == "crouching" and b["visible"]["pixels"]:
            raise ValueError(f"Crouching player is visible through the trolley at {sample}")
        samples.append({**sample, "visiblePixels": b["visible"]["pixels"],
                        "uncoveredPixels": b["uncovered"]["pixels"],
                        "medianLuma": [v["visible"]["medianLuma"] for v in (a, b)],
                        "outlineMedianLuma": [v["visible"]["outlineMedianLuma"] for v in (a, b)]})
    return samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", help="Prior native server root URL")
    parser.add_argument("after", help="Candidate native server root URL")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        before, after = [capture(browser, origin) for origin in (args.before, args.after)]
        chrome = browser.version
    rows = compare(before, after)
    for side in ["south", "north"]:
        comparison_photo(args.output, side, before["photos"], after["photos"])
    receipt = {"browser": chrome, "size": [800, 450], "world": "kiln-arcade",
               "method": "For each visible native actor pixel, compare its alpha-weighted Rec.709 luma to the static background at the same pixel. Outline pixels have an uncovered four-neighbour. Values are [before, after] in 0–255 code units. Covered and depth-cleared actor masks are compared byte for byte.",
               "moduleSha256": [before["moduleHash"], after["moduleHash"]], "mesh": after["mesh"],
               "mapGeometrySha256": after["layoutHash"], "localShadow": after["localShadow"],
               "wholeShadowMapSha256": [before["shadowHash"], after["shadowHash"]],
               "spawnViewsSha256": [before["spawnViews"], after["spawnViews"]], "samples": rows}
    (args.output / "contrast.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"Matched {len(rows)} actor masks and controls plus the local baked shadow.")


if __name__ == "__main__":
    main()
