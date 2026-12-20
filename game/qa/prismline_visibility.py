"""Compare the Opal single-tick gaps using Rivetline's frozen poses.

The camera and GAIT presentation are identical across both publications.
The full game renderer supplies pixels, including all depth-tested light effects.
"""
import argparse
import gzip
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from highbeam_visibility import archived
from lampline_check import load, write
from rivetline_edges import open_game

REFERENCE = Path(__file__).resolve().parents[1] / "verification/arda-worlds/rivetline/motion"
MODES = {
    "canvas640": (640, 360, False, False),
    "webgl640": (640, 360, True, False),
    "canvas360": (360, 204, False, False),
    "webgl360": (360, 204, True, False),
    "webgl360smooth": (360, 204, True, True),
}


def frozen(report, field):
    ref = load(REFERENCE / report)[field]
    data = (REFERENCE / ref["file"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == ref["sha256"]
    return json.loads(gzip.decompress(data))


def controls():
    data = frozen("rivetline-edges.json", "poses")
    assert len(data["poses"]) == 812 and len(data["labels"]) == 602
    return data


PREPARE = """({width,height,gpu,smooth})=>{
  const c=view.canvas, renderer=view.depot, gl=renderer.gl;
  c.style.cssText='width:'+width+'px;height:'+height+'px;display:block';
  const surface=document.createElement('canvas');
  surface.width=width;surface.height=height;
  const reader=surface.getContext('2d',{willReadFrequently:true});
  reader.globalCompositeOperation='copy';
  view.environmentDetail=1;
  view.smoothSmallScreens=smooth;
  view.depot=gpu?renderer:null;
  const scene=view.scene;
  let lit=true,active=false;
  view.scene={...scene,viewFaces(camera,eye,context){
    if(context.active!==active)throw Error('Unexpected play mode');
    const list=scene.viewFaces(camera,eye,context);
    return lit?list:list.filter(f=>f.rivet===undefined);
  }};
  function frame(q,show,lights){
    lit=lights;
    renderer.lastView=null;
    view.movement.reset();
    const actors=show?q.actors:q.actors.filter(a=>a.id!==q.target);
    view.render(q.camera,actors,q.camera.yaw,q.timeMs,active,[],[],[],null);
    if(c.width!==width || c.height!==height || (gpu && gl.getError()))throw Error('Wrong viewport or WebGL failure');
    reader.drawImage(c,0,0);
    return reader.getImageData(0,0,width,height).data;
  }
  const digest=async a=>{
    const h=await crypto.subtle.digest("SHA-256",new Uint32Array(a).buffer);
    return [...new Uint8Array(h)].map(v=>v.toString(16).padStart(2,'0')).join('');
  };
  const delta=(a,b,j)=>Math.max(Math.abs(a[j]-b[j]),Math.abs(a[j+1]-b[j+1]),Math.abs(a[j+2]-b[j+2]));
  window.compareActors=async ({q,held,lights})=>{
    active=held;
    const background=frame(q,false,true);
    const depth=gpu?null:view.software.depth.slice();
    const rival=frame(q,true,true);
    const sw=view.software;
    let raw=null, columns=null,focus=null,rays=null;
    if(!gpu){
      const xs=new Set(), f=sw.focus;
      rays=[0,0,0];
      if(f){
        focus=[f.left,f.top,f.width,f.bottom-f.top];
        if(sw.depth.length!==f.first+f.stride*(f.bottom-f.top))throw Error("Focus depth bounds");
      }
      for(let i=0;i<depth.length;i++)if(sw.depth[i]>depth[i]){
        if(f && i>=f.first){
          const local=(i-f.first)%f.stride;
          const side=local<f.width?-1:1;
          rays[1+side]++;
          xs.add(3*(f.left+local%f.width)+side);
        }else{
          rays[1]++;
          xs.add(3*(i%sw.w));
        }
      }
      raw=rays[0]+rays[1]+rays[2];columns=xs.size;
    }
    let plain,base;
    if(lights){
      const z=gpu?null:sw.depth.slice();
      plain=frame(q,true,false);
      if(!gpu&&!sw.depth.every((d,i)=>z[i]===d))throw Error('Survey lights changed the depth buffer');
      base=frame(q,false,false);
    }
    const support=[],values=[];
    let energy=0, peak=0, plainPixels=0, plainEnergy=0, tinted=0;
    for(let i=0;i<background.length;i+=4){
      const d=delta(background,rival,i);
      if(d){
        support.push(i/4);
        values.push(256*(i/4)+d);
        peak=Math.max(peak,d); energy+=d;
      }
      if(lights){
        const b=delta(base,plain,i);
        plainPixels+=b>0;plainEnergy+=b;
        tinted+=b>0 && delta(plain,rival,i)>0;
      }
    }
    return {pixels:support.length, energy, peak, support:await digest(support), rgb:await digest(values),
            ...(gpu?{}:{raw,columns,raster:[sw.w,sw.h],...(focus?{focus,rays}:{})}),
            ...(lights?{plainPixels,plainEnergy,tinted}:{})};
  };
  return {samples:gpu?gl.getParameter(gl.SAMPLES):1};
}"""


def run(url, work, edition, mode, data):
    width, height, gpu, smooth = MODES[mode]
    target = work / edition
    target.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, rev = open_game(browser, url)
        if edition == "before":
            assert rev == load(REFERENCE / "rivetline-edges.json")["builds"]["after"]
        params = page.evaluate(PREPARE, dict(width=width, height=height, gpu=gpu, smooth=smooth))
        rows = {}
        for held in (True, False):
            label = "active" if held else "unheld"
            cache, observations = {}, {}
            for k, q in data["poses"].items():
                edge = k in data["labels"]
                spotlight = edge and k.startswith("c6-a7-") and k.endswith(("/388", "/389", "/390"))
                if width < 640 and not spotlight:
                    continue
                signature = json.dumps(q, sort_keys=True)
                if signature not in cache:
                    result = page.evaluate("q=>compareActors(q)", dict(q=q, held=held, lights=spotlight))
                    cache[signature] = result
                observations[k] = cache[signature]
            rows[label] = observations
            print(mode, label, len(observations), "C6 t389", observations["c6-a7-ab/c6/389"]["pixels"],
                  flush=True)
        write(target / f"{mode}.json", dict(revision=rev, params=params, rows=rows))


def capture(url, work, edition):
    data = controls()
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(run, url, work, edition, mode, data) for mode in MODES]
        for job in jobs:
            job.result()


def prior_controls(url, work, edition, workers=2):
    from waypost_visibility import WAYPOST
    from wildleaf_visibility import local_views, race_views

    controls = frozen("rivetline-sight.json", "inputs")
    reference = frozen("rivetline-sight.json", "samples")["640-off"]
    target = work / edition
    target.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, rev = open_game(browser, url)
        poses, _ = local_views(page, controls)
        for held in (False, True):
            more, _ = race_views(page, controls, {"assignments": controls["parked"]}, held, WAYPOST)
            poses.update(more)
        assert poses.keys() == reference.keys() and len(poses) == 5904
    signatures = {k: json.dumps(q, sort_keys=True) for k, q in poses.items()}
    unique = list(dict.fromkeys(signatures.values()))

    def sweep(part):
        local = {}
        with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
            page, current = open_game(browser, url)
            assert rev == current
            page.evaluate(PREPARE, dict(width=640, height=360, gpu=False, smooth=False))
            for i in range(0, len(part), 12):
                batch = part[i:i+12]
                results = page.evaluate("""async poses=>{
                    const rows=[];
                    for(const q of poses) rows.push(await compareActors({q,held:false,lights:false}));
                    return rows;
                }""", [json.loads(token) for token in batch])
                local.update(zip(batch, results, strict=True))
        print(edition, "prior controls", len(local), "unique poses", flush=True)
        return local

    with ThreadPoolExecutor(workers) as pool:
        jobs = [pool.submit(sweep, unique[i*len(unique)//workers:(i+1)*len(unique)//workers])
                for i in range(workers)]
        memo = {k: v for future in jobs for k, v in future.result().items()}
    records = {k: memo[v] for k, v in signatures.items()}
    write(target / "prior.json", dict(revision=rev, rows=records))


# A lateral shift of the raster sample only. Leave the frustum, actor rig,
# camera, depth test and game coordinates alone. All polygons pass through
# this same software projection, including the foreground screen.
SUBPIXEL = """poses=>{
  const shifts=[0,-.125,.125,-.25,.25,-1/3,1/3],result={};
  const samples=view.depot.gl.getParameter(view.depot.gl.SAMPLES);
  view.canvas.style.cssText='width:640px;height:360px';
  view.depot=null;
  for(const [key,q] of Object.entries(poses)){
    const draw=show=>view.render(q.camera,show?q.actors:[],q.camera.yaw,q.timeMs,false);
    draw(false);
    const sw=view.software;
    if(sw.w!==640 || sw.h!==360)throw Error("Expected the old single-sample renderer");
    const original=sw.polygon;
    const row=[];
    try{
      for(const offset of shifts){
        sw.polygon=function(points,...args){
          const projected=offset?points.map(([x,y,z,...other])=>[x-offset*z/this.f,y,z,...other]):points;
          return original.call(this,projected,...args);
        };
        sw.cameraKey=null;
        draw(false);
        const empty=sw.depth.slice();
        draw(true);
        let visible=0;
        for(let i=0;i<empty.length;i++)visible+=sw.depth[i]>empty[i];
        row.push(visible);
      }
    }finally{
      sw.polygon=original;
      sw.cameraKey=null;
    }
    result[key]=row;
  }
  return {samples,shifts,result};
}"""


def diagnose(url, work):
    cases = {k: q for k, q in controls()["poses"].items() if k.startswith("c6-a7-ab/")
             and k.endswith(("/388", "/389", "/390"))}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, rev = open_game(browser, url)
        observations = page.evaluate(SUBPIXEL, cases)
    assert rev == load(REFERENCE / "rivetline-edges.json")["builds"]["after"]
    at_389 = observations["result"]["c6-a7-ab/c6/389"]
    assert at_389[0] == 0 and all(at_389[i] > 0 for i in (5, 6))
    print("C6 t389 horizontal sample sweep", at_389, flush=True)
    write(work / "diagnosis.json", observations)


def builds(url, work, edition):
    from urllib.request import urlopen

    (work / edition).mkdir(parents=True, exist_ok=True)
    with urlopen(url.rstrip("/") + "/api/arena?world=opal-viaduct") as response:
        rev = json.load(response)["mapRevision"]
    files = {}
    for asset in ("world-renderer.js", "depot-renderer.js", "arena.js", "movement-view.js"):
        with urlopen(url.rstrip("/") + "/" + asset) as response:
            files[asset] = hashlib.sha256(response.read()).hexdigest()
    write(work / edition / "build.json", dict(revision=rev, assets=files))


def compare(a, b, keys, reference):
    """Do not treat a visible shoulder as proof that a centre shot lands."""
    old = {key for key in keys if a[key]["pixels"]}
    new = {key for key in keys if b[key]["pixels"]}
    gpu = {key for key in keys if reference[key]}
    return dict(tested=len(keys), visibleBefore=len(old), visibleAfter=len(new),
                visibleWebGL=len(gpu), new=sorted(new-old), lost=sorted(old-new),
                missedWebGLBefore=sorted(gpu-old), missedWebGLAfter=sorted(gpu-new),
                visibleOnlyCanvasBefore=sorted(old-gpu), visibleOnlyCanvasAfter=sorted(new-gpu),
                fewerPixels=sum(b[k]["pixels"] < a[k]["pixels"] for k in keys),
                morePixels=sum(b[k]["pixels"] > a[k]["pixels"] for k in keys))


def seal(work):
    out = work / "sealed"
    out.mkdir(exist_ok=True, parents=True)
    setup = {b: load(work / b / "build.json") for b in ("before", "after")}
    data, diagnosis = controls(), load(work / "diagnosis.json")
    samples = {}
    for edition, build in setup.items():
        samples[edition] = {}
        for mode in (*MODES, "prior"):
            result = load(work / edition / f"{mode}.json")
            assert result["revision"] == build["revision"]
            samples[edition][mode] = result["rows"]
    a, b = samples.values()
    report = dict(builds=setup, diagnosis=diagnosis, webgl={}, canvas={}, focus={}, issues=[],
                  methods=[
                      "Use Rivetline's signed pose and sample archives. The edge set covers all 135 moving "
                      "gaps plus adjacent ticks and the two mark assignments at C6/A7 tick 390. These are "
                      "602 edge cameras, 138 alternate recipients and 72 staged wall controls at 640 by 360. "
                      "Both camera directions at 388–390 are repeated at 360 by 204.",
                      "Active frames include held equipment. Unheld frames use the same actors, aim and time "
                      "with combat mode off. Pixels count RGB differences after removing just the rival, "
                      "including its shadow. Energy sums the largest channel delta at each pixel. "
                      "Support hashes use changed pixel coordinates and RGB hashes also encode those deltas.",
                      "Raw counts are software depth samples nearer after adding the rival. Columns count "
                      "distinct horizontal sample positions. Rays gives left, centre and right counts, "
                      "including the original centre ray across the full frame. Focus gives left, top, "
                      "width and height of the additional horizontal sampling region. "
                      "For 388–390, disable the lights to measure "
                      "plain contributions and require identical depth arrays. The separate diagnostic "
                      "shifts the original raster samples horizontally by fractions of a pixel, preserving "
                      "camera, world vertices, pose, clipping, light state and perspective. The two outer "
                      "shifts plus the original sample predict the three-column result.",
                      "Replay the 5,904 original contact, held, and crossing controls without equipment. "
                      "Their WebGL reference is the archived on-body RGB signal, excluding boot shadows. "
                      "Canvas comparisons use the full visual contribution. A visible part of a character "
                      "does not establish a clear torso shot."])
    focus = [k for k in data["labels"] if k.startswith("c6-a7-") and k.endswith(("/388", "/389", "/390"))]
    for mode, (_, _, gpu, _) in MODES.items():
        assert a[mode].keys() == b[mode].keys() == {"active", "unheld"}
        for kind in ("active", "unheld"):
            old, new = a[mode][kind], b[mode][kind]
            expected = data["poses"] if mode.endswith("640") else focus
            assert old.keys() == new.keys() == set(expected)
            name = mode + "/" + kind
            if gpu:
                diff = [k for k in old if old[k] != new[k]]
                report["webgl"][name] = dict(tested=len(old), changed=diff)
                if diff:
                    report["issues"].append(name + " WebGL changed")
            else:
                reference = {k: v["pixels"] for k, v in b[mode.replace("canvas", "webgl")][kind].items()}
                clear = [k for k in old if data["labels"].get(k, {}).get("pulse")]
                product = report["canvas"][name] = dict(
                    all=compare(old, new, old.keys(), reference),
                    clear=compare(old, new, clear, reference),
                    focus=new[focus[0]]["focus"],
                    centreChanges=[k for k in old if old[k]["raw"] != new[k]["rays"][1]],
                    depthLost=[k for k in old if old[k]["raw"] and not new[k]["raw"]],
                    depthGained=[k for k in old if new[k]["raw"] and not old[k]["raw"]],
                )
                if product["all"]["lost"] or product["depthLost"]:
                    report["issues"].append(name + " lost visible actors or depth")
                if product["centreChanges"]:
                    report["issues"].append(name + " changed centre depth coverage")
            report["focus"][name] = {k: dict(before=old[k], after=new[k]) for k in focus}
        for edition, runs in samples.items():
            active, unheld = runs[mode]["active"], runs[mode]["unheld"]
            distinct = [k for k in active if active[k]["pixels"] != unheld[k]["pixels"]]
            report.setdefault("heldCountChanges", {}).setdefault(mode, {})[edition] = distinct
            if set(distinct).intersection(focus):
                report["issues"].append(mode + " held display changed critical counts")
    for key, sweep in diagnosis["result"].items():
        before = a["canvas640"]["active"][key]
        after = b["canvas640"]["active"][key]
        if sweep[0] != before["raw"] or [sweep[-2], sweep[0], sweep[-1]] != after["rays"]:
            report["issues"].append("Raster prediction differs at " + key)
    for key in focus:
        for mode in ("canvas640", "canvas360"):
            if key.endswith("/389") and not b[mode]["active"][key]["pixels"]:
                report["issues"].append(mode + " missed the clear shot at " + key)
    refs = frozen("rivetline-sight.json", "samples")["640-off"]
    old, new = a["prior"], b["prior"]
    assert old.keys() == new.keys() == refs.keys() and len(old) == 5904
    vis = {k: r["after"]["onBody"] for k, r in refs.items()}
    report["prior"] = dict(
        all=compare(old, new, old.keys(), vis),
        clear=compare(old, new, [k for k in old if refs[k]["pulse"]], vis),
        centreChanges=[k for k in old if old[k]["raw"] != new[k]["rays"][1]],
        depthLost=[k for k in old if old[k]["raw"] and not new[k]["raw"]],
        depthGained=[k for k in old if new[k]["raw"] and not old[k]["raw"]])
    if report["prior"]["all"]["lost"] or report["prior"]["depthLost"]:
        report["issues"].append("Earlier controls lost visible actors or depth")
    if report["prior"]["centreChanges"]:
        report["issues"].append("Earlier controls changed centre depth coverage")
    report["pairedViews"] = sum(v["tested"] for v in report["webgl"].values()) + sum(
        v["all"]["tested"] for v in report["canvas"].values()) + len(old)
    report["samples"] = archived(out, "prismline-samples.json.gz", samples)
    write(out / "prismline-sight.json", report)
    print(report["pairedViews"], "paired views,", report["issues"])
    assert not report["issues"], report["issues"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("work", type=Path)
    parser.add_argument("--stage", choices=("all", "before", "after", "seal"), default="all")
    parser.add_argument("--workers", type=int, default=2, choices=range(1, 5))
    args = parser.parse_args()
    for edition in ("before", "after"):
        if args.stage not in ("all", edition):
            continue
        url = getattr(args, edition)
        builds(url, args.work, edition)
        if edition == "before":
            diagnose(url, args.work)
        with ThreadPoolExecutor(2) as pool:
            prior = pool.submit(prior_controls, url, args.work, edition, args.workers)
            capture(url, args.work, edition)
            prior.result()
    if args.stage in ("seal", "all"):
        seal(args.work)
