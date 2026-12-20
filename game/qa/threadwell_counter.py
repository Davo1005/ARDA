"""Isolated Coil Market experiment. Keep only faces that can be seen from outside the shutter."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

from gatefoil_views import ART, CANVAS, LOAD, OPEN, VIEWS, WORLD, cameras
from gatefoil_checks_rays import COIL, capture, replay, source
from gatefoil_screen import TIME, LOAD_800, paired, write


def boxes(package):
    root = package.resolve() / "wwwroot/assets"
    layout = json.loads((root / "maps/tokyo.json").read_bytes())
    counter = next(b for b in layout["blocks"] if b["id"] == "lantern-court-counter")
    path = root / "worlds/tokyo/shutterfin.js"
    assert "const gap=.31,w=counter.w-gap" in path.read_text(encoding="utf8")
    code = f"import {{serviceRail}} from '{path.as_uri()}';" + f"console.log(JSON.stringify(serviceRail({json.dumps(counter)})));"
    m = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", code]))
    found = []
    for i, face in enumerate(m["faces"]):
        first = face["indices"][0]
        if face["indices"] != [first, first+3, first+2, first+1]:
            continue
        ids = {j for f in m["faces"][i:i+6] for j in f["indices"]}
        if ids != set(range(first, first+8)):
            continue
        v = m["vertices"][first:first+8]
        assert all(len(set(row)) == 2 for row in zip(*v))
        found.append((i, tuple(map(min, zip(*v))), tuple(map(max, zip(*v)))))
    assert len(found) == 21, len(found)
    hidden = {}
    for start, low, high in found:
        for i in range(start, start+6):
            vertices = [m["vertices"][j] for j in m["faces"][i]["indices"]]
            for other, a, b in found:
                if other == start:
                    continue
                # Convexity is sufficient. Each corner must lie strictly inside
                # a single other opaque solid with at least 0.1 mm clearance.
                margin = min(min(x-u, v-x) for point in vertices for x,u,v in zip(point,a,b))
                if margin > .0001:
                    hidden[i] = dict(inside=other, marginMm=round(1000*margin, 4))
                    break
    return dict(source=hashlib.sha256(path.read_bytes()).hexdigest(), gap=0.31, hidden=hidden,
                boxes=len(found), triangles=sum(len(f["indices"])-2 for f in m["faces"]))


def install(context, plan):
    def omit(route):
        response = route.fetch()
        src = response.text()
        assert hashlib.sha256(src.encode()).hexdigest() == plan["source"]
        changes = "const omit=new Set(" + json.dumps(sorted(plan["hidden"])) + ");"
        changes += "m.faces=m.faces.filter((f,i)=>!omit.has(i));"
        assert src.count("return m;") == 1
        route.fulfill(response=response, body=src.replace("return m;", changes+"return m;"))
    context.route("**/worlds/tokyo/shutterfin.js*", omit)


def review(browser, url, plan):
    control, traces = source()
    hits = {k:t["native"] for k,t in traces.items() if t["group"] in ("direct","gapOffset")}
    assert len(hits) == 508 and all(v["target"] == v["recipient"] for v in hits.values())
    slivers = {k:t["native"] for k,t in traces.items() if t["group"] == "counter"}
    assert len(slivers) == 72
    poses = cameras()
    result = {}
    for stage in ("full", "trim"):
        context = browser.new_context()
        if stage == "trim":
            install(context, plan)
        page = context.new_page()
        page.goto(url + "/health")
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD, WORLD)
        assert not replay(context, url, revision, hits, [])
        faces = page.evaluate("()=>view.scene.meshes.find(m=>m.id==='shutterfin-counter').faces.reduce((n,f)=>n+f.indices.length-2,0)")
        assert faces == plan["triangles"] - (2*len(plan["hidden"]) if stage=="trim" else 0)
        photos = {}
        for mode, draw in [("webgl", ART), ("canvas", CANVAS)]:
            shots = page.evaluate(draw, poses)
            photos[mode] = {name:hashlib.sha256(data.encode()).hexdigest() for name,data in shots.items()}
        values = capture(context, dict(rows=slivers, maps={COIL:revision}), url, COIL, "body")
        assert values.keys() == slivers.keys()
        windows = {k:v["visible"] for k,v in values.items() if any(v["visible"])}
        result[stage] = dict(revision=revision, photos=photos, windows=windows)
        print(stage, faces, len(poses), len(windows), flush=True)
        context.close()
    assert result["full"]["revision"] == result["trim"]["revision"]
    assert result["full"]["windows"] == result["trim"]["windows"]
    assert len(result["full"]["windows"]) == 5
    delta = {m:[k for k,x in rows.items() if result["trim"]["photos"][m][k]!=x]
             for m,rows in result["full"]["photos"].items()}
    print("Changed views", delta, flush=True)
    return dict(**plan, revision=revision, hits=len(hits), opaqueContacts=0, counters=len(slivers),
                witnesses=len(poses), differences=delta, runs=result)


def timing(browser, url, plan, reverse):
    pages = {}
    for key in (["trim","full"] if reverse else ["full","trim"]):
        context = browser.new_context()
        if key=="trim":
            install(context, plan)
        page = context.new_page()
        page.goto(url+"/health")
        page.evaluate(OPEN)
        assert page.evaluate(LOAD_800, WORLD) == plan["revision"]
        pages[key] = page
    results = {}
    for tag in ("soba","bench","watch","rim"):
        x,z,yaw = VIEWS[tag]
        args = dict(pose=dict(x=x,y=0,z=z,yaw=yaw),tier=1,zoom=1,swing=False)
        for p in pages.values():
            p.evaluate(TIME, dict(args,first=-8,count=8))
        samples = []
        for i in range(24):
            order = list(pages)[::(-1 if i%2 else 1)]
            block = {k:pages[k].evaluate(TIME, dict(args,first=6*i,count=6)) for k in order}
            samples.append(dict(before=block["full"],after=block["trim"],lead=order[0]))
        results[tag] = dict(summary=paired(samples), samples=samples)
        print(reverse, tag, results[tag]["summary"]["pairedBlockMedianDelta"],flush=True)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",type=Path)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    plan = boxes(args.package)
    print(plan, flush=True)
    assert plan["hidden"] and plan["triangles"]==1654
    with sync_playwright() as pw:
        with pw.chromium.launch(channel="chrome",args=["--mute-audio"]) as browser:
            data = review(browser, args.url.rstrip("/"), plan)
        write(args.output, data)
        for key in ("fullFirst", "trimFirst", "repeatTrim", "repeatFull"):
            with pw.chromium.launch(channel="chrome",args=["--mute-audio"]) as browser:
                data[key] = timing(browser, args.url.rstrip("/"), data, key in ("trimFirst", "repeatTrim"))
            write(args.output, data)
