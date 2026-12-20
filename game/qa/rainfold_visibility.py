"""Check the Rain Gardens trays in a published browser build.

Replay Dewmark's walks and approach poses, then Dripline's close views and
C4/A6 receiver controls. The archived routes are camera fixtures. Use native
room tests separately to validate current navigation and damage.
"""
import argparse
import base64
import gzip
import hashlib
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from dewmark_visibility import DEWMARK, PHOTO_TICKS, stone_floor
from highbeam_visibility import archived
from lampline_check import OPEN, load, query
from rivetline_edges import init
from wildleaf_visibility import local_views, measure, race_views

RECORDS = Path(__file__).resolve().parents[1] / "verification/arda-worlds"
SITES = {"case-west", "case-east", "scanner", "bypass"}
RILL = Path("game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/rain-gardens/rill.js")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def character(ident, **feet):
    return dict(id=ident, team="cyan" if ident.startswith("c") else "amber", modelId="wayfinder",
                grounded=True, activeSlot=19, spawnSequence=1, pulseSequence=0, wallContactSequence=0,
                isMoving=False, **{"y": 0, "crouching": False, **feet})


def dripline():
    data = load(RECORDS / "dripline/dripline.json")
    assert len(data["actorMasks"]) == 48
    for i, record in enumerate(data["actorMasks"]):
        camera = character("c", **record["camera"])
        target = character("a", **record["target"], yaw=camera["yaw"] + math.pi)
        yield f"drip/{record['location']}/{i}", query(camera, target, 0)

    room = load(RECORDS / "dripline/recipient-controls.json")
    for posture in ("SS", "SC", "CS", "CC"):
        for mm in (378, 432):
            case = f"c4>a6/{posture}/wayfinder/wayfinder/wayfinder/duel/0.{mm}"
            camera = character("c4", **room["actors"]["c4"], crouching=posture[0] == "C")
            camera["yaw"] = room["cases"]["after"][case]["yaw"]
            target = character("a6", **room["actors"]["a6"], crouching=posture[1] == "C")
            yield f"receiver/{posture}/{mm}/duel", query(camera, target, 0)
            for stance in ("S", "C"):
                peer = character("a3", **room["actors"]["a3"], crouching=stance == "C")
                for visible in (peer, target):
                    q = query(camera, visible, 0)
                    q["actors"] = [peer, target]
                    yield f"receiver/{posture}/{mm}/{stance}/{visible['id']}", q


def controls(page):
    root = RECORDS / "dewmark/motion"
    receipt = load(root / "dewmark-sight.json")["inputs"]
    raw = (root / receipt["file"]).read_bytes()
    assert sha(raw) == receipt["sha256"]
    source = json.loads(gzip.decompress(raw))
    walks = {k: [r for r in source[k] if r[field] in SITES]
             for k, field in (("sites", "id"), ("routes", "site"))}
    belt, _ = local_views(page, walks)
    shots = dict(dripline())
    shots.update(belt)
    approaches, labels = race_views(page, source, {"assignments": source["parked"]}, False, DEWMARK)
    for k, label in labels.items():
        if label["tick"] in PHOTO_TICKS.get(label["assignment"], ()) and label["site"] in ("aim", "native"):
            shots[k] = approaches[k]
    return shots


# Hash every winning software depth sample, including side rays in the centre.
# The RGB support is a separate full-frame actor-on minus actor-off measurement.
SOFTWARE = """()=>{
  view.depot=null;view.environmentDetail=1;view.smoothSmallScreens=false;
  const c=view.canvas;c.style.cssText='width:640px;height:360px;display:block';
  const temp=document.createElement('canvas');temp.width=640;temp.height=360;
  const ctx=temp.getContext('2d',{willReadFrequently:true});ctx.globalCompositeOperation='copy';
  const read=(q,actors)=>{
    view.movement.reset();
    view.render(q.camera,actors,q.camera.yaw,q.timeMs,false);
    if(c.width!==640||c.height!==360)throw Error('Wrong software resolution');
    ctx.drawImage(c,0,0);return ctx.getImageData(0,0,640,360).data;
  };
  const hash=async indices=>{
    const raw=await crypto.subtle.digest("SHA-256",new Uint32Array(indices));
    return [...new Uint8Array(raw)].map(v=>v.toString(16).padStart(2,'0')).join('');
  };
  window.readBody=async q=>{
    const off=read(q,q.actors.filter(a=>a.id!==q.target)),sw=view.software;
    const depth=sw.depth.slice(),on=read(q,q.actors),wins=[],support=[],contrast=[];
    for(let i=0;i<depth.length;i++)if(sw.depth[i]>depth[i])wins.push(i);
    for(let i=0;i<off.length;i+=4){
      const d=Math.max(Math.abs(on[i]-off[i]),Math.abs(on[i+1]-off[i+1]),Math.abs(on[i+2]-off[i+2]));
      if(d){support.push(i/4);contrast.push(i*64+d)}
    }
    return {body:wins.length,bodyHash:await hash(wins),onBody:support.length,
            colourSupportHash:await hash(support),colourDeltaHash:await hash(contrast)};
  };
}"""


def setup(browser, url, preview):
    page = browser.new_page(viewport={"width": 640, "height": 360})
    if preview:
        def replace(route):
            site = route.request.url.split("?")[0].split("/")[-1]
            route.fulfill(body=RILL.with_name(site).read_bytes(), content_type="application/javascript")
        for name in ("rill", "rainfold"):
            page.route(f"**/rain-gardens/{name}.js*", replace)
    page.goto(url.rstrip("/") + "/health")
    revision = page.evaluate(OPEN.replace("gyumri", DEWMARK.world))
    return page, revision


def root_data(value):
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(root_data(value))


def capture(url, work, phase, software):
    mode = "canvas" if software else "webgl"
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, revision = setup(browser, url, phase == "preview")
        source = work / "poses.json"
        shots = load(source)
        if software:
            page.evaluate(SOFTWARE)
        else:
            init(page, "640-off")
        rows = {}
        for index in range(0, len(shots), 160):
            subset = list(shots)[index:index + 160]
            rows.update(measure(page, {k: shots[k] for k in subset}))
            print(phase, mode, len(rows), flush=True)
        write(work / phase / f"{mode}.json", dict(revision=revision, poses=sha(source.read_bytes()), rows=rows))


def collect(url, work, phase):
    if phase == "before":
        with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
            page, revision = setup(browser, url, False)
            data = controls(page)
            assert len(data) == 1120
            write(work / "poses.json", data)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(capture, url, work, phase, sw) for sw in (False, True)]
        for job in jobs:
            job.result()


def auxiliary(url, work, phase):
    """Replay a grid around edited cover and attribute any shadow-only Canvas changes."""
    cases = load(work / phase / "canvas.json")["rows"]
    questions = load(work / "poses.json")
    gaps = {k: questions[k] for k, r in cases.items() if r["onBody"] and not r["body"]}

    def no_prints(route):
        response = route.fetch()
        source = response.text()
        old = "function appendBootShadow(faces, sole, matrix, heightAt) {"
        assert source.count(old) == 1
        route.fulfill(response=response, body=source.replace(old, old + "return;"))

    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, revision = setup(browser, url, False)
        stones = stone_floor(page, revision)
        grid = page.evaluate("""()=>{
          const rows=[];
          for(const [mx,mz] of [[-17,-7.5],[-5.5,11],[12,12]]){
            for(let u=-60;u<=60;u++)for(let v=-60;v<=60;v++){
              const x=mx+u/20,z=mz+v/20;
              rows.push([x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z)]);
            }
          }
          return rows;
        }""")
        page.close()
        page = browser.new_page(viewport={"width": 640, "height": 360})
        page.route("**/world-renderer.js*", no_prints)
        page.goto(url.rstrip("/") + "/health")
        assert page.evaluate(OPEN.replace("gyumri", DEWMARK.world)) == revision
        page.evaluate(SOFTWARE)
        checked = measure(page, gaps)
        assert all(not r["onBody"] and not r["body"] for r in checked.values())
        result = dict(revision=revision, floorSha256=sha(root_data(grid)), samples=len(grid),
                      steppingStones=stones, shadowOnly=list(gaps))
        write(work / phase / "controls.json", result)


PHOTOS = {
    "chest": "drip/crew/0",
    "chest-low": "drip/back/9",
    "scanner": "drip/machine/13",
    "cover": "drip/cover/25",
    "rear": "drip/rear/34",
    "bypass": "bypass/north/CC/out/38",
}


def pictures(url, work, phase):
    poses = load(work / "poses.json")
    root = work / "sealed/photos"
    root.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, revision = setup(browser, url, False)
        init(page, "640-off")
        for mode in ("webgl", "canvas"):
            assert revision == load(work / phase / f"{mode}.json")["revision"]
            if mode == "canvas":
                page.evaluate(SOFTWARE)
            for name, key in PHOTOS.items():
                image = page.evaluate("""q=>{
                  view.movement.reset();
                  if(view.depot)view.depot.lastView=null;
                  view.render(q.camera,q.actors,q.camera.yaw,q.timeMs,false);
                  if(view.canvas.width!==640 || view.canvas.height!==360)throw Error('Photo size');
                  return view.canvas.toDataURL('image/jpeg',.93).split(',')[1];
                }""", poses[key])
                (root / f"{phase}-{mode}-{name}.jpg").write_bytes(base64.b64decode(image))


def seal(work):
    root = work / "sealed"
    source = sha((work / "poses.json").read_bytes())
    record = load(RECORDS / "dewmark/motion/dewmark-sight.json")
    blob = (RECORDS / "dewmark/motion" / record["samples"]["file"]).read_bytes()
    assert sha(blob) == record["samples"]["sha256"]
    prior = json.loads(gzip.decompress(blob))["640-off"]
    before, after = [load(work / p / "controls.json") for p in ("before", "after")]
    assert before["revision"] == record["builds"]["after"]["revision"]
    assert before["revision"] != after["revision"]
    assert all(before[k] == after[k] for k in ("shadowOnly", "floorSha256", "samples"))
    assert before["steppingStones"]["sha256"] == after["steppingStones"]["sha256"] == record["floorGrid"]["sha256"]
    report = dict(world=DEWMARK.world, before=before["revision"], after=after["revision"],
                  resolution=[640, 360], posesSha256=source, photos=PHOTOS,
                  areaFloorSha256=before["floorSha256"], stoneSha256=before["steppingStones"]["sha256"],
                  floorSamples=before["samples"] + before["steppingStones"]["positions"],
                  shadowOnlyCanvas=before["shadowOnly"], renderers={})
    proof = {}
    for mode in ("webgl", "canvas"):
        left, right = [load(work / p / f"{mode}.json") for p in ("before", "after")]
        assert left["revision"] == before["revision"] and right["revision"] == after["revision"]
        assert left["poses"] == right["poses"] == source
        old, new = left["rows"], right["rows"]
        assert len(old) == 1120 and old.keys() == new.keys()
        if mode == "webgl":
            shared = old.keys() & prior.keys()
            assert len(shared) == 1032 and all(old[k] == prior[k]["after"] for k in shared)
            report["matchedDewmark"] = len(shared)
        changed = [k for k, v in new.items() if old[k]["bodyHash"] != v["bodyHash"]]
        lost = [k for k, v in new.items() if old[k]["onBody"] and not v["onBody"]]
        assert not changed and not lost, (mode, changed, lost)
        report["renderers"][mode] = dict(
            comparisons=len(old), changedMasks=changed, lostAllColour=lost,
            withGeometry=sum(r["body"] > 0 for r in new.values()),
            withColour=sum(r["onBody"] > 0 for r in new.values()),
            differentContrast=[k for k, v in new.items() if old[k]["colourDeltaHash"] != v["colourDeltaHash"]],
            changedColourSupport=[k for k, v in new.items() if old[k]["colourSupportHash"] != v["colourSupportHash"]])
        proof[mode] = {k: dict(before=old[k], **({"after": v} if old[k] != v else {})) for k, v in new.items()}
    report["methods"] = [
        "All four stance pairs at both ends of the nursery route, scanner and bypass. Both teams race on both marks. "
        "Archived walks are frozen camera controls. No new damage or navigation inference.",
        "WebGL hashes visible pixel indices and alpha including equipment against world and peer depth. "
        "Natural RGB uses those pixels while retaining boot shadows in both images.",
        "Canvas hashes every closer depth index including horizontal side rays. RGB compares full frames. "
        "Recheck colour-only cases with boot shadows suppressed in a browser-local script response.",
        "A changed RGB difference can result from repainting the surface behind the player. "
        "No after member means the complete reading equals before.",
        "Check floor material and height every 5 cm within 3 m on both axes of chest, first tray and scanner, "
        "plus Dewmark's stepping stone grid."]
    report["samples"] = archived(root, "rainfold-masks.json.gz", proof)
    write(root / "rainfold-sight.json", report)
    print({k: {f: len(v) if isinstance(v, list) else v for f, v in r.items()}
           for k, r in report["renderers"].items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after", "preview"))
    parser.add_argument("url")
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    collect(args.url, args.work, args.phase)
    if args.phase != "preview":
        auxiliary(args.url, args.work, args.phase)
        pictures(args.url, args.work, args.phase)
        if args.phase == "after":
            seal(args.work)


if __name__ == "__main__":
    main()
