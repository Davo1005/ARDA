"""Replay the same two occupied Rosevault openings and the Salt control on three processes."""
import argparse
import gzip
import hashlib
import json
from contextlib import ExitStack
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright

from frontline_load_check import local_build
from nightferry_frame import PREPARE, b, LOAD, movement, ROSE, SALT
from wickflash_edges import native

# Keep the release's real feedback, weapon movement, camera and peers. Sample the same
# 105 ms instant for each block. Measure animation callbacks without forcing a GPU
# finish. The second pass deliberately forces a read at the end of each draw.
SETUP = PREPARE.split("  const draw=")[0].replace(
    "({q,state,walk,mode})", "async ({q,state,walk,mode,read,count,sweep})"
)
PACE = SETUP + """  const rows=[];
  const tick=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
  const round=n=>Math.round(n*100)/100;
  let start=await tick();
  for(let i=0;i<count;i++){
    const yaw=p.yaw+(sweep ? .0016*Math.sin(i*.24) : 0);
    view.render(p,peers,yaw,t+105,true,[],[],[],null);
    const submitted=performance.now();
    if(read)ctx.getImageData(320,180,1,1);
    const done=performance.now(), next=await tick();
    rows.push([submitted-start,done-submitted,next-start].map(round));
    start=next;
  }
  if(canvas.width!==640 || canvas.height!==360 || !!view.software!==(mode==='canvas'))
    throw Error('Unexpected viewport or rendering mode');
  return rows;
}"""

# Browser-specific stress witness from Nightferry. Keep drawing on the same context
# after repeated reads. Never rely on a particular switch frame or a time threshold.
BURST = PREPARE.split("  const start=")[0] + """  const rows=[];
  for(let i=0;i<105;i++)rows.push(draw(t+105));
  return rows;
}"""


def prepare(package, name, work):
    native(package, name, work)
    room = b.read(work / name / "room.json")
    dll = hashlib.sha256((package / "PrismYard.Server.dll").read_bytes()).hexdigest()
    assert room["server"] == dll
    return {"routes": b.read(work / name / "trials.json"), "states": room["output"], "server": dll}


def replay(browser, url, world, site, fixtures, frequent, reduced, stress):
    page = browser.new_page(viewport={"width":640, "height":360},
                            reduced_motion="reduce" if reduced else "no-preference")
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(url + "/health")
    opening = b.OPEN
    if frequent:
        opening = opening.replace("window.view=", 'canvas.getContext("2d",{alpha:false,willReadFrequently:true});window.view=')
    page.evaluate(opening)
    revision = page.evaluate(LOAD, world)
    assert page.evaluate("view.ctx.getContextAttributes().willReadFrequently") == frequent
    assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches") == reduced
    tracks = movement(page)

    def scene(place, zoom, mode, kind="hit"):
        tag = f"{place}-walk-{kind}-{zoom}x"
        q = fixtures["routes"][tag]
        state = fixtures["states"][tag]
        assert state["mapRevision"] == revision
        return dict(q=q, state=state, mode=mode, walk=tracks[place][str(q["tick"])])

    result = dict(revision=revision, site=site, frequent=frequent, reduced=reduced, blocks=[])
    if stress:
        result["fresh"] = []
        for mode in ("webgl", "canvas"):
            for zoom in (1, 3):
                params = dict(scene(site, zoom, mode, "miss"), read=False, count=8, sweep=True)
                result["fresh"].append(dict(mode=mode,zoom=zoom,rows=page.evaluate(PACE,params)))
        result["burst"] = page.evaluate(BURST, scene(site, 3, "webgl"))
    for read in (False, True):
        for mode in ("webgl", "canvas"):
            for zoom in (1, 3):
                # A late read on the older edition can take half a second. Limit
                # this extension to a few frames per mode after the long burst.
                params = dict(scene(site, zoom, mode), read=read, count=4 if stress else 8, sweep=True)
                rows = page.evaluate(PACE, params)
                result["blocks"].append(dict(read=read, mode=mode, zoom=zoom, rows=rows))
    page.close()
    assert not errors, errors
    return result


def run(pw, urls, controls):
    logs = []
    for order, sides in enumerate((("before","copy","after"), ("after","copy","before"))):
        with pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
            for name in sides:
                result = []
                for site in ("north", "shelf", "salt"):
                    for frequent in (False, True):
                        stress = site == "shelf"
                        reduced = (order == 1)
                        report = replay(browser, urls[name], SALT if site == "salt" else ROSE,
                                        site, controls[name], frequent, reduced, stress)
                        result.append(report)
                logs.append(dict(order=order, publication=name, observations=result))
                print(order, name, describe(result)["shelf"], flush=True)
    return logs


def describe(result):
    summary = {}
    for item in result:
        key = item["site"] + ("-frequent" if item["frequent"] else "")
        r = summary[key] = {}
        if "burst" in item:
            rows = item["burst"]
            r["fresh"] = round(median(x[-1] for b in item["fresh"] for x in b["rows"][1:]),3)
            r["first"] = rows[0][-1]
            r["middle"] = median(x[-1] for x in rows[80:100])
            r["last"] = median(x[-1] for x in rows[101:])
        for measure in (False, True):
            frames = [x[-1] for b in item["blocks"] if b["read"] == measure for x in b["rows"][1:]]
            r["read" if measure else "normal"] = round(median(frames), 3)
    return summary


def main(args):
    work = args.work
    work.mkdir(parents=True, exist_ok=True)
    packages = {"before": args.before, "after": args.after, "copy": args.before}
    if args.prepare:
        before, after = [prepare(packages[name], name, work) for name in ("before", "after")]
        assert before["routes"] == after["routes"]
        for tag, state in before["states"].items():
            new = after["states"][tag]
            assert {k:v for k,v in state.items() if k != "mapRevision"} == {k:v for k,v in new.items() if k != "mapRevision"}, tag
        (work / "fixtures.json.gz").write_bytes(gzip.compress(json.dumps(
            dict(before=before, after=after), separators=(",",":")).encode(), mtime=0))
        return

    controls = json.loads(gzip.decompress((work / "fixtures.json.gz").read_bytes()))
    controls["copy"] = controls["before"]
    for key, path in packages.items():
        assert controls[key]["server"] == hashlib.sha256((path / "PrismYard.Server.dll").read_bytes()).hexdigest()
    with ExitStack() as stack:
        urls = {k: stack.enter_context(local_build(p)) for k,p in packages.items()}
        with sync_playwright() as pw:
            logs = run(pw, urls, controls)
    result = dict(servers={k:v["server"] for k,v in controls.items()},
                  summary=[dict(order=r["order"], publication=r["publication"],
                                views=describe(r["observations"])) for r in logs], logs=logs)
    b.write(args.output, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--work", type=Path, default=Path(".local-check/leafpress-pace"))
    parser.add_argument("--prepare", action="store_true")
    main(parser.parse_args())
