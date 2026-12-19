"""Paired Tideglass moving-player and equipment-edge checks on two published builds."""

import argparse
import base64
import concurrent.futures
import gzip
import hashlib
import json
import math
import shutil
import subprocess
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from coalclay_motion_check import MODES, OPEN, SAMPLE, frame_input, load, probe_path, write

START = OPEN.replace("gyumri", "tideglass-works").replace("Coalclay", "Tideglass")
ART = {
    "pump": ("tideglass-pump", ["twSling", "twSplice"]),
    "arm": ("tideglass-arm", ["twJaw", "twTally", "twSling", "twSplice"]),
    "passage": ("tideglass-passage", ["twSling", "twSplice"]),
}
MEASURE = """async qs=>{const rows=[];for(const q of qs){try{rows.push(await readBody(q));}
 catch(e){if(!/Target outside frame|No unoccluded body inside the frame/.test(e.message))throw e;
 rows.push({body:0,unobstructed:0,alpha:0,onBody:0,onBodyDelta:0,offBody:0,
 bodyHash:null,colourSupportHash:null,colourDeltaHash:null,box:null});}}return rows;}"""
REMOTE = """async rows=>{
  const {RivalMotion}=await import('/rival-motion.js');
  const presentation={},motion={c2:new RivalMotion(),a6:new RivalMotion()};
  for(const f of rows){const time=4500+f.tick*1000/60;
    for(const id of ['c2','a6']){if(f.tick%3===0)motion[id].observe(f[id],time);
      const v=motion[id].sample(time);presentation[f.tick]??={};presentation[f.tick][id]=v;}}
  return presentation;
}"""


def native(pub, root, edition):
    project = Path(__file__).resolve().parent / "FlasklineMotion" / "FlasklineMotion.csproj"
    binary = root / (edition + "-bin")
    subprocess.run(
        [
            "dotnet",
            "build",
            str(project),
            "-p:ArenaPublication=" + str(pub.resolve()),
            "--artifacts-path",
            str(root / ("build-" + edition)),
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
            str(pub.resolve()),
            str(root / (edition + "-edge.json")),
        ],
        check=True,
    )


def read_query(page, qs):
    return page.evaluate(MEASURE, qs)


def original(page, q, zoom=1):
    raw = page.evaluate(
        "([q,z])=>{view.exploreMagnified=z===2;try{return stepPhoto(q)}finally{view.exploreMagnified=false}}",
        [q, zoom],
    )
    return Image.open(BytesIO(base64.b64decode(raw))).convert("RGB")


def open_page(browser, url, mode, revision):
    w, h, s = MODES[mode]
    p = browser.new_page(viewport={"width": w, "height": h})
    p.goto(url.rstrip("/") + "/health")
    if p.evaluate(START) != revision:
        raise RuntimeError("Browser and native map revisions differ")
    p.evaluate(probe_path().read_text("utf-8-sig"), dict(width=w, height=h, smooth=s))
    p.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
    return p


def capture_edges(url, w, edition, mode, photos_only=False):
    native = load(w / (edition + "-edge.json"))
    out = w / edition
    out.mkdir(exist_ok=True)
    photos = out / "edge-photos" / mode
    photos.mkdir(exist_ok=True, parents=True)
    observed = load(out / (mode + "-edges.json"))["observations"] if photos_only else {}
    views = {}
    preview = {}
    with sync_playwright() as pw, pw.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
    ) as br:
        page = open_page(br, url, mode, native["revision"])
        assets = page.evaluate(
            """art=>{const s=view.scene;window.omitFlaskRelief=(which)=>{const [id,materials]=art[which]||['',[]];
            view.depot.setScene({...s,meshes:s.meshes.map(m=>m.id!==id?m:{...m,faces:m.faces.filter(f=>!materials.includes(f.material))})},'tideglass-works');};
            return Object.fromEntries(Object.entries(art).map(([name,[id,mats]])=>[name,s.meshes.find(m=>m.id===id).faces.filter(f=>mats.includes(f.material)).length]));}""",
            ART,
        )
        for r in native["routes"]:
            key = "/".join([r["lane"], r["dir"], r["posture"]])
            fs = r["frames"]
            qs = [frame_input(f) for f in fs]
            if not photos_only:
                observed[key] = []
                for i in range(0, len(qs), 15):
                    observed[key] += read_query(page, qs[i : i + 15])
            if (r["dir"], r["posture"]) in [("out", "SS"), ("back", "CC")]:
                for i in (1, len(fs) // 2, len(fs) - 2):
                    k = key + "/" + str(fs[i]["tick"])
                    views[k] = (qs[i], 1)
        poses = page.evaluate(
            """async()=>{const t=await import('/frontline-tour.js'),s=view.scene;return {pump:t.crewView('tideglass-works',s),arm:t.machineLog('tideglass-works',s)}}"""
        )
        poses["passage"] = {"x": 3, "y": 0, "z": -37, "yaw": math.pi + 0.146}
        for site, pose in poses.items():
            for zoom in (1, 2):
                cam = {
                    "id": "observer",
                    "team": "cyan",
                    "modelId": "wayfinder",
                    "x": pose["x"],
                    "y": 4.55 if site == "passage" and zoom == 2 else pose.get("y", 0),
                    "z": pose["z"],
                    "yaw": pose["yaw"],
                    "crouching": zoom == 2 and site != "passage",
                    "grounded": True,
                }
                views[f"{site}-guide/{zoom}x"] = (
                    dict(camera=cam, actors=[], target="rival", timeMs=4500),
                    zoom,
                )
        for key, (q, zoom) in views.items():
            name = key.replace("/", "_") + ".png"
            original(page, q, zoom).save(photos / name, compress_level=1)
            preview[key] = dict(
                filename=name, zoom=zoom, camera=q["camera"], target=q["actors"][0] if q["actors"] else None
            )
        for site in ART:
            page.evaluate("k=>omitFlaskRelief(k)", site)
            for key, (q, zoom) in views.items():
                if not key.startswith(site):
                    continue
                ref = photos / preview[key]["filename"]
                with Image.open(ref) as im:
                    diff = ImageChops.difference(im, original(page, q, zoom))
                box = diff.getbbox()
                px = sum(v != (0, 0, 0) for v in diff.crop(box).getdata()) if box else 0
                preview[key]["relief"] = dict(pixels=px, box=box)
        page.evaluate('()=>omitFlaskRelief("")')
        test = next(iter(views))
        q, z = views[test]
        with Image.open(photos / preview[test]["filename"]) as im:
            if ImageChops.difference(im, original(page, q, z)).getbbox():
                raise RuntimeError("Equipment restore changed the natural image.")
    write(
        out / (mode + "-edges.json"),
        dict(revision=native["revision"], observations=observed, gallery=preview, taggedFaces=assets),
    )
    print("equipment", edition, mode, sum(map(len, observed.values())), flush=True)


def race_cases(page, rounds):
    inputs = {}
    info = {}
    for assignment, seq in rounds.items():
        if [r["tick"] for r in seq] != list(range(61)):
            raise RuntimeError("Expected native C2/A6 ticks 0 to 60.")
        interp = page.evaluate(REMOTE, seq)
        for camid, rival in [("c2", "a6"), ("a6", "c2")]:
            for f in seq:
                t = f["tick"]
                actual = f[camid]
                dst = f[rival]
                sample = interp[str(t)][rival]
                yaw = math.atan2(dst["x"] - actual["x"], dst["z"] - actual["z"])
                for framing in ("aim", "travel"):
                    for model in ("native", "20Hz"):
                        # Native movement has no rig pose; use the identical measured
                        # client gait for the true-foot and interpolated-foot comparison.
                        visible = (
                            sample
                            if model == "20Hz"
                            else {**sample, "x": dst["x"], "y": dst["y"], "z": dst["z"], "yaw": dst["yaw"]}
                        )
                        cam = {**actual, "yaw": yaw if framing == "aim" else actual["yaw"]}
                        k = f"{assignment}/{camid}/{framing}/{model}/{t}"
                        inputs[k] = dict(
                            camera=cam, actors=[visible], target=rival, timeMs=4500 + t * 1000 / 60
                        )
                        info[k] = dict(
                            assignment=assignment,
                            observer=camid,
                            target=rival,
                            framing=framing,
                            presentation=model,
                            tick=t,
                            nativeSight=f[camid + "Sight"],
                            nativePulse=f[camid + "Pulse"],
                        )
    return inputs, info


def capture_race(url, w, edition, mode, photos_only=False):
    source = load(w / (edition + "-race.json"))
    out = w / edition
    out.mkdir(exist_ok=True)
    photos = out / "race-photos" / mode
    photos.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
    ) as br:
        page = open_page(br, url, mode, source["revision"])
        qs, info = race_cases(page, source["rounds"])
        keys = list(qs)
        rows = {}
        pictures = {}
        if photos_only:
            existing = load(out / (mode + "-race.json"))
            assert existing["revision"] == source["revision"] and existing["frames"] == info
            rows = existing["observations"]
        else:
            for i in range(0, len(keys), 16):
                batch = keys[i : i + 16]
                rows.update(zip(batch, read_query(page, [qs[k] for k in batch]), strict=True))
        groups = {}
        for k, v in rows.items():
            groups.setdefault(k.rsplit("/", 1)[0], []).append((info[k]["tick"], v))
        for group, seq in groups.items():
            assign, cam, framing, model = group.split("/")
            if model != "20Hz":
                continue
            first = next((t for t, r in seq if r["onBody"]), None)
            ticks = {0, 9, 10, 13, 14, 34, 35} if framing == "aim" else {14}
            if framing == "aim" and first is not None:
                ticks.update([max(0, first - 1), first])
            for t in sorted(ticks):
                k = group + "/" + str(t)
                name = k.replace("/", "_") + ".png"
                original(page, qs[k]).save(photos / name, compress_level=1)
                pictures[k] = dict(
                    filename=name, camera=qs[k]["camera"], actor=qs[k]["actors"][0], firstBodyColour=first == t
                )
    write(
        out / (mode + "-race.json"),
        dict(revision=source["revision"], observations=rows, frames=info, gallery=pictures),
    )
    print("race", edition, mode, len(rows), flush=True)


def prepare_race(path, w, edition):
    raw = load(path)
    native = load(w / (edition + "-edge.json"))
    assert raw["mapRevision"] == native["revision"] and raw["tickRate"] == 60
    by = {}
    for a in raw["assignments"]:
        label = "c2" + a["cyanMark"] + "-a6" + a["amberMark"]
        seq = by[label] = []
        for row in a["samples"]:
            f = {"tick": row["tick"]}
            for team, id, other, direction in [
                ("cyan", "c2", "amber", "cyanToAmber"),
                ("amber", "a6", "cyan", "amberToCyan"),
            ]:
                v = row[team]
                target = row[other]
                ray = row[direction]
                assert v["id"] == id and v["model"] == "fitter" and not v["crouching"]
                assert (
                    abs(
                        math.remainder(
                            math.atan2(target["x"] - v["x"], target["z"] - v["z"]) - ray["aimYaw"], 2 * math.pi
                        )
                    )
                    < 1e-12
                )
                f[id] = {
                    **v,
                    "modelId": v["model"],
                    "activeSlot": v.get("activeSlot", 19),
                    "pulseSequence": 0,
                    "wallContactSequence": 0,
                }
                f[id + "Sight"] = ray["torsoSight"]
                f[id + "Pulse"] = ray["pulseReaches"]
            seq.append(f)
    write(w / (edition + "-race.json"), dict(revision=native["revision"], rounds=by))
    target = w / (edition + "-contact.json")
    if target.resolve() != path.resolve():
        shutil.copyfile(path, target)


def onset(values):
    indices = [t for t, v in enumerate(values) if v]
    windows = []
    for t in indices:
        if windows and windows[-1][1] == t - 1:
            windows[-1][1] = t
        else:
            windows.append([t, t])
    return dict(
        first=indices[0] if indices else None,
        firstThree=next((a for a, b in windows if b - a >= 2), None),
        windows=windows,
        positiveTicks=len(indices),
    )


def seal(w):
    out = w / "sealed"
    src = out / "source"
    imgs = out / "photos"
    inputs = out / "inputs"
    for d in (src, imgs, inputs):
        d.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    for f in ["coalclay_motion_check.py", "flaskline_check.py"]:
        shutil.copyfile(here / f, src / f)
    shutil.copyfile(probe_path(), src / "probe.js")
    csrc = src / "FlasklineMotion"
    csrc.mkdir(exist_ok=True)
    for f in ["Program.cs", "FlasklineMotion.csproj"]:
        shutil.copyfile(here / "FlasklineMotion" / f, csrc / f)

    def archive(path, obj):
        path.write_bytes(gzip.compress(json.dumps(obj, separators=(",", ":")).encode(), mtime=0))

    def save_image(im, style):
        bf = BytesIO()
        im.save(bf, format="PNG", compress_level=4)
        data = bf.getvalue()
        file = "photos/" + style + "-" + hashlib.sha256(data).hexdigest()[:20] + ".png"
        if not (out / file).exists():
            (out / file).write_bytes(data)
        return file

    natives = {e: load(w / (e + "-edge.json")) for e in ("before", "after")}
    contacts = {e: load(w / (e + "-contact.json")) for e in ("before", "after")}
    if (
        natives["before"]["routes"] != natives["after"]["routes"]
        or contacts["before"]["assignments"] != contacts["after"]["assignments"]
    ):
        raise RuntimeError("Native walking/aim fixtures changed: samples cannot be paired as equivalent.")
    for e in ("before", "after"):
        archive(inputs / (e + "-edge.json.gz"), natives[e])
        shutil.copyfile(w / (e + "-contact.json"), inputs / (e + "-tideglass-contact.json"))
    original = {
        r["lane"] + "/" + r["dir"] + "/" + r["posture"]: r["frames"] for r in natives["before"]["routes"]
    }
    diag = {}
    events = {}
    totals = {"race": {}, "edges": {}}
    edge = {}
    photos = []
    changes = []
    bad = []
    num = 0
    for mode in MODES:
        diag[mode] = {}
        events[mode] = {}
        edge[mode] = {}
        for part in ("race", "edges"):
            before, after = [load(w / e / (mode + "-" + part + ".json")) for e in ("before", "after")]
            b = before["observations"]
            a = after["observations"]
            if part == "race":
                cols = [(k, b[k], a[k]) for k in b]
            else:
                cols = [
                    (k + "/" + str(f["tick"]), old, new)
                    for k, fs in original.items()
                    for f, old, new in zip(fs, b[k], a[k], strict=True)
                ]
            counts = dict(samples=len(cols), offscreen=0, fullyHiddenOnscreen=0, partial=0, clear=0)
            for k, old, new in cols:
                cutoff = [z for z in ["bodyHash", "colourSupportHash", "colourDeltaHash"] if old[z] != new[z]]
                if cutoff:
                    changes.append(
                        dict(
                            case=part, mode=mode, k=k, fields=cutoff, before=old["onBody"], after=new["onBody"]
                        )
                    )
                if "bodyHash" in cutoff or (old["onBody"] and not new["onBody"]):
                    bad.append([part, mode, k])
                typ = (
                    "offscreen"
                    if not new["unobstructed"]
                    else (
                        "fullyHiddenOnscreen"
                        if not new["body"]
                        else ("clear" if new["body"] == new["unobstructed"] else "partial")
                    )
                )
                counts[typ] += 1
                value = dict(
                    before={z: v for z, v in old.items() if z != "box"},
                    after={z: v for z, v in new.items() if z != "box"},
                )
                if part == "race":
                    diag[mode][k] = dict(**after["frames"][k], **value)
                else:
                    edge[mode][k] = value
            num += len(cols)
            totals[part][mode] = counts
            if part == "race":
                groups = {k.rsplit("/", 1)[0] for k in b}
                for g in sorted(groups):
                    rows = [diag[mode][g + "/" + str(t)] for t in range(61)]
                    events[mode][g] = dict(
                        nativeSight=onset([v["nativeSight"] for v in rows]),
                        nativePulse=onset([v["nativePulse"] for v in rows]),
                        before=onset([v["before"]["onBody"] for v in rows]),
                        after=onset([v["after"]["onBody"] for v in rows]),
                        visible=[v["after"]["onBody"] for v in rows],
                        unobstructed=[v["after"]["unobstructed"] for v in rows],
                    )
            for k, record in after["gallery"].items():
                prior = before["gallery"][k]
                assert record["camera"] == prior["camera"]
                if part == "race":
                    observed = a[k]
                    g = k.rsplit("/", 1)[0]
                    t = after["frames"][k]["tick"]
                    item = dict(
                        mode=mode,
                        key=k,
                        family=part,
                        first=record["firstBodyColour"],
                        tick=t,
                        box=observed["box"],
                        body=observed["body"],
                        onBody=observed["onBody"],
                        actor=record["actor"],
                        camera=record["camera"],
                        files={},
                    )
                    # One full photo on either side of the native tick-14 transition per observer.
                    # The other mark assignment and every measured display keep native-resolution crops.
                    full = "/aim/" in g and (
                        mode == "360-on"
                        and t in (0, 9, 10, 13, 14, 34, 35)
                        or mode == "800-off"
                        and g.startswith("c2A-a6B/")
                        and t in (13, 14, 34, 35)
                    )
                else:
                    item = dict(
                        mode=mode,
                        key=k,
                        family=part,
                        relief=dict(before=prior["relief"], after=record["relief"]),
                        camera=record["camera"],
                        target=record["target"],
                        zoom=record["zoom"],
                        files={},
                    )
                    full = mode == "360-on" and (
                        k.endswith("guide/1x")
                        or (
                            k.startswith(("arm-west/out", "pump-south/out"))
                            and record["target"]
                            and int(k.split("/")[-1])
                            == original[k.rsplit("/", 1)[0]][len(original[k.rsplit("/", 1)[0]]) // 2]["tick"]
                        )
                    )
                for e, rec in [("before", prior), ("after", record)]:
                    paths = {}
                    fn = w / e / (("race" if part == "race" else "edge") + "-photos") / mode / rec["filename"]
                    with Image.open(fn) as pic:
                        boxes = {}
                        if part == "race" and observed["box"]:
                            x, y, dx, dy = observed["box"]
                            boxes["actor"] = (x, y, x + dx, y + dy)
                        elif part == "edges":
                            if record["relief"]["box"]:
                                boxes["mark"] = record["relief"]["box"]
                            if record["target"]:
                                tr, t = k.rsplit("/", 1)
                                idx = next(i for i, row in enumerate(original[tr]) if row["tick"] == int(t))
                                x, y, dx, dy = a[tr][idx]["box"]
                                boxes["actor"] = (x, y, x + dx, y + dy)
                        for name, (l, top, r, bt) in boxes.items():
                            rect = (
                                max(0, l - 6),
                                max(0, top - 6),
                                min(pic.width, r + 6),
                                min(pic.height, bt + 6),
                            )
                            paths[name] = dict(file=save_image(pic.crop(rect), name), box=rect)
                        if full:
                            paths["full"] = save_image(pic, "full")
                    item["files"][e] = paths
                photos.append(item)
    archive(inputs / "race-samples.json.gz", diag)
    archive(inputs / "edge-samples.json.gz", edge)
    write(
        out / "photos.json",
        dict(
            records=photos,
            method="Paired unmarked native photographs. Player crops use the depth-cleared on-screen reference bounds, plus six pixels; this also preserves the background at poses where the actor is fully covered. Material crops use the exact changed visual area from omitting only the named features.",
        ),
    )
    receipt = dict(
        world="tideglass-works",
        revisions={e: natives[e]["revision"] for e in natives},
        serverHashes={e: natives[e]["serverSha256"] for e in natives},
        pairedComparisons=num,
        nativeMatched=True,
        totals=totals,
        changes=changes,
        changedBodyOrLostPlayer=bad,
        race=events,
        bodyModels=dict(race="fitter", equipment="wayfinder"),
        mainBridge=natives["after"]["mainBridge"],
        totalWalkSurfaces=len(natives["after"]["surfaces"]),
        gallery="photos.json",
        raceSamples="inputs/race-samples.json.gz",
        edgeSamples="inputs/edge-samples.json.gz",
        methods=[
            "The paired standing Fitter race is native C2 versus A6 only. Both assignments are sampled each tick 0 to 60 at 60 Hz, with the native local observer, twice at each of the two headings: centre-aimed or unchanged movement yaw. The native-remote view uses authoritative remote feet/yaw and the same client-sampled gait as the 20 Hz view. The latter uses the release RivalMotion with on-time remote observations every third tick; this is a local delivery simulation, not a network latency measurement.",
            "Server torso sight and pulse are independently measured by the native race runner. On-screen colour is the intersection of the original body-only alpha mask and the natural RGB change produced by suppressing the rival body while retaining its boot shadow. A model can be partially visible while the native torso is blocked. Offscreen explicitly means no visible unoccluded model in this viewport.",
            "The 32 separate Wayfinder site walks cover both faces of the existing pump and arm, both travel directions and four stance pairs. Camera positions are integrated with the selected server at 60 Hz and sampled in 25 cm steps. The three historical gauge-walk surfaces and the three main frontline bridge surfaces are retained.",
        ],
    )
    write(out / "flaskline-sight.json", receipt)
    print(
        "paired",
        num,
        "different",
        len(changes),
        "alpha/lost cases",
        len(bad),
        "photos",
        len(photos),
        flush=True,
    )
    if bad:
        raise RuntimeError("Silhouette regression or previously coloured player disappeared.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before_url")
    ap.add_argument("after_url")
    ap.add_argument("before_publication", type=Path)
    ap.add_argument("after_publication", type=Path)
    ap.add_argument("contact_dir", type=Path)
    ap.add_argument("work", type=Path)
    a = ap.parse_args()
    w = a.work.resolve()
    w.mkdir(exist_ok=True, parents=True)
    builds = [("before", a.before_url, a.before_publication), ("after", a.after_url, a.after_publication)]
    for e, url, p in builds:
        native(p, w, e)
        prepare_race(a.contact_dir / (e + "-tideglass-contact.json"), w, e)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [
            pool.submit(fn, url, w, e, m)
            for fn in (capture_race, capture_edges)
            for e, url, p in builds
            for m in MODES
        ]
        for j in jobs:
            j.result()
    seal(w)


if __name__ == "__main__":
    main()
