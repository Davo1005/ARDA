"""Compare actual occupied-room damage and remote avatar visibility in Rain Gardens.

The pose ledger supplies exact player positions plus the observed animation.
Use the same ledger and display settings for the matching publication.
"""
import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from afterrain_visibility import SIZES, isolate
from highbeam_visibility import archived
from lampline_check import OPEN, load, probe_path
from rainfold_visibility import write

MODES = ("webgl-360", "webgl-800", "canvas-360", "canvas-800")

# In the existing raw alpha test retain all other players' depth, then clear
# only colour before drawing C6. Skip the extra depth-free reference render.
ALPHA = """window.countTarget=q=>{
  const {camera,actors,timeMs}=q,target=actors.find(a=>a.id===q.target);
  const draw=rig.draw;let calls=0;
  try{
    rig.draw=function(observer,roster,now,heightAt){
      if(!roster.some(a=>a.id===target.id))throw Error('C6 culled');
      calls++;
      draw.call(this,observer,roster.filter(a=>a.id!==target.id),now,heightAt);
      gl.clear(gl.COLOR_BUFFER_BIT);
      draw.call(this,observer,[target],now,heightAt);
      return [];
    };
    ctx.clearRect(0,0,width,height);r.lastView=null;r.environmentDetail=1;
    if(!r.draw(ctx,camera,actors,camera.yaw,timeMs,baseFocal,boardingEyeHeight(camera),[],view.floorAt.heightAt)
      ||calls!==1||gl.getError())throw Error('Depth test failed');
    const p=ctx.getImageData(0,0,width,height).data;
    let count=0;for(let i=3;i<p.length;i+=4)count+=p[i]!==0;
    return count;
  } finally {rig.draw=draw}
};
window.stepPhoto"""

# Keep the centre and both side rays separate until the final screen pixel count.
SAMPLE = """gpu=>{
  if(!gpu)view.depot=null;
  window.opponent=q=>{
    let depth;
    const draw=(actors)=>{
      view.movement.reset();
      view.render(q.camera,actors,q.camera.yaw,q.timeMs,false);
      return view.software;
    };
    if(!gpu)depth=draw(q.actors.filter(a=>a.id!==q.target)).depth.slice();
    function count(bare){
      window.omitProp=bare?q.target:null;
      if(gpu)return countTarget(q);
      const sw=draw(q.actors),f=sw.focus;
      const ids=new Set();
      for(let i=0;i<depth.length;i++)if(sw.depth[i]>depth[i]){
        if(i<f.first)ids.add(i);
        else{
          const at=i-f.first;
          ids.add((f.top+Math.floor(at/f.stride))*sw.w+f.left+at%f.width);
        }
      }
      return ids.size;
    }
    const body=count(true),full=count(false);
    if(body>full)throw Error('C6 lost geometry');
    return [body,full];
  };
}"""


def setup(browser, url, width, gpu, revision):
    page = browser.new_page(viewport={"width": width, "height": SIZES[width]})
    page.route("**/world-renderer.js*", isolate)
    page.goto(url.rstrip("/") + "/health")
    assert page.evaluate(OPEN.replace("gyumri", "rain-gardens")) == revision
    src = probe_path().read_text("utf-8-sig").replace("window.stepPhoto", ALPHA)
    page.evaluate(src, dict(width=width, height=SIZES[width], smooth=False))
    page.evaluate(SAMPLE, gpu)
    return page


def measure(page, selected):
    readings = {}
    keys = list(selected)
    for first in range(0, len(keys), 12):
        batch = keys[first:first + 12]
        result = page.evaluate("qs=>qs.map(q=>opponent(q))", [selected[k] for k in batch])
        readings.update(zip(batch, result, strict=True))
    return readings


def capture(url, data, work, mode):
    renderer, size = mode.split("-")
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = setup(browser, url, int(size), renderer == "webgl", data["revision"])
        keys = {k: q for k, q in data["poses"].items() if k.split("/")[3]=="101"}
        assert len(keys) == 368
        rows = measure(page, keys)
        write(work / (mode + ".json"), dict(revision=data["revision"], rows=rows))
        print(mode, len(rows), "ready", flush=True)


def with_presentation(q):
    assert q["presented"]["id"] == q["target"] == "c6"
    return {**q, "actors": [q["presented"] if a["id"] == q["target"] else a for a in q["actors"]]}


def additional(url, data, work, mode):
    renderer, size = mode.split("-")
    labels = data["labels"]
    secondary = {}
    for k, q in data["poses"].items():
        a = labels[k]
        if a["aim"] == 101:
            if a["mode"] == "both":
                secondary[k] = with_presentation(q)
        elif a["tick"] == 11 or (a["pulse"] and not labels[k.rsplit("/", 1)[0] + "/" + str(a["tick"] - 1)]["pulse"]):
            secondary[k] = q
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = setup(browser, url, int(size), renderer == "webgl", data["revision"])
        readings = measure(page, secondary)
        write(work / ("extra-" + mode + ".json"), dict(revision=data["revision"], rows=readings))
        print(mode, len(readings), "extra", flush=True)


def onsets(url, data, work, mode):
    """Measure every tick up to first visibility on the other nine both-moving headings."""
    renderer, size = mode.split("-")
    secondary = load(work / ("extra-" + mode + ".json"))["rows"]
    selected = {k.rsplit("/", 1)[0] for k, label in data["labels"].items()
                if label["mode"] == "both" and label["aim"] != 101}
    assert len(selected) == 72
    rows = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = setup(browser, url, int(size), renderer == "webgl", data["revision"])
        # Keep the same body mask function. Omit the second, equipped pass.
        page.evaluate(SAMPLE.replace("full=count(false)", "full=body"), renderer == "webgl")
        for tick in range(23):
            if not selected:
                break
            targets = [f"{base}/{tick}" for base in sorted(selected)]
            readings = measure(page, {k: data["poses"][k] for k in targets if k not in secondary})
            for key in targets:
                body = (secondary[key] if key in secondary else readings[key])[0]
                rows[key] = body
                if body:
                    selected.remove(key.rsplit("/", 1)[0])
    assert not selected
    write(work / ("onset-" + mode + ".json"), dict(revision=data["revision"], rows=rows))
    print(mode, len(rows), "other headings to first body", flush=True)


COLOUR = """({q,gpu})=>{
  const w=view.canvas, r=view.depot;
  if(!gpu)view.depot=null;
  const draw=(show,boots)=>{
    window.suppressBoot=boots?null:q.target;
    r.lastView=null;view.movement.reset();
    const actors=show?q.actors:q.actors.filter(a=>a.id!==q.target);
    view.render(q.camera,actors,q.camera.yaw,q.timeMs,false);
    const surface=document.createElement('canvas');surface.width=w.width;surface.height=w.height;
    const ctx=surface.getContext('2d',{willReadFrequently:true});
    ctx.drawImage(w,0,0);return ctx.getImageData(0,0,w.width,w.height).data;
  };
  function diff(a,b){
    let n=0;
    for(let i=0;i<a.length;i+=4)n+=a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2];
    return n;
  }
  try{
    const empty=draw(false,false),noBoot=draw(true,false),full=draw(true,true);
    return [diff(empty,noBoot),diff(noBoot,full),diff(empty,full)];
  }finally{
    view.depot=r;window.suppressBoot=null;
  }
}"""


def shadow_probe(route):
    response = route.fetch()
    src = response.text()
    phrase = "if(joint.sole && heightAt)appendBootShadow("
    assert src.count(phrase) == 2
    route.fulfill(response=response, body=src.replace(phrase,
                  "if(joint.sole && heightAt && rival.id!==window.suppressBoot)appendBootShadow("))


def verify_colour(url, data, work, mode):
    renderer, size = mode.split("-")
    width, height = int(size), SIZES[int(size)]
    rows = load(work / (mode + ".json"))["rows"]
    keys = set()
    for prefix in sorted({k.rsplit("/",1)[0] for k in rows}):
        first = next(i for i in range(23) if rows[f"{prefix}/{i}"][0])
        keys.update(f"{prefix}/{i}" for i in {first - 1, first, 11})
    coloured = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.route("**/world-renderer.js*", shadow_probe)
        page.goto(url.rstrip("/") + "/health")
        assert page.evaluate(OPEN.replace("gyumri","rain-gardens")) == data["revision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=False))
        for key in sorted(keys):
            coloured[key] = page.evaluate(COLOUR, dict(q=data["poses"][key],gpu=renderer=="webgl"))
    write(work / ("colour-" + mode + ".json"), dict(revision=data["revision"], rows=coloured))
    print(mode, len(coloured), "colour controls", flush=True)


def parallel(action, url, data, work):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(action, url, data, work, mode)
                for mode in ("webgl-800", "canvas-360", "webgl-360", "canvas-800")]
        for job in jobs:
            job.result()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def first_signal(keys, rows):
    return next((i for i, k in enumerate(keys) if rows[k][0]), None)


def read(work, name, revision):
    ledger = load(work / (name + ".json"))
    assert ledger["revision"] == revision
    return ledger["rows"]


def seal(feed, work, compare=None):
    data = load(feed)
    poses, labels = data["poses"], data["labels"]
    revision = data["revision"]
    assert len(poses) == 3680 and poses.keys() == labels.keys()
    for key, q in poses.items():
        label = labels[key]
        assert q["target"] == "c6" and q["camera"]["id"] == "a7" and len(q["actors"]) == 15
        assert label["pulse"] == (label["victim"] == "c6")
        target = next(a for a in q["actors"] if a["id"] == "c6")
        assert target["modelId"] == q["camera"]["modelId"] == label["model"]
        assert target["walkPhase"] == q["presented"]["walkPhase"]
        assert target["walkAmount"] == q["presented"]["walkAmount"]
        assert target["activeSlot"] == 19 and label["offsetMm"] == (label["tick"] - 11)*50
    groups = sorted({k.rsplit("/", 1)[0] for k in poses})
    assert len(groups) == 160
    observations, results = {}, {}
    for mode in MODES:
        full = read(work, mode, revision)
        extra = read(work, "extra-" + mode, revision)
        colour = read(work, "colour-" + mode, revision)
        onset = read(work, "onset-" + mode, revision)
        filtered = {k: row for k, row in extra.items() if labels[k]["aim"] == 101}
        direct = {**full, **{k: row for k, row in extra.items() if k not in filtered}}
        assert len(full) == 368 and len(filtered) == 184 and len(colour) >= 32
        assert all(bool(v[0]) == bool(full[k][1]) for k,v in colour.items())
        first, centre = {}, {}
        for group in groups:
            keys = [f"{group}/{i}" for i in range(23)]
            origin = keys[11]
            hit = next(i for i, key in enumerate(keys) if labels[key]["pulse"])
            info = labels[origin]
            detail = dict(hit=hit, hitBody=direct[keys[hit]][0], originBody=direct[origin][0])
            if info["aim"] == 101:
                detail.update(body=first_signal(keys, full),
                              equipped=next(i for i,k in enumerate(keys) if full[k][1]))
                if info["mode"] == "both":
                    detail.update(presented=first_signal(keys, filtered))
            elif info["mode"] == "both":
                tick = next(i for i,k in enumerate(keys) if onset.get(k))
                assert all(onset[k] == 0 for k in keys[:tick])
                detail["body"] = tick
            if "body" in detail:
                detail["delayTicks"] = detail["body"] - hit
            first[group] = detail
        for model in ("wayfinder", "fitter"):
            tracks = [d for k,d in first.items() if k.startswith(model + "/") and "/both/" in k]
            assert len(tracks) == 40
            centre[model] = dict(
                originsWithBody=sum(d["originBody"] > 0 for d in tracks),
                firstHitsWithBody=sum(d["hitBody"] > 0 for d in tracks),
                firstBody={str(i):sum(d["body"]==i for d in tracks) for i in sorted({d["body"] for d in tracks})},
                firstHit={str(i):sum(d["hit"]==i for d in tracks) for i in sorted({d["hit"] for d in tracks})})
        results[mode] = dict(first=first, bothMoving=centre, pairs=len(full)+len(extra),
                             colourChecks=len(colour),
                             additionalBodyPasses=sum(k not in direct for k in onset),
                             shadowOnly={k:row[2] for k,row in colour.items() if not row[0] and row[2]},
                             changedWithProp=sum(a != b for a,b in [*full.values(),*extra.values()]),
                             gearOnly=sum(not a and b>0 for a,b in [*full.values(),*extra.values()]))
        observations[mode] = dict(exact=direct, presented=filtered, bodyToOnset=onset, colour=colour)
    root = work / "sealed"
    root.mkdir(parents=True, exist_ok=True)
    report = dict(revision=revision, nativeSha256=digest(feed.read_bytes()), modes=results,
                  method=[
                      "At 60 Hz tick 11 is the original line. Both players or A7 alone step right at 3 m/s. "
                      "Each hit comes from its own accepted shot. Postures are A7 then C6.",
                      "All ten aim indices use every tick through first body visibility while both players move. "
                      "For A7 alone only index 101 is continuous. Other solo indices check first hit and tick 11.",
                      "Exact positions use observed gait. For both-moving 101 also replay the C6 position presented "
                      "by RivalMotion, fed every third tick. No new native shot is inferred from the rendered lag.",
                      "Frames are unheld at 360×204 and 800×450. Canvas resolves the latter at 640×360. "
                      "Count distinct XY pixels winning WebGL alpha coverage or Canvas depth before shadows. "
                      "Omit only C6's carried item, preserving rig transforms, hands and vest.",
                      "Exact and presented samples store [body, equipped]. The extra onset traces retain body counts. "
                      "Colour controls at tick 11, first body and the preceding tick store changed RGB pixel counts "
                      "with C6 shadows omitted, from those shadows, and for the complete target respectively."
                  ],
                  samples=archived(root, "sunshower-samples.json.gz", observations))
    if compare:
        baseline = load(compare / "sunshower-sight.json")
        expected = baseline["samples"]
        assert digest((compare / expected["file"]).read_bytes()) == expected["sha256"]
        report["comparison"] = dict(baseline=baseline["revision"],
                                    summaryMatches=baseline["modes"] == results,
                                    samplesMatch=expected["sha256"] == report["samples"]["sha256"])
    write(root / "sunshower-sight.json", report)
    print({mode: summary["bothMoving"] for mode,summary in results.items()})
    if compare:
        print(report["comparison"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("poses", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--compare", type=Path, help="Reference release's sealed motion directory")
    args = parser.parse_args()
    data = load(args.poses)
    for action in (capture, additional, onsets, verify_colour):
        parallel(action, args.url, data, args.work)
    seal(args.poses, args.work, args.compare)


if __name__ == "__main__":
    main()
