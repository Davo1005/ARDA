"""Replay the 13 Glint views at seven signed lateral offsets on a published game.

Run 'before' first. Use the same poses for 'after' if comparing a new build.
A positive offset moves the camera right. Aim tracks the native target while
the previously presented remote model remains at its old animation phase.
"""
import argparse
import hashlib
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from glint_visibility import CALIBRATE, instrument, packed
from highbeam_visibility import archived
from lampline_check import load, probe_path
from rainfold_visibility import write
from rivetline_edges import open_game

GLINT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/glint"
OFFSETS = [-300, -150, -50, 0, 50, 150, 300]
SIZES = {360: 204, 640: 360, 1280: 720}
PARTS = ("full", "body", "gear")

# Reuse the exact depth-cleared viewport and original Glint alpha sampler.
RAW = """window.coverage=q=>{
  const {control,mask}=alphaAt(q),v=[];
  const [x,y,w]=control.box;
  for(let i=0;i<mask.length/4;i++){
    const a=mask[4*i+3];
    if(a)v.push([x+i%w,y+Math.floor(i/w),a]);
  }
  return v;
};
window.stepPhoto"""

# Read composited colour on a separate surface. The software renderer stores
# side rays after the main depth plane, first left and then right within each row.
MEASURE = """({webgl,width,height})=>{
  const c=view.canvas,r=view.depot,gl=r.gl;
  if(!webgl)view.depot=null;
  c.style.cssText='width:'+width+'px;height:'+height+'px;display:block';
  const out=document.createElement('canvas');out.width=width;out.height=height;
  const ctx=out.getContext('2d',{willReadFrequently:true});
  ctx.globalCompositeOperation='copy';
  function frame(q,active,show){
    r.lastView=null;view.movement.reset();
    view.render(q.camera,show?q.actors:[],q.camera.yaw,q.timeMs,active,[],[],[],null);
    if(c.width!==width||c.height!==height||gl.getError())throw Error('Raster or GL error');
    ctx.drawImage(c,0,0);return ctx.getImageData(0,0,width,height).data;
  }
  window.profile=({q,active})=>{
    const alpha=webgl?coverage(q):[];
    const empty=frame(q,active,false);
    const depth=webgl?null:view.software.depth.slice();
    const full=frame(q,active,true);
    if(!webgl){
      const sw=view.software,f=sw.focus,ids=new Map();
      if(sw.w!==width||sw.h!==height)throw Error('Unexpected software raster');
      for(let i=0;i<depth.length;i++)if(sw.depth[i]>depth[i]){
        if(i<f.first)ids.set(i,2);
        else{
          const local=i-f.first,x=local%f.stride;
          const px=(f.top+Math.floor(local/f.stride))*width+f.left+x%f.width;
          ids.set(px,(ids.get(px)||0)|(x<f.width?1:4));
        }
      }
      for(const [i,bits] of [...ids].sort((a,b)=>a[0]-b[0]))alpha.push([i%width,Math.floor(i/width),bits]);
    }
    const rgb=[];
    for(let i=0;i<empty.length;i+=4){
      const d=Math.max(Math.abs(empty[i]-full[i]),Math.abs(empty[i+1]-full[i+1]),Math.abs(empty[i+2]-full[i+2]));
      if(d)rgb.push([i/4%width,Math.floor(i/4/width),d]);
    }
    return {alpha,rgb};
  };
}"""


def row(reading, gpu, width):
    alpha, rgb = reading["alpha"], reading["rgb"]
    coverage = [256*(x+width*y)+a for x,y,a in alpha]
    colour = [256*(x+width*y)+v for x,y,v in rgb]
    samples = sum(round(a*4/255) if gpu else a.bit_count() for _,_,a in alpha)
    return dict(pixels=len(alpha), samples=samples, rgb=len(rgb), peak=max((d for _,_,d in rgb), default=0),
                geometry=packed(coverage), colour=packed(colour))


def scan(url, feed, dest, phase, gpu, width):
    name = ("webgl-" if gpu else "canvas-") + str(width)
    dims = dict(width=width, height=SIZES[width], smooth=False)
    data = load(feed)
    labels = data["labels"]
    src = probe_path().read_text("utf-8-sig").replace("window.stepPhoto", RAW)
    keys = list(data["poses"])
    result = {k: {} for k in keys}
    raw = {k: {} for k in keys}
    sources = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        pristine, revision = open_game(browser, url)
        if phase == "before":
            assert revision == data["revision"]
        calibration = pristine.evaluate(CALIBRATE) if gpu else None
        if gpu:
            assert calibration["samples"] == calibration["probeSamples"] == 4
        for part in PARTS:
            page = pristine if part == "full" else instrument(browser, url, revision, part, sources)
            page.set_viewport_size(dict(width=width, height=SIZES[width]))
            page.evaluate(src, dims)
            page.evaluate(MEASURE, dict(webgl=gpu, width=width, height=SIZES[width]))
            for base in range(0, len(keys), 8):
                batch = keys[base:base+8]
                poses = [dict(q=data["poses"][k], active=labels[k]["original"]=="c4-a4-ba/c4/342") for k in batch]
                values = page.evaluate("qs=>qs.map(q=>profile(q))", poses)
                for k, value in zip(batch, values, strict=True):
                    result[k][part] = row(value, gpu, width)
                    raw[k][part] = value
            page.close()
    write(dest / phase / (name + ".json"), dict(revision=revision, calibration=calibration, sources=sources,
                                              posesSha256=hashlib.sha256(feed.read_bytes()).hexdigest(), rows=result))
    write(dest / phase / (name + "-raw.json"), raw)
    print(phase, name, "ready", flush=True)


def replay(url, feed, dest, phase):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(scan, url, feed, dest, phase, gpu, w)
                for w, gpu in ((640, True), (640, False), (360, True), (360, False), (1280, True))]
        for job in jobs:
            job.result()


def shadows(url, feed, dest, phase):
    """Repeat all colour-only frames with just the boot shadow draw disabled."""
    data = load(feed)
    result = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        revision = load(dest / phase / "webgl-640.json")["revision"]
        page = instrument(browser, url, revision, "full", {})
        for name in ("webgl-360", "webgl-640", "webgl-1280", "canvas-360", "canvas-640"):
            bases = load(dest / phase / (name+".json"))
            keys = [k for k, row in bases["rows"].items() if not row["full"]["pixels"] and row["full"]["rgb"]]
            width = int(name.split("-")[1])
            dims = dict(width=width, height=SIZES[width])
            page.set_viewport_size(dims)
            page.evaluate("()=>{window.originalDepot??=view.depot;view.depot=window.originalDepot}")
            page.evaluate(probe_path().read_text("utf-8-sig").replace("window.stepPhoto", RAW), dict(**dims,smooth=False))
            page.evaluate(MEASURE, dict(**dims,webgl=name.startswith("webgl")))
            for key in keys:
                active = data["labels"][key]["original"]=="c4-a4-ba/c4/342"
                samples = page.evaluate("""sample=>[false,true].map(skip=>{
                  window.bootFaces=0;window.skipShadows=skip;
                  const {alpha,rgb}=profile(sample);
                  if(alpha.length||!window.bootFaces)throw Error('Shadow attribution control');
                  return rgb.length;
                })""", dict(q=data["poses"][key], active=active))
                assert samples == [bases["rows"][key]["full"]["rgb"], 0]
                result.setdefault(name,{})[key] = samples
    write(dest / phase / "shadows.json", result)


MODES = ("webgl-360", "webgl-640", "webgl-1280", "canvas-360", "canvas-640")


def check_inputs(feed, geometry):
    poses = load(feed)
    old = load(GLINT / "poses.json")
    assert poses["offsetsMm"] == OFFSETS
    assert poses["poses"].keys() == geometry.keys() == poses["labels"].keys()
    assert len(geometry) == 13 * len(OFFSETS)
    for key, original in old["poses"].items():
        base = original["camera"]
        assert poses["poses"][key+"@0"] == original
        for mm in OFFSETS:
            tag = f"{key}@{mm}"
            pose, label = poses["poses"][tag], poses["labels"][tag]
            cam = pose["camera"]
            assert pose["actors"] == original["actors"] and pose["timeMs"] == original["timeMs"]
            x = base["x"] + math.cos(base["yaw"]) * mm / 1000
            z = base["z"] - math.sin(base["yaw"]) * mm / 1000
            tx, _, tz = label["goal"]
            assert math.hypot(cam["x"]-x, cam["z"]-z) < 1e-9
            assert abs(math.remainder(cam["yaw"]-math.atan2(tx-x, tz-z), math.tau)) < 1e-9
    return poses


def verify_original(old, raw, kind):
    for key, origin in old["rows"].items():
        row = raw[key+"@0"]
        for part in PARTS:
            compare = origin[kind][part]
            assert row[part]["rgb"] == [[x,y,max(abs(r-a),abs(g-b),abs(u-c))]
                                        for x,y,r,g,u,a,b,c in compare["rgb"]]
            if kind == "webgl":
                assert row[part]["alpha"] == compare["alpha"]
            else:
                actual = [sum(bool(v & bit) for _,_,v in row[part]["alpha"]) for bit in (1, 2, 4)]
                assert actual == compare["rays"]


def group(row):
    if row["body"]["pixels"]:
        return "body"
    return "gearOnly" if row["gear"]["pixels"] else "hidden"


def summary(rows, geometry):
    tally, panels = {}, {}
    for key, reading in rows.items():
        record = geometry[key]
        slot = "clear" if record["pulse"] else "blocked"
        panel = "clear" if record["pulse"] else str(record["stop"]["block"])
        state = group(reading)
        for data, label in ((tally,slot),(panels,panel)):
            value = data.setdefault(label, dict(body=0, gearOnly=0, hidden=0))
            value[state] += 1
    return dict(bySight=tally, byPanel=panels)


def compare(baseline, current):
    changed = {}
    for k in current:
        flag = [part for part in PARTS if baseline[k][part]["geometry"] != current[k][part]["geometry"]]
        colour = [part for part in PARTS if baseline[k][part]["colour"] != current[k][part]["colour"]]
        if flag or colour:
            changed[k] = dict(geometry=flag, colour=colour, before=group(baseline[k]), after=group(current[k]))
    return changed


def seal(feed, dest, phase):
    geo_file = feed.with_name("geometry.json")
    geometry = load(geo_file)
    poses = check_inputs(feed, geometry)
    old = load(GLINT / "motion/glint-sight.json")
    files = dest / phase
    root = dest / "sealed"
    root.mkdir(exist_ok=True)
    modes, evidence, samples = {}, {}, {}
    blocked = [k for k, v in geometry.items() if not v["pulse"]]
    projected = [k for k in blocked if not geometry[k]["mesh"]]
    assert len(blocked) == 80
    digest = hashlib.sha256(feed.read_bytes()).hexdigest()
    for name in MODES:
        record = load(files / (name+".json"))
        rows = record["rows"]
        raw = load(files / (name+"-raw.json"))
        assert record["posesSha256"] == digest and rows.keys() == raw.keys() == geometry.keys()
        if phase == "before" and name.endswith("-640"):
            verify_original(old, raw, name.split("-")[0])
        for k, parts in raw.items():
            support = {part: {(x,y) for x,y,_ in parts[part]["alpha"]} for part in PARTS}
            assert support["full"] == support["body"] | support["gear"]
            if geometry[k]["pulse"]:
                assert support["body"] and rows[k]["body"]["rgb"], (name,k)
        detail = summary(rows, geometry)
        detail["projected"] = {k: rows[k]["body"]["pixels"] for k in projected}
        if phase == "after":
            detail["changed"] = compare(load(dest / "before" / (name+".json"))["rows"], rows)
        modes[name] = detail
        samples[name] = raw
        evidence[name] = record
        print(name, detail["bySight"], len(detail.get("changed", {})))
    assert len({m["revision"] for m in evidence.values()}) == 1
    meta = dict(revision=record["revision"], posesSha256=digest,
                geometrySha256=hashlib.sha256(geo_file.read_bytes()).hexdigest(),
                shots=len(geometry), blocked=len(blocked), offsetsMm=OFFSETS,
                components=PARTS, measurements=len(MODES)*len(geometry)*len(PARTS),
                renderers=modes, colourOnly=load(files / "shadows.json"),
                method=[
                    "Strafe the camera to its right for positive distances. Track the original native torso. "
                    "Keep the rendered animation still. Only C4 has the local held overlay.",
                    "Separate the remote avatar, including hands and vest, from slot 19 equipment. "
                    "Body counts include any visible avatar part. Neither count establishes a damaging shot.",
                    "WebGL alpha is multisample coverage over static depth. Software bits 1, 2 and 4 mark "
                    "the left, centre and right depth samples within one pixel. Compare the complete optical footprint.",
                    "Sparse XY arrays use a top-left origin. RGB is the largest absolute channel change "
                    "between complete frames without and with the rival. Boot shadows are tested separately.",
                    "Pulse is the native result. Projected lists body pixels where an opaque triangle missed "
                    "a blocked centre ray. Use the geometry report for projected survey lights.",
                ])
    prefix = "scallop-" if phase == "before" else "scallop-after-"
    meta["records"] = archived(root, prefix+"records.json.gz", evidence)
    meta["sparse"] = archived(root, prefix+"pixels.json.gz", samples)
    write(root / (prefix+"sight.json"), meta)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before","after"))
    parser.add_argument("url")
    parser.add_argument("native", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    feed = args.native / "poses.json"
    replay(args.url, feed, args.work, args.phase)
    shadows(args.url, feed, args.work, args.phase)
    seal(feed, args.work, args.phase)


if __name__ == "__main__":
    main()
