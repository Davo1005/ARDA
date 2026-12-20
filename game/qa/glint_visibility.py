"""Attribute Glint's 11 blocked WebGL-only silhouettes and two positive controls.

Measure real frames in Chrome, then omit only selected triangles in intercepted
browser responses. Never change avatar slot, camera, posture, or time.
Run against a local Crossgrain publication and the Glint poses.json ledger.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from playwright.sync_api import sync_playwright

from crossgrain_visibility import reference
from lampline_check import OPEN, load, probe_path
from prismline_visibility import frozen
from rivetline_edges import WORLD, open_game

# Calibrate in a second context using the game's actual context attributes.
# Coordinates are relative to the pixel's upper left, positive Y down.
CALIBRATE = r"""()=>{
  const actual=view.depot.gl;
  const canvas=document.createElement('canvas');
  const n=16; canvas.width=canvas.height=2*n;
  const gl=canvas.getContext("webgl",actual.getContextAttributes());
  const program=gl.createProgram();
  for(const [type,src] of [[gl.VERTEX_SHADER,"attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}"],
                            [gl.FRAGMENT_SHADER,"void main(){gl_FragColor=vec4(1.);}"]]){
    const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);gl.attachShader(program,s);
  }
  gl.linkProgram(program);gl.useProgram(program);
  const xy=[];
  // Each rectangle covers the upper-left subregion of a single isolated pixel.
  // Increasing either boundary by 1/16 adds one band. Resolve each with readPixels.
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
    const x=i/n-1,y=1-j/n,u=x+(i+.5)/n/n,v=y-(j+.5)/n/n;
    xy.push(x,y,x,v,u,y,u,y,x,v,u,v);
  }
  const a=gl.getAttribLocation(program,'a');
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(xy),gl.STATIC_DRAW);
  gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
  gl.clear(gl.COLOR_BUFFER_BIT);gl.drawArrays(gl.TRIANGLES,0,xy.length/2);
  const pixels=new Uint8Array(4*n*n);
  gl.readPixels(0,n,n,n,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  const alpha=(x,y)=>x<0||y<0?0:pixels[((n-y-1)*n+x)*4+3];
  const count=(x,y)=>Math.round(alpha(x,y)*4/255);
  const points=[];
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
    const freq=count(i,j)-count(i-1,j)-count(i,j-1)+count(i-1,j-1);
    if(freq) points.push([i/n,j/n,freq]);
  }
  const debug=actual.getExtension('WEBGL_debug_renderer_info');
  return {samples:actual.getParameter(actual.SAMPLES),probeSamples:gl.getParameter(gl.SAMPLES),points,
    renderer:debug?actual.getParameter(debug.UNMASKED_RENDERER_WEBGL):actual.getParameter(actual.RENDERER),
    alpha:[...new Set(Array.from(pixels))].sort((a,b)=>a-b),error:gl.getError()};
}"""

CAPTURE = r"""({q,active,webgl,isolate})=>{
  const r=view.depot, gl=r.gl, c=view.canvas, scene=view.scene;
  const canvas=document.createElement('canvas');
  canvas.width=640; canvas.height=360;
  const reader=canvas.getContext('2d',{willReadFrequently:true});
  reader.globalCompositeOperation='copy';
  let lights=true,lightFaces;
  view.depot=webgl?r:null;
  view.scene={...scene,viewFaces(camera,eye,context){
    if(context.active!==active)throw Error('Wrong camera mode');
    const list=scene.viewFaces(camera,eye,context);
    const unlit=list.filter(face=>face.rivet===undefined);
    lightFaces=list.length-unlit.length;
    return lights?list:unlit;
  }};
  const frame=(actor,lit=true,shadow=true)=>{
    lights=lit; r.lastView=null; view.movement.reset();
    window.skipShadows=!shadow;window.bootFaces=0;window.joints=null;
    view.render(q.camera,actor?q.actors:[],q.camera.yaw,q.timeMs,active,[],[],[],null);
    if(c.width!==640||c.height!==360||gl.getError())throw Error('Unexpected raster');
    reader.drawImage(c,0,0);
    return reader.getImageData(0,0,640,360).data;
  };
  const delta=(a,b)=>{
    const v=[];
    for(let i=0;i<a.length;i+=4){
      if(a[i]===b[i]&&a[i+1]===b[i+1]&&a[i+2]===b[i+2])continue;
      v.push([(i/4)%640,Math.floor(i/2560),a[i],a[i+1],a[i+2],b[i],b[i+1],b[i+2]]);
    }
    return v;
  };
  try{
    const clean=frame(false);
    const sw=view.software,z=webgl?null:sw.depth.slice();
    const full=frame(true);
    const out={rgb:delta(clean,full),lightFaces,bootFaces:window.bootFaces,joints:window.joints};
    if(!webgl){
      const f=sw.focus;
      out.rays=[0,0,0];
      for(let i=0;i<z.length;i++)if(sw.depth[i]>z[i]){
        const ray=i<f.first?1:(i-f.first)%f.stride<f.width?0:2;
        out.rays[ray]++;
      }
    }
    if(isolate){
      const depth=webgl?null:sw.depth.slice();
      const dim=frame(true,false);
      const noShadow=frame(true,true,false);
      const bare=frame(true,false,false);
      if(!webgl&&!depth.every((d,i)=>d===sw.depth[i]))throw Error('Depth drift');
      out.shadow=delta(noShadow,full);
      out.shadowUnlit=delta(bare,dim);
      const base=frame(false,false);
      out.plain=delta(base,dim);
      out.lightPixels=delta(base,clean).length;
    }
    return out;
  } finally {view.depot=r;view.scene=scene;window.skipShadows=false;}
}"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def packed(rows):
    return sha(struct.pack(f"<{len(rows)}I", *rows))


def rgb_values(pixels):
    return [256 * (640 * y + x) + max(abs(r - u), abs(g - v), abs(b - w))
            for x, y, r, g, b, u, v, w in pixels]


def alpha_values(row):
    return [[v // 256 % 640, v // 256 // 640, v % 256] for v in row["v"]]


def instrument(browser, url, revision, part, files):
    """Keep every vertex, sole, pivot and grip. Edit only the response in this page."""
    page = browser.new_page(viewport={"width": 640, "height": 360})

    def omit(route):
        response = route.fetch()
        name = response.url.split("?")[0].split("/")[-1]
        digest = sha(response.body())
        assert files.setdefault(name, digest) == digest
        src = response.text()
        if name == "world-renderer.js":
            trace = "const matrices=poseMatrices(rival,now,rig,heightAt);"
            shadow = "faces.push({points, color:shadowColor,"
            assert src.count(trace) == 2 and src.count(shadow) == 1
            src = src.replace(trace, trace + "window.joints=matrices.map(m=>Array.from(m));")
            src = src.replace(shadow, "window.bootFaces++; if(!window.skipShadows) " + shadow)
        else:
            expr, untouched = "base.faces.concat(faces)", "if (!item) return part;"
            assert name == "loadout-model.js" and src.count(expr) == src.count(untouched) == 1
            if part == "body":
                src = src.replace(expr, "item === prop ? base.faces : " + expr)
            elif part == "gear":
                src = src.replace(untouched, "if (item !== prop) return {...part,mesh:{...part.mesh,faces:[]}};")
                src = src.replace(expr, "faces")
        route.fulfill(response=response, body=src)

    page.route("**/world-renderer.js*", omit)
    page.route("**/loadout-model.js*", omit)
    page.goto(url.rstrip("/") + "/health")
    assert page.evaluate(OPEN.replace("gyumri", WORLD)) == revision
    return page


def capture(page, data, part):
    page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=640, height=360, smooth=False))
    rows = {}
    for key, pose in data["poses"].items():
        [rival] = pose["actors"]
        assert rival["id"] == pose["target"] and rival["activeSlot"] == 19
        mask = page.evaluate("q=>stepSample(q)", pose)
        entry = dict(raw=mask)
        for mode in ("webgl", "canvas"):
            entry[mode] = page.evaluate(CAPTURE, dict(q=pose, webgl=mode == "webgl",
                                                      isolate=part == "full", active=key in data["edge"]))
        entry["webgl"]["alpha"] = alpha_values(mask)
        rows[key] = entry
    page.close()
    return rows


def compare(data, pristine, tests):
    """Check raw Rivetline alpha, natural RGB and Prismline's independent software capture."""
    main = frozen("rivetline-sight.json", "samples")["640-off"]
    edges = frozen("rivetline-edges.json", "samples")["640-off"]
    _, archive = reference()
    rows = {}
    for key, pose in data["poses"].items():
        control, prior, active = key in data["controls"], key in data["prior"], key in data["edge"]
        ref = (main if prior else edges)[key]["after"]
        mask = pristine[key]["raw"]
        assert mask == tests["full"][key]["raw"]
        assert packed(mask["v"]) == ref["bodyHash"] and mask["c"] == ref["unobstructed"]
        assert mask["alpha"] == ref["alpha"] and mask["box"] == ref["box"]
        assert packed(mask["rgb"]) == ref["colourDeltaHash"] and not ref["offBody"]
        assert len(mask["v"]) == len(mask["rgb"]) == ref["body"] == ref["onBody"]
        assert mask["rgb"] == rgb_values(pristine[key]["webgl"]["rgb"])

        matrices = tests["full"][key]["webgl"]["joints"]
        assert matrices and all(len(m) == 16 for m in matrices)
        row = dict(active=active, control=control, slot=pose["actors"][0]["activeSlot"],
                   jointSha256=sha(json.dumps(matrices, separators=(",", ":")).encode()),
                   alphaSha256=ref["bodyHash"], rgbDeltaSha256=ref["colourDeltaHash"])
        for mode in ("webgl", "canvas"):
            gpu = mode == "webgl"
            fields = ("rgb", "alpha") if gpu else ("rgb", "rays")
            detail = {}
            for part, capture_set in tests.items():
                result = capture_set[key][mode]
                assert result["joints"] == matrices and result["lightFaces"] == 108
                detail[part] = {k: result[k] for k in fields}
            full = tests["full"][key][mode]
            for field in fields:
                assert full[field] == pristine[key][mode][field]
            assert full["bootFaces"] == 12 and not full["shadow"] and not full["shadowUnlit"]
            assert [x[:2] for x in full["plain"]] == [x[:2] for x in full["rgb"]]
            detail.update(plain=full["plain"], lightPixels=full["lightPixels"],
                          shadowPixels=len(full["shadow"]), shadowPixelsUnlit=len(full["shadowUnlit"]))
            values = rgb_values(full["rgb"])
            if not gpu or not prior:
                signed = (archive["prior"][key] if prior else
                          archive[mode + "640"]["active" if active else "unheld"][key])
                assert len(values) == signed["pixels"] and packed(values) == signed["rgb"]
                assert packed([x // 256 for x in values]) == signed["support"]
                if not gpu:
                    assert full["rays"] == signed["rays"]
            if not control:
                assert detail["gear"] == detail["full"] and not detail["body"]["rgb"]
                if gpu:
                    assert not detail["body"]["alpha"] and len(values) == (3 if key.startswith("south/") else 1)
                else:
                    assert not values and not any(full["rays"]) and not any(detail["body"]["rays"])
            else:
                assert [a[:2] for a in full["rgb"]] == [a[:2] for a in detail["body"]["rgb"]]
                if gpu:
                    assert full["alpha"] == detail["body"]["alpha"]
                else:
                    assert detail["full"] == detail["body"]
            row[mode] = detail
        rows[key] = row
    return rows


def receipt(data, rows):
    blocked = data["prior"] + data["edge"]
    assert len(blocked) == 11 and len(data["controls"]) == 2 and len(rows) == 13
    assert sorted(len(rows[k]["canvas"]["full"]["rgb"]) for k in data["controls"]) == [24, 34]
    assert sorted(len(rows[k]["webgl"]["full"]["rgb"]) for k in data["controls"]) == [31, 36]
    assert all(not data["labels"][k].get("pulse") for k in blocked)
    gear = [rows[k]["webgl"]["full"] for k in blocked]
    light = {}
    for k in blocked:
        result = rows[k]["webgl"]
        if result["plain"] != result["full"]["rgb"]:
            light[k] = [max(x % 256 for x in rgb_values(a)) for a in (result["plain"], result["full"]["rgb"])]
    assert len(light) == 2 and all(k.endswith("/a3/aim/110") and v == [16, 6] for k, v in light.items())
    return dict(blocked=len(blocked), gearOnly=len(gear), blockedWebGLPixels=sum(len(v["alpha"]) for v in gear),
                blockedBodyPixels=0, blockedCanvasPixels=0, blockedPeaksUnlitLit=light,
                bootFacesPerPose=12, shadowPixels=0, rivetFaces=108, maskRepeats=2,
                unchangedJointPoses=len(rows), matchedRivetlineMasks=len(rows), matchedPrismlineCanvas=len(rows),
                matchedPrismlineWebGL=len(rows)-len(data["prior"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("poses", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    url = args.url
    data = load(args.poses)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, revision = open_game(browser, url)
        assert revision == data["revision"]
        calibration = page.evaluate(CALIBRATE)
        assert calibration["samples"] == calibration["probeSamples"] == len(calibration["points"]) == 4
        assert not calibration["error"] and all(count == 1 for _, _, count in calibration["points"])
        pristine = capture(page, data, None)
        page, rev = open_game(browser, url)
        assert rev == revision
        repeat = capture(page, data, None)
        assert repeat == pristine
        files = {}
        tests = {part: capture(instrument(browser, url, revision, part, files), data, part)
                 for part in ("full", "body", "gear")}

    rows = compare(data, pristine, tests)
    summary = receipt(data, rows)
    report = dict(revision=revision, posesSha256=sha(args.poses.read_bytes()), sources=files,
                  calibration=calibration, resolution=[640, 360], summary=summary,
                  schema=dict(
                      frame="C4 active. Prior ten and two positives unheld. Opponent equipped in every pristine frame.",
                      alpha="WebGL [x,y,alpha] over static depth. No effects or shadows in the raw mask.",
                      rgb="[x,y,R0,G0,B0,R1,G1,B1] without and with rival. Render complete frames with lights.",
                      plain="Same RGB comparison with only survey lights removed. Shadow checks use both conditions.",
                      rays="Canvas left, centre, right counts where the rival wins a depth sample.",
                      parts="Full actor, body including vest, or handheld prop alone. Same pose. Can overlap.",
                      calibration="Upper-left XY origin. Sweep 1/16-pixel bands. Points contain x, y and sample count."),
                  rows=rows)
    root = args.work / "sealed"
    root.mkdir(parents=True, exist_ok=True)
    (root / "glint-sight.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
