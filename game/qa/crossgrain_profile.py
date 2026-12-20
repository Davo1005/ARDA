"""Measure moving Opal software work in a local Chromium page.

Run from the repository root with Prismline and Crossgrain loopback URLs.
Use the archived eight poses from prismline_timings. The only source changes
are private copies served to this browser session. No publication is edited.
Run the uninstrumented comparison separately to assess frame times.
"""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean, median

from prismline_visibility import controls, sync_playwright
from rivetline_edges import OPEN, WORLD

KEYS = json.loads((Path(__file__).resolve().parents[1] /
                   "verification/arda-worlds/prismline/canvas.json").read_bytes())["keys"]
SIZES = ((640, 360), (360, 204))
STAGES = ("setup", "project", "edges", "centreDepth", "allDepth", "full")


def once(source, key, replacement):
    if source.count(key) != 1:
        raise ValueError("Profile anchor changed: " + key)
    return source.replace(key, replacement)


def instrument(source):
    # Keep the original prototype intact as the control. All three methods
    # below retain access to the published module's private helpers.
    body = source[source.index("  polygon(points,color,opacity=1,material=null)"):]
    if body.strip().splitlines()[-1] != "}":
        raise ValueError("Unexpected renderer module tail")
    draw = "  draw(ctx,player,players,yaw,now,focal,eye,effectFaces=[],heightAt) {"
    timing = once(body, draw, draw+"\n    this.start=performance.now();")
    timing = once(timing, "this.resolveFocus();", """
    this.preResolve=performance.now();
    this.resolveFocus();
    this.end=performance.now();""")
    timing = once(timing, "const near=.06;", "if(this.setupOnly)return;\n    const near=.06;")
    timing = once(timing, "if(xmax<=0||xmin>=this.w)return;", """
    if(this.projectOnly){this.sink=screen;return;}
    if(xmax<=0||xmin>=this.w)return;""")
    timing = once(timing, "if(right<=left)continue;", "if(right<=left || this.edgesOnly)continue;")
    timing = once(timing, "const extra=y>=", "const extra=!this.single && y>=")
    timing = once(timing, "const {tile,finish,normal,reflection}=material;", """
    if(this.flat){
      for(let x=begin,i=base+x;x<end;x++,i++,depth+=dd){
        if(depth<=this.depth[i])continue;
        this.depth[i]=depth;
        this.pixels[i]=color;
      }
      return;
    }
    const {tile,finish,normal,reflection}=material;""")
    counted = once(body, "const near=.06;", "this.work.calls++;const near=.06;")
    counted = once(counted, "const screen=", """
    this.work.polygons++;this.work.vertices+=points.length;
    const screen=""")
    counted = once(counted, "if(right<=left)continue;", "if(right<=left)continue;this.work.rows++;")
    counted = once(counted, "if(begin>=stop)continue;", """
        if(begin>=stop)continue;
        const bucket=sample===0?this.work.centre:this.work.sides;
        bucket.spans++;
        bucket.rays+=stop-begin;
        if(material)bucket.textureRays+=stop-begin;""")
    counted = once(counted, "if(depth<=this.depth[idx])continue;", """
          if(depth<=this.depth[idx])continue;
          if(opacity===1)bucket.solidWrites++;else bucket.blends++;""")
    counted = once(counted, "const {tile,finish,normal,reflection}=material;", """
    const bucket=shift===0?this.work.centre:this.work.sides;
    const {tile,finish,normal,reflection}=material;""")
    counted = once(counted, "let sheen=0;", "bucket.shadedGroups++;let sheen=0;")
    counted = once(counted, "if(depth<=this.depth[index])continue;", """
        if(depth<=this.depth[index])continue;
        bucket.textureWrites++;""")
    counted = once(counted, "if(!total)continue;", "if(!total)continue;this.work.resolved++;")
    counted = once(counted, "this.staticDepth.set(this.depth);", """
      this.work.staticPolygons=this.work.polygons;this.work.staticCalls=this.work.calls;
      this.staticDepth.set(this.depth);""")
    return (source + "\nwindow.diagnosticClock=class extends SoftwareWorld {\n" + timing +
            "\nwindow.diagnosticCounter=class extends SoftwareWorld {\n" + counted)


def open_profile(browser, url):
    page = browser.new_page(viewport={"width": 640, "height": 360})
    response = page.request.get(url + "/world-renderer.js")
    assert response.ok
    module = instrument(response.body().decode("utf8"))
    page.route("**/world-renderer.js", lambda route: route.fulfill(
        status=200, content_type="text/javascript", body=module))
    page.goto(url + "/health")
    revision = page.evaluate(OPEN.replace("gyumri", WORLD))
    original = response.body()
    return page, dict(revision=revision, renderer=hashlib.sha256(original).hexdigest(),
                      reuse=b"const screen=this.projected;" in original and b"const points=this.triangle," in original)


def summarize(raw):
    # Each cutoff is a full replay on the same poses. Pair the cutoffs per
    # pose before summarizing. Keep negative estimates if measurement is noisy.
    means = {}
    for name in STAGES:
        groups = list(zip(*(run[name] for run in raw), strict=True))
        means[name] = [median(frame[0] for frame in group) for group in groups]
    increments = {}
    for step, prev, key in zip(STAGES[1:], STAGES[:-1], (
            "polygonProjection", "scanEdges", "centreDepth", "extraDepth", "materialShading"), strict=True):
        increments[key] = round(mean(means[step]) - mean(means[prev]), 3)
    resolve = [frame[1] for run in raw for frame in run["full"]]
    parked = [frame for run in raw for frame in run["parked"]]
    return dict(cumulativeMs={k: round(mean(v), 3) for k, v in means.items()},
                estimatedDifferencesMs=increments, resolveMs=round(mean(resolve), 4),
                parkedDrawMedianMs=round(median(f[0] for f in parked), 3),
                parkedResolveMs=round(mean(f[1] for f in parked), 4), rounds=raw)


def compare(browser, builds, poses, size, rounds):
    pages, reports = {}, {}
    setup = Path(__file__).with_suffix(".js").read_text("utf8")
    width, height = size
    for key, url in builds.items():
        page, build = open_profile(browser, url)
        page.bring_to_front()
        detail = page.evaluate(setup, dict(width=width, height=height, poses=poses, stages=STAGES))
        pages[key] = page
        reports[key] = dict(**build, **detail)
        print(width, key, detail["movingTotal"], flush=True)
    old, new = reports.values()
    assert not old["reuse"] and new["reuse"] and old["renderer"] != new["renderer"]
    for field in ("revision", "moving", "parked", "focus", "buffers"):
        assert old[field] == new[field], "Different " + field
    times = {k: [] for k in builds}
    for i in range(rounds):
        for key in (list(builds) if i % 2 == 0 else reversed(list(builds))):
            page = pages[key]
            page.bring_to_front()
            times[key].append(page.evaluate("i=>diagnose(i)", i))
    for key, page in pages.items():
        page.close()
        report = reports[key]
        q = report["movingTotal"]
        if not report["reuse"]:
            # Array literals in the old static camera triangle plus map()
            # result and its returned per-vertex arrays, after near clipping.
            report["arrayExpressions"] = dict(cameraTriangles=4*q["staticCalls"],
                                               projectedFaces=q["polygons"] + q["vertices"])
        if rounds:
            report["timing"] = summarize(times[key])
            print(width, key, report["timing"]["estimatedDifferencesMs"], flush=True)
    return dict(width=width, height=height, builds=reports)


def save(data, path):
    # Store the common hashes and work once. Keep every raw timer reading
    # so that estimates can be recomputed without either server.
    for pair in data["sizes"]:
        old, new = pair["builds"].values()
        for key in ("revision", "focus", "buffers", "moving", "movingTotal", "parked"):
            assert old[key] == new[key], key
            pair[key] = old.pop(key)
            new.pop(key)
        assert pair["parked"]["staticCalls"] == 0
        assert all(q["staticCalls"] for q in pair["moving"])
        if data["rounds"]:
            for report in pair["builds"].values():
                raw = report["timing"]["rounds"]
                assert len(raw) == data["rounds"] and all(len(run[k]) == 8 for k in STAGES for run in raw)
                assert report["timing"] == summarize(raw)
    data["method"] = {
        "scope": "Diagnostic millisecond estimates inside SoftwareWorld.draw through resolveFocus. "
                 "Exclude final canvas blits and other ArenaView work. Use a separate uninstrumented "
                 "run for whole-frame performance.",
        "controls": "Replay the eight archived Prismline gameplay views in key order. Each pose resets "
                    "camera movement. Counting and timing use separate copies in the test page. "
                    "Compare their complete renders to the original renderer. Both publications match "
                    "on all geometry counts and raw buffers. Buffers list SHA-256 of depth then colour "
                    "for each key, including side samples. Parked repeats the second key with cached geometry.",
        "counts": "MovingTotal sums one cycle of eight poses. Rows count nonempty scanline intervals. "
                  "Rays count covered samples before depth rejection, including overdraw. Texture groups "
                  "contain up to eight samples and are counted after early rejection. Solid writes exclude "
                  "texture writes. Resolved counts nonuniform pixels that enter the weighted blend. "
                  "Array expressions count the original camera triangle and projected face arrays at "
                  "source level. Engine allocations and garbage collection were not measured.",
        "order": "After validation and warm-up, reverse both build order and stage order every round. "
                 "Each stage starts with its static cache invalidated. Each parked batch follows one "
                 "warm frame. Raw pairs give milliseconds before resolve and during resolve.",
        "cutoffs": "Setup includes culling, camera transforms, rig setup and cache operations. Project adds "
                   "near clipping and screen coordinates. Edges adds scanline boundary intersections. "
                   "CentreDepth writes centre samples with flat colours for textured spans. AllDepth also "
                   "writes the two side samples inside focus. Full enables normal textured shading "
                   "and span rejection. Depth variants must match the original depths they calculate.",
        "estimator": "Cumulative times average the eight per-pose medians over rounds. Differences subtract "
                     "adjacent cutoffs before rounding. ExtraDepth estimates marginal side-span work at flat "
                     "colours. MaterialShading includes texture lookups, lighting and changes to span rejection. "
                     "These estimates include branch, runtime and scheduling effects. ResolveMs averages the "
                     "direct full-pass intervals. Tiny differences can fall below the browser clock resolution."
    }
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    parser.add_argument("--rounds", type=int, default=4)
    args = parser.parse_args()
    assert args.rounds >= 0 and args.rounds % 2 == 0 and len(KEYS) == 8
    args.output.parent.mkdir(exist_ok=True, parents=True)
    frozen = controls()["poses"]
    active = [frozen[k] for k in KEYS]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        builds = dict(before=args.before.rstrip("/"), after=args.after.rstrip("/"))
        data = dict(browser=browser.version, keys=KEYS, parked=KEYS[1], rounds=args.rounds,
                    sizes=[compare(browser, builds, active, size, args.rounds) for size in SIZES])
    save(data, args.output)
