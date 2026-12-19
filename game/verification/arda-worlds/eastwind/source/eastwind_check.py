"""Compare Coalclay east-ramp footing, player visibility and the two enamel markers."""

import argparse
import base64
import concurrent.futures
import gzip
import hashlib
import json
import shutil
import subprocess
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from coalclay_motion_check import MODES, OPEN, SAMPLE, frame_input, load, probe_path, write

ART = {"crew": "eastwind-path", "machine": "eastwind-feeder"}
POSES = """async()=>{
  const t=await import('/frontline-tour.js'),s=view.scene;
  return {raised:t.frontlineStops('gyumri',s)[1],return:t.returnCrossing('gyumri',s)};
}"""


def native(publication, w, edition):
    project = Path(__file__).resolve().parent / "EastwindMotion" / "EastwindMotion.csproj"
    binary = w / (edition + "-bin")
    subprocess.run(
        [
            "dotnet",
            "build",
            str(project),
            "-p:ArenaPublication=" + str(publication.resolve()),
            "--artifacts-path",
            str(w / ("build-" + edition)),
            "-o",
            str(binary),
            "--nologo",
            "-v:q",
        ],
        check=True,
    )
    subprocess.run(
        [
            "dotnet",
            str(binary / "BotNavigationChecks.dll"),
            str(publication.resolve()),
            str(w / (edition + "-native.json")),
        ],
        check=True,
    )


def tour_frame(p):
    return {
        "tick": 0,
        "camera": {
            "id": "observer",
            "team": "cyan",
            "modelId": "wayfinder",
            "x": p["x"],
            "y": p.get("y", 0),
            "z": p["z"],
            "yaw": p["yaw"],
            "crouching": False,
            "grounded": True,
        },
        "actor": None,
    }


def picture(page, frame, zoom, occupied):
    q = (
        frame_input(frame)
        if occupied
        else dict(timeMs=4500 + 1000 * frame["tick"] / 60, camera=frame["camera"], actors=[], target="rival")
    )
    encoded = page.evaluate(
        "([q,zoom])=>{view.exploreMagnified=zoom===2;try{return stepPhoto(q)}finally{view.exploreMagnified=false}}",
        [q, zoom],
    )
    return Image.open(BytesIO(base64.b64decode(encoded))).convert("RGB")


def native_key(route):
    return "/".join(route[k] for k in ("lane", "direction", "posture"))


def capture(url, w, edition, mode):
    poses = load(w / (edition + "-native.json"))
    ww, hh, smooth = MODES[mode]
    root = w / edition
    root.mkdir(exist_ok=True)
    folder = root / "gallery" / mode
    folder.mkdir(parents=True, exist_ok=True)
    receipts = {}
    observations = {}
    frames = {}
    gallery = {}
    with sync_playwright() as pw, pw.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
    ) as br:
        page = br.new_page(viewport=dict(width=ww, height=hh))
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN)
        assert revision == poses["revision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=ww, height=hh, smooth=smooth))
        page.evaluate("src=>{window.readActor=(0,eval)(src)}", SAMPLE)
        objects = page.evaluate(
            """ids=>{const s=view.scene;window.maskArt=(omitted)=>{const id=new Set(omitted);
          view.depot.setScene({...s,instances:s.instances.filter(i=>!id.has(i.mesh))},'gyumri');};
          window.maskMotif=(id,mats)=>{const materials=new Set(mats);view.depot.setScene({...s,meshes:s.meshes.map(m=>m.id===id?{...m,faces:m.faces.filter(f=>!materials.has(f.material))}:m)},'gyumri');};
          return Object.fromEntries(ids.map(id=>[id,s.instances.filter(i=>i.mesh===id)]));}""",
            list(ART.values()),
        )
        for route in poses["routes"]:
            key = native_key(route)
            fs = route["frames"]
            qs = [frame_input(f) for f in fs]
            observations[key] = []
            for i in range(0, len(qs), 14):
                part = page.evaluate(
                    "async qs=>{const rows=[];for(const q of qs)rows.push(await readActor(q));return rows}",
                    qs[i : i + 14],
                )
                observations[key].extend(part)
            if route["posture"] in ("SS", "CC") and route["lane"] != "skirt":
                for x in (23.75, 22.5, 21.1, 19.75, 18):
                    f = min(fs, key=lambda a: abs(a["camera"]["x"] - x))
                    tag = f"{key}/{f['tick']}"
                    frames[tag] = (f, 1, True)
            elif route["lane"] == "skirt" and route["posture"] in ("SS", "CC"):
                for x in (22.6, 19.75):
                    f = min(fs, key=lambda a: abs(a["camera"]["x"] - x))
                    frames[f"{key}/{f['tick']}"] = (f, 1, True)
        for f in poses["coldKilns"]:
            tag = "cold-kilns/" + f["posture"]
            observations[tag] = [page.evaluate("q=>readActor(q)", frame_input(f))]
            if f["posture"] in ("SS", "CC"):
                for z in (1, 2):
                    for occupied in (True, False):
                        frames[f"{tag}/{z}x/" + ("peer" if occupied else "scenery")] = (f, z, occupied)
        for name, p in page.evaluate(POSES).items():
            for z in (1, 2):
                frames[f"{name}/{z}x"] = (tour_frame(p), z, False)
        write(root / (mode + "-visible.json"), {"revision": revision, "observations": observations})
        for tag, (f, z, occupied) in frames.items():
            image = picture(page, f, z, occupied)
            image.save(folder / (tag.replace("/", "_") + ".png"), compress_level=1)
            gallery[tag] = dict(
                tick=f["tick"], camera=f["camera"], target=f["actor"] if occupied else None, zoom=z
            )
        for category, id in ART.items():
            if not objects[id]:
                for tag in gallery:
                    gallery[tag][category] = dict(pixels=0, box=None)
                continue
            page.evaluate("id=>maskArt([id])", id)
            for tag, (f, z, occupied) in frames.items():
                with Image.open(folder / (tag.replace("/", "_") + ".png")) as im:
                    delta = ImageChops.difference(im, picture(page, f, z, occupied))
                box = delta.getbbox()
                pixels = sum(v != (0, 0, 0) for v in delta.crop(box).getdata()) if box else 0
                gallery[tag][category] = dict(pixels=pixels, box=box)
        # At the signature views, and at the midpoint of both physical ramp lanes,
        # test the coloured marks independently from their mounting plates.
        side_materials = {
            "crew": [["eastwindHoney"], ["eastwindIvory"]],
            "machine": [["eastwindIce"], ["eastwindFault"]],
        }
        for category, id in ART.items():
            if not objects[id]:
                continue
            for mats in side_materials[category]:
                page.evaluate("([id,mats])=>maskMotif(id,mats)", [id, mats])
                for tag, (f, z, occupied) in frames.items():
                    scenic = tag.startswith(("cold-kilns/SS/", "raised/", "return/"))
                    midpoint = (
                        tag.startswith(("north/", "south/"))
                        and "/SS/" in tag
                        and abs(f["camera"]["x"] - 21.1) < 0.2
                    )
                    if not (scenic or midpoint):
                        continue
                    with Image.open(folder / (tag.replace("/", "_") + ".png")) as im:
                        delta = ImageChops.difference(im, picture(page, f, z, occupied))
                    box = delta.getbbox()
                    pixels = sum(v != (0, 0, 0) for v in delta.crop(box).getdata()) if box else 0
                    gallery[tag].setdefault("motif", {})[mats[0]] = dict(pixels=pixels, box=box)
        page.evaluate("()=>maskArt([])")
        first = next(iter(frames))
        f, z, occ = frames[first]
        with Image.open(folder / (first.replace("/", "_") + ".png")) as im:
            if ImageChops.difference(im, picture(page, f, z, occ)).getbbox():
                raise RuntimeError("Restored scene differs from original.")
    write(
        root / (mode + ".json"),
        dict(revision=revision, observations=observations, gallery=gallery, objects=objects),
    )
    print(
        edition, mode, "frames", sum(len(v) for v in observations.values()), "gallery", len(gallery), flush=True
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before_url")
    ap.add_argument("after_url")
    ap.add_argument("before_publication", type=Path)
    ap.add_argument("after_publication", type=Path)
    ap.add_argument("output", type=Path)
    a = ap.parse_args()
    w = a.output.resolve()
    w.mkdir(exist_ok=True, parents=True)
    builds = [("before", a.before_url, a.before_publication), ("after", a.after_url, a.after_publication)]
    for e, url, p in builds:
        native(p, w, e)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(capture, url, w, e, m) for e, url, p in builds for m in MODES]
        for j in jobs:
            j.result()
    seal(w)


def seal(w):
    sealed = w / "sealed"
    images = sealed / "photos"
    inputs = sealed / "inputs"
    source = sealed / "source"
    for p in (images, inputs, source):
        p.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    for name in ("eastwind_check.py", "coalclay_motion_check.py"):
        shutil.copyfile(here / name, source / name)
    shutil.copyfile(probe_path(), source / "probe.js")
    files = ("EastwindMotion.csproj", "Program.cs")
    csrc = source / "EastwindMotion"
    csrc.mkdir(exist_ok=True)
    for fn in files:
        shutil.copyfile(here / "EastwindMotion" / fn, csrc / fn)
    ns = {e: load(w / (e + "-native.json")) for e in ("before", "after")}
    if ns["before"]["routes"] != ns["after"]["routes"] or ns["before"]["coldKilns"] != ns["after"]["coldKilns"]:
        raise RuntimeError(
            "Native inputs, footing or pulse lines differ; body pixels cannot be compared as matched."
        )
    for e, q in ns.items():
        (inputs / (e + "-native.json.gz")).write_bytes(
            gzip.compress(json.dumps(q, separators=(",", ":")).encode(), mtime=0)
        )
    tracks = {native_key(r): r["frames"] for r in ns["before"]["routes"]}
    tracks.update({"cold-kilns/" + f["posture"]: [f] for f in ns["before"]["coldKilns"]})
    changes = []
    metrics = {}
    gallery = []
    summaries = {}
    feature = {}
    bad = []
    total = 0
    for mode in MODES:
        old, new = [load(w / e / (mode + ".json")) for e in ("before", "after")]
        if not all(new["objects"][id] for id in ART.values()):
            raise RuntimeError("Candidate must include both ramp marker meshes.")
        m = metrics[mode] = {}
        summary = summaries[mode] = {}
        feature[mode] = {}
        for key, frames in tracks.items():
            rr = []
            summ = {
                e: dict(hidden=0, partial=0, clear=0, minVisible=1, maxVisible=0) for e in ("before", "after")
            }
            for f, a, b in zip(frames, old["observations"][key], new["observations"][key], strict=True):
                total += 1
                diff = [k for k in ("bodyHash", "colourSupportHash", "colourDeltaHash") if a[k] != b[k]]
                if diff:
                    changes.append(
                        dict(
                            mode=mode,
                            track=key,
                            tick=f["tick"],
                            fields=diff,
                            oldPixels=a["onBody"],
                            newPixels=b["onBody"],
                        )
                    )
                if a["onBody"] and not b["onBody"] or "bodyHash" in diff:
                    bad.append([mode, key, f["tick"]])
                for e, v in [("before", a), ("after", b)]:
                    cat = (
                        "hidden"
                        if not v["body"]
                        else ("clear" if v["body"] == v["unobstructed"] else "partial")
                    )
                    summ[e][cat] += 1
                    frac = v["body"] / v["unobstructed"]
                    summ[e]["minVisible"] = min(summ[e]["minVisible"], frac)
                    summ[e]["maxVisible"] = max(summ[e]["maxVisible"], frac)
                rr.append(
                    dict(
                        tick=f["tick"],
                        cameraX=f["camera"]["x"],
                        feetY=f["camera"]["y"],
                        pulseReaches=f["pulseReaches"],
                        before={k: v for k, v in a.items() if k != "box"},
                        after={k: v for k, v in b.items() if k != "box"},
                    )
                )
            m[key] = rr
            summary[key] = summ
        for category in ART:
            peak = max(new["gallery"], key=lambda k: new["gallery"][k][category]["pixels"])
            feature[mode][category] = dict(
                peakFrame=peak,
                maxPixels=new["gallery"][peak][category]["pixels"],
                visibleFrames=sum(g[category]["pixels"] > 0 for g in new["gallery"].values()),
            )
        for k, after in new["gallery"].items():
            before = old["gallery"][k]
            if any(before[f] != after[f] for f in ("camera", "target", "tick", "zoom")):
                raise RuntimeError("Unmatched guide/actor vantage.")
            record = dict(
                mode=mode,
                key=k,
                camera=after["camera"],
                target=after["target"],
                tick=after["tick"],
                zoom=after["zoom"],
                markers={},
                motif=after.get("motif", {}),
                files={},
            )
            for cat in ART:
                record["markers"][cat] = dict(before=before[cat], after=after[cat])
            # Save clear, full-context direction pairs. Crops for all other moving
            # frames preserve the native pixels around each visible marker.
            full = mode == "360-on" and (
                k in ("raised/1x", "return/1x", "cold-kilns/SS/1x/scenery", "cold-kilns/SS/2x/scenery")
                or "/SS/" in k
                and k.startswith(("south/", "north/"))
                and abs(after["camera"]["x"] - 21.1) < 0.20
            )
            full = full or (
                mode == "800-off"
                and (
                    k in ("return/1x", "cold-kilns/SS/2x/scenery")
                    or (k.startswith("south/east/SS/") and abs(after["camera"]["x"] - 21.1) < 0.20)
                )
            )
            player_box = None
            if after["target"] and after["zoom"] == 1:
                is_guide = k.startswith("cold-kilns/")
                track = "/".join(k.split("/")[: 2 if is_guide else 3])
                idx = next(i for i, pos in enumerate(tracks[track]) if pos["tick"] == after["tick"])
                measured = new["observations"][track][idx]
                x, y, dx, dy = measured["box"]
                player_box = (x, y, x + dx, y + dy)
                record["player"] = dict(
                    body=measured["body"], unobstructed=measured["unobstructed"], onBody=measured["onBody"]
                )
            if max(after[cat]["pixels"] for cat in ART) or full or player_box:
                for e in ("before", "after"):
                    point = w / e / "gallery" / mode / (k.replace("/", "_") + ".png")
                    entries = {}
                    with Image.open(point) as im:
                        for cat, box in [(name, after[name]["box"]) for name in ART] + [("player", player_box)]:
                            if not box:
                                continue
                            l, t, r, b = box
                            margin = 6
                            area = (
                                max(0, l - margin),
                                max(0, t - margin),
                                min(im.width, r + margin),
                                min(im.height, b + margin),
                            )
                            buf = BytesIO()
                            im.crop(area).save(buf, format="PNG", optimize=True)
                            data = buf.getvalue()
                            fn = "photos/" + hashlib.sha256(data).hexdigest()[:20] + ".png"
                            if not (sealed / fn).exists():
                                (sealed / fn).write_bytes(data)
                            entries[cat] = dict(file=fn, box=area)
                        if full:
                            buf = BytesIO()
                            im.convert("RGB").save(buf, format="PNG", optimize=True)
                            data = buf.getvalue()
                            fn = "photos/full-" + hashlib.sha256(data).hexdigest()[:20] + ".png"
                            if not (sealed / fn).exists():
                                (sealed / fn).write_bytes(data)
                            entries["full"] = fn
                    record["files"][e] = entries
            gallery.append(record)
    (inputs / "frames.json.gz").write_bytes(
        gzip.compress(json.dumps(metrics, separators=(",", ":")).encode(), mtime=0)
    )
    write(
        sealed / "gallery.json",
        dict(
            records=gallery,
            method="Full frames and native-resolution matched crops share exact observer poses and clocks. Marker box is the bounding rectangle of final natural RGB pixels changed after suppressing only the named marker mesh. Motif compares selective authored material faces against the complete final scene.",
        ),
    )
    res = dict(
        world="gyumri",
        revisions={e: q["revision"] for e, q in ns.items()},
        serverSha256={e: q["serverSha256"] for e, q in ns.items()},
        paths=len(ns["before"]["routes"]),
        nativeFrames=sum(map(len, tracks.values())),
        pairedFrames=total,
        changes=changes,
        alphaOrLostPlayer=bad,
        summaries=summaries,
        markerVisibility=feature,
        gallery="gallery.json",
        measurements="inputs/frames.json.gz",
        native={e: "inputs/" + e + "-native.json.gz" for e in ns},
        methods=[
            "Native movement uses the selected server DLL at 60 Hz. The observer walks each ramp lane and the outside edge in both directions, aiming at a stationary opposing Wayfinder. The 20 cm distance bands and final pose are sampled. The Cold kilns camera retains its guide yaw of 1.577. Its player-visibility comparison is at standard zoom; the natural preview photographs also use the real 2x guide lens.",
            "Original WebGL model: compare all depth-visible alpha bytes and final on-body RGB with/without the target body at the same timestamp, preserving boot shadows. Clear retains the entire on-screen silhouette from the same pose with world depth cleared. Partial is positive coverage below that reference. PulseReaches is native aimed torso visibility, independent of render eye and colour.",
            "360x204 both smoothing settings; 800x450 native. First/last and sub-threshold differences are retained. Markings are tested with occupied and unoccupied views and real desk/phone output.",
        ],
    )
    write(sealed / "eastwind-motion.json", res)
    print(
        "paired",
        total,
        "alpha/lost-player",
        len(bad),
        "all changed",
        len(changes),
        "gallery",
        len(gallery),
        flush=True,
    )
    if bad:
        raise RuntimeError("Changed actor silhouette or newly hidden player; inspect eastwind-motion.json.")
    for mode in MODES:
        if not all(q["visibleFrames"] for q in feature[mode].values()):
            raise RuntimeError("A marker has no in-game coverage.")


if __name__ == "__main__":
    main()
