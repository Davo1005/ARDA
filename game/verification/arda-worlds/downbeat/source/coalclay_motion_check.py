"""Compare moving Coalclay cover in two isolated publications with the original WebGL body and native movement."""

import argparse
import base64
import concurrent.futures
import gzip
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

MODES = {"360-on": (360, 204, True), "360-off": (360, 204, False), "800-off": (800, 450, False)}
OPEN = """async () => {
  const {ArenaView}=await import('/arena.js'), {eyeHeight}=await import('/movement-stance.js');
  const c=document.createElement('canvas'); document.body.replaceChildren(c);
  window.view=new ArenaView(c); window.boardingEyeHeight=eyeHeight;
  const arena=await(await fetch('/api/arena?world=gyumri')).json(); await view.setArena(arena);
  if (!view.depot?.gl || arena.world!=='gyumri') throw Error('Coalclay WebGL unavailable');
  return arena.mapRevision;
}"""
SAMPLE = """async q=>{
  const r=stepSample(q),offset=v=>Math.floor(v/256);
  const id=new Set(r.v.map(offset)),rgb=r.rgb.filter(v=>id.has(offset(v)));
  async function hash(a){const b=new Uint32Array(a),h=await crypto.subtle.digest('SHA-256',b.buffer);
    return [...new Uint8Array(h)].map(n=>n.toString(16).padStart(2,'0')).join('');}
  return {body:r.v.length,unobstructed:r.c,alpha:r.alpha,onBody:rgb.length,
    onBodyDelta:rgb.reduce((s,p)=>s+p%256,0),offBody:r.colorPixels-rgb.length,
    bodyHash:await hash(r.v),colourSupportHash:await hash(rgb.map(offset)),
    colourDeltaHash:await hash(rgb),box:r.box};
}"""
PHOTO = """q=>{const r=stepSample(q,true);return {image:r.image,body:r.v,box:r.box}}"""


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", "utf8")


def load(path):
    return json.loads(path.read_bytes())


def native(publication, work, edition):
    source = Path(__file__).resolve().parent / "CoalclayMotion"
    folder = work / (edition + "-bin")
    subprocess.run(
        [
            "dotnet",
            "build",
            str(source / "CoalclayMotion.csproj"),
            "-p:ArenaPublication=" + str(publication.resolve()),
            "--artifacts-path",
            str(work / ("build-" + edition)),
            "-o",
            str(folder),
            "--nologo",
            "-v:q",
        ],
        check=True,
    )
    subprocess.run(
        [
            "dotnet",
            str(folder / "BotNavigationChecks.dll"),
            str(publication.resolve()),
            str(work / (edition + "-native.json")),
        ],
        check=True,
    )


def probe_path():
    qa = Path(__file__).resolve().parent
    local = qa / "probe.js"
    return local if local.exists() else qa.parent / "verification/arda-worlds/postbell/source/probe.js"


def cases(native_data):
    return {f"{route['lane']}/{route['dir']}/{route['posture']}": route for route in native_data["routes"]}


def frame_input(frame):
    return dict(
        timeMs=4500 + 1000 * frame["tick"] / 60, camera=frame["camera"], actors=[frame["actor"]], target="rival"
    )


def capture(url, native_data, work, edition, mode, photos=False):
    from io import BytesIO
    from PIL import Image

    width, height, smooth = MODES[mode]
    folder = work / edition
    folder.mkdir(parents=True, exist_ok=True)
    data = load(folder / (mode + ".json")) if photos else {}
    reference = load(work / "before" / (mode + ".json")) if photos else {}
    with sync_playwright() as pw, pw.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
    ) as browser:
        p = browser.new_page(viewport=dict(width=width, height=height))
        p.goto(url.rstrip("/") + "/health")
        revision = p.evaluate(OPEN)
        if revision != native_data["revision"]:
            raise RuntimeError("Native publication and browser map differ")
        p.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        p.evaluate("src => { window.motionSample = (0,eval)(src); }", SAMPLE)
        for key, route in cases(native_data).items():
            frames = route["frames"]
            inputs = [frame_input(f) for f in frames]
            if photos:
                # Include both broad faces, entry and return. One posture per direction captures
                # standing and crouched transitions with corresponding paired trials in the data.
                lane, direction, posture = key.split("/")
                if mode == "360-off" or (direction, posture) not in [("out", "SS"), ("back", "CC")]:
                    continue
                measured = data[key]
                original = reference[key]
                fraction = lambda r: r["body"] / r["unobstructed"]
                chosen = {
                    "most-screened": min(range(len(frames)), key=lambda i: fraction(original[i])),
                    "edge": min(range(len(frames)), key=lambda i: abs(fraction(original[i]) - 0.5)),
                    "most-exposed": max(range(len(frames)), key=lambda i: fraction(original[i])),
                }
                for label, i in chosen.items():
                    n = f"{mode}-{lane}-{direction}-{posture}-{label}"
                    raw = p.evaluate(PHOTO, inputs[i])
                    im = Image.open(BytesIO(base64.b64decode(raw["image"]))).convert("RGB")
                    x, y, dx, dy = raw["box"]
                    rect = (max(0, x - 5), max(0, y - 5), min(width, x + dx + 5), min(height, y + dy + 5))
                    out = folder / "photos"
                    out.mkdir(exist_ok=True)
                    im.crop(rect).save(out / (n + ".png"), optimize=True)
                    if label == "edge" and mode == "360-on":
                        im.save(out / (n + "-full.png"), optimize=True)
                    measured[i].setdefault("photos", []).append(
                        dict(
                            label=label,
                            file=n + ".png",
                            full=n + "-full.png" if (out / (n + "-full.png")).exists() else None,
                            box=rect,
                        )
                    )
            else:
                points = []
                for i in range(0, len(inputs), 16):
                    rows = p.evaluate(
                        "async qs=>{const out=[];for(const q of qs)out.push(await motionSample(q));return out}",
                        inputs[i : i + 16],
                    )
                    points.extend(rows)
                data[key] = points
            if len(data) % 8 == 0 and not photos:
                write(folder / (mode + ".json"), data)
        write(folder / (mode + ("-photos" if photos else "") + ".json"), data)
    print(edition, mode, "photos" if photos else "masks", sum(map(len, data.values())), flush=True)


def markings(url, native_data, work, edition):
    """Attribute real moving-view pixels to the two new enamel materials on the existing faces."""
    from io import BytesIO
    from PIL import Image, ImageChops

    w, h, sm = MODES["360-on"]
    folder = work / edition / "marks"
    folder.mkdir(parents=True, exist_ok=True)
    trials = {}
    for key, route in cases(native_data).items():
        lane, direction, posture = key.split("/")
        if not lane.startswith(("van-", "bank-")) or (direction, posture) not in [
            ("out", "SS"),
            ("back", "CC"),
        ]:
            continue
        frames = route["frames"]
        for i in (1, len(frames) // 3, len(frames) * 2 // 3, len(frames) - 2):
            trials[key + "/" + str(frames[i]["tick"])] = frames[i]
    with sync_playwright() as pw, pw.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
    ) as br:
        p = br.new_page(viewport=dict(width=w, height=h))
        p.goto(url.rstrip("/") + "/health")
        assert p.evaluate(OPEN) == native_data["revision"]
        p.evaluate(probe_path().read_text("utf-8-sig"), dict(width=w, height=h, smooth=sm))
        p.evaluate("""()=>{const s=view.scene;const ids=new Set(['frontline-salvage','frontline-foundry']);
            const mats=new Set(['kilnWing','kilnCrest']);window.kilnMasks=()=>{
            const meshes=s.meshes.map(m=>ids.has(m.id)?{...m,faces:m.faces.filter(f=>!mats.has(f.material))}:m);
            view.depot.setScene({...s,meshes},'gyumri');return s.meshes.reduce((n,m,i)=>n+m.faces.length-meshes[i].faces.length,0)};
            window.kilnRestore=()=>view.depot.setScene(s,'gyumri');}""")

        def get(f):
            raw = p.evaluate("q=>stepPhoto(q)", frame_input(f))
            return Image.open(BytesIO(base64.b64decode(raw))).convert("RGB")

        normal = {key: get(f) for key, f in trials.items()}
        removed = p.evaluate("()=>kilnMasks()")
        counts = {}
        for key, f in trials.items():
            image = normal[key]
            delta = ImageChops.difference(image, get(f))
            bbox = delta.getbbox()
            nonzero = 0 if bbox is None else sum(pix != (0, 0, 0) for pix in delta.crop(bbox).getdata())
            counts[key] = dict(pixels=nonzero, box=bbox, camera=f["camera"], target=f["actor"])
            image.save(folder / (key.replace("/", "-") + ".png"), optimize=True)
        p.evaluate("()=>kilnRestore()")
        for key in (next(iter(trials)), next(reversed(trials))):
            if ImageChops.difference(normal[key], get(trials[key])).getbbox():
                raise RuntimeError("Unstable restored equipment photo")
    write(
        work / edition / "marks.json",
        dict(removedFaces=removed, rows=counts, mode="360-on", materials=["kilnWing", "kilnCrest"]),
    )
    print("moving stamped surfaces", edition, removed, max(r["pixels"] for r in counts.values()), flush=True)


def check_contrast(before_url, after_url, work):
    """Repeat any change in natural colour support and swap each revised prop independently."""
    reports = []
    ns = cases(load(work / "before-native.json"))
    assets = ("frontline-salvage", "frontline-foundry")
    for mode, (width, height, smooth) in MODES.items():
        prior, final = [load(work / e / (mode + ".json")) for e in ("before", "after")]
        chosen = [
            (k, i)
            for k, rows in prior.items()
            for i, r in enumerate(rows)
            if r["colourSupportHash"] != final[k][i]["colourSupportHash"]
        ]
        if not chosen:
            continue
        with sync_playwright() as pw, pw.chromium.launch(
            channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
        ) as br:
            pages = []
            for url in (before_url, after_url):
                p = br.new_page(viewport=dict(width=width, height=height))
                p.goto(url.rstrip("/") + "/health")
                p.evaluate(OPEN)
                p.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
                pages.append(p)
            original = pages[0].evaluate("ids=>view.scene.meshes.filter(m=>ids.includes(m.id))", list(assets))
            assert len(original) == 2

            def read_values(p, q):
                data = p.evaluate("q=>{const r=stepSample(q);return {alpha:r.v,rgb:r.rgb}}", q)
                return [{n // 256: n % 256 for n in data[k]} for k in ("alpha", "rgb")]

            apply = """([meshes,ids])=>{const s=view.scene;view.depot.setScene({...s,meshes:s.meshes.map(m=>ids.includes(m.id)?meshes.find(v=>v.id===m.id):m)},'gyumri')}"""
            for key, i in chosen:
                f = ns[key]["frames"][i]
                q = frame_input(f)
                base = read_values(pages[0], q)
                new = read_values(pages[1], q)
                if base != read_values(pages[0], q) or new != read_values(pages[1], q):
                    raise RuntimeError("Unstable target support in repeated capture")
                if base[0] != new[0]:
                    raise RuntimeError("Silhouette changed at a contrast witness")
                changed = [j for j in base[0] if bool(base[1].get(j, 0)) != bool(new[1].get(j, 0))]
                probes = {}
                for category, ids in [
                    ("originalTruck", [assets[0]]),
                    ("originalBank", [assets[1]]),
                    ("originalBoth", list(assets)),
                ]:
                    pages[1].evaluate(apply, [original, ids])
                    test = read_values(pages[1], q)
                    probes[category] = [test[1].get(j, 0) for j in changed]
                pages[1].evaluate('()=>view.depot.setScene(view.scene,"gyumri")')
                restored = read_values(pages[1], q)
                if restored != new:
                    raise RuntimeError("Restored final pixels changed")
                reports.append(
                    dict(
                        display=mode,
                        track=key,
                        tick=f["tick"],
                        pixels=[
                            dict(
                                x=j % width,
                                y=j // width,
                                alpha=base[0][j],
                                priorContrast=base[1].get(j, 0),
                                finalContrast=new[1].get(j, 0),
                            )
                            for j in changed
                        ],
                        independentRestorations=probes,
                    )
                )
    write(
        work / "contrast.json",
        dict(
            cases=reports,
            method="Repeated each real frame twice on both builds. Swap only the named mesh with its original geometry from the reference game, preserving the final lights, materials and transforms. Each component is the maximum natural RGB channel difference produced by the actor body with its original boot shadows in both passes.",
        ),
    )


def seal(w):
    sealed = w / "sealed"
    sealed.mkdir(parents=True, exist_ok=True)
    store = sealed / "photos"
    store.mkdir(exist_ok=True)
    inputs = sealed / "inputs"
    inputs.mkdir(exist_ok=True)
    source = sealed / "source"
    source.mkdir(exist_ok=True)
    here = Path(__file__).resolve()
    shutil.copyfile(here, source / here.name)
    shutil.copyfile(probe_path(), source / "probe.js")
    for file in ("CoalclayMotion.csproj", "Program.cs"):
        dst = source / "CoalclayMotion" / file
        dst.parent.mkdir(exist_ok=True)
        shutil.copyfile(here.parent / "CoalclayMotion" / file, dst)
    base, final = [load(w / (e + "-native.json")) for e in ("before", "after")]
    native_match = base["routes"] == final["routes"]
    if not native_match:
        raise RuntimeError(
            "Native paths or pulse lines differ; pixel observations cannot be paired by frame index."
        )

    def archive(name, data):
        raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
        (inputs / name).write_bytes(gzip.compress(raw, mtime=0))

    archive("before-native.json.gz", base)
    archive("after-native.json.gz", final)
    summaries = {}
    records = {}
    image_index = []
    changes = []
    totals = {}
    lost_poses = []
    for mode in MODES:
        summaries[mode] = {}
        records[mode] = {}
        a, b = [load(w / e / (mode + "-photos.json")) for e in ("before", "after")]
        for key, old in a.items():
            new = b[key]
            rows = cases(final)[key]["frames"]
            rec = []
            summaries[mode][key] = {}
            assert len(old) == len(new) == len(rows)
            for e, measured in [("before", old), ("after", new)]:
                fractions = [r["body"] / r["unobstructed"] for r in measured]
                summaries[mode][key][e] = dict(
                    hidden=fractions.count(0),
                    partial=sum(0 < x < 1 for x in fractions),
                    clear=fractions.count(1),
                    minFraction=min(fractions),
                    maxFraction=max(fractions),
                    firstBodyTick=next((f["tick"] for f, r in zip(rows, measured) if r["onBody"]), None),
                    firstClearTorsoTick=next((f["tick"] for f in rows if f["pulseReaches"]), None),
                )
            if not any(0 < r["body"] < r["unobstructed"] for r in old) or not any(
                r["body"] > 0.8 * r["unobstructed"] for r in old
            ):
                raise RuntimeError("No usable cover edge and exposed control on " + key)
            if not any(not f["pulseReaches"] for f in rows) or not any(f["pulseReaches"] for f in rows):
                raise RuntimeError("Expected both native cover and exposure on " + key)
            for f, r, s in zip(rows, old, new):
                if r["onBody"] and not s["onBody"]:
                    lost_poses.append([mode, key, f["tick"]])
                different = [k for k in ("bodyHash", "colourSupportHash", "colourDeltaHash") if r[k] != s[k]]
                if different:
                    changes.append(
                        dict(
                            mode=mode,
                            track=key,
                            tick=f["tick"],
                            fields=different,
                            before=[r["body"], r["onBody"], r["onBodyDelta"]],
                            after=[s["body"], s["onBody"], s["onBodyDelta"]],
                        )
                    )
                for ph, ps in zip(r.get("photos", []), s.get("photos", [])):
                    locations = {}
                    for edition, image in [("before", ph), ("after", ps)]:
                        loc = {}
                        for category in ("file", "full"):
                            if image[category]:
                                pp = w / edition / "photos" / image[category]
                                raw = pp.read_bytes()
                                dest = "photos/" + hashlib.sha256(raw).hexdigest()[:20] + ".png"
                                if not (sealed / dest).exists():
                                    (sealed / dest).write_bytes(raw)
                                loc[category] = dest
                        locations[edition] = loc
                    image_index.append(
                        dict(
                            mode=mode,
                            track=key,
                            tick=f["tick"],
                            label=ph["label"],
                            box=ph["box"],
                            visiblePixels=r["body"],
                            unobstructedPixels=r["unobstructed"],
                            camera=f["camera"],
                            target=f["actor"],
                            files=locations,
                        )
                    )
                rec.append(
                    dict(
                        tick=f["tick"],
                        distance=round(f["distance"], 4),
                        pulseReaches=f["pulseReaches"],
                        before={k: v for k, v in r.items() if k not in ("photos", "box")},
                        after={k: v for k, v in s.items() if k not in ("photos", "box")},
                    )
                )
            records[mode][key] = rec
        totals[mode] = {}
        for e in ("before", "after"):
            metrics = [record[e] for route in records[mode].values() for record in route]
            totals[mode][e] = dict(
                samples=len(metrics),
                fullyHidden=sum(not r["body"] for r in metrics),
                partial=sum(0 < r["body"] < r["unobstructed"] for r in metrics),
                clear=sum(r["body"] == r["unobstructed"] for r in metrics),
            )
    for name, data in [("frames.json.gz", records)]:
        archive(name, data)
    from PIL import Image

    art = {e: load(w / e / "marks.json") for e in ("before", "after")}
    artphotos = []
    for lane in ("van-west", "van-east", "bank-north", "bank-south"):
        for posture in ("SS", "CC"):
            keys = [k for k in art["after"]["rows"] if k.startswith(lane + "/") and "/" + posture + "/" in k]
            selected = max(keys, key=lambda k: art["after"]["rows"][k]["pixels"])
            box = art["after"]["rows"][selected]["box"] or art["before"]["rows"][selected]["box"]
            if not box:
                continue
            box = (max(0, box[0] - 6), max(0, box[1] - 6), min(360, box[2] + 6), min(204, box[3] + 6))
            paths = {}
            for e in ("before", "after"):
                fn = e + "-" + selected.replace("/", "-") + "-enamel.png"
                with Image.open(w / e / "marks" / (selected.replace("/", "-") + ".png")) as im:
                    im.crop(box).save(store / fn, optimize=True)
                paths[e] = "photos/" + fn
            artphotos.append(dict(trackTick=selected, box=box, files=paths))
    write(
        sealed / "moving-enamel.json",
        dict(
            editions=art,
            photos=artphotos,
            method="For four sampled moving cameras on each equipment face and in each tested direction, omit only the kilnWing and kilnCrest faces from the two existing props and count final 360-on natural RGB pixel changes. Restore original equipment and verify the first and last pictures exactly.",
        ),
    )
    shutil.copyfile(w / "contrast.json", sealed / "contrast.json")
    write(sealed / "photos.json", image_index)
    out = dict(
        world="gyumri",
        revisions=[base["revision"], final["revision"]],
        serverHashes=[base["serverSha256"], final["serverSha256"]],
        nativeMatched=native_match,
        paths=len(base["routes"]),
        comparisons=sum(len(rows) for tracks in records.values() for rows in tracks.values()),
        changed=changes,
        entirelyLostColourPoses=lost_poses,
        totals=totals,
        summaries=summaries,
        native=["inputs/before-native.json.gz", "inputs/after-native.json.gz"],
        frames="inputs/frames.json.gz",
        photos="photos.json",
        movingEnamel="moving-enamel.json",
        contrast="contrast.json",
        method="At 60 Hz a local observer physically walks the cover edge facing a stationary Wayfinder on the other side. Samples are taken every 0.20 m and at the endpoints. Each route is reversed with teams exchanged. Four observer/target stance pairs use normal eye height. Unobstructed clears geometry and other depth; occupied masks retain world depth and omit the boot shadows. Natural with/without-body controls preserve the same boot shadows. Full images are unmarked. Body colour can change with the backdrop: alpha hashes compare the silhouette independently. PulseReaches is a native aimed torso-line query, not a live firing event.",
    )
    write(sealed / "coalclay-motion.json", out)
    print(
        "paired frames",
        out["comparisons"],
        "changed",
        len(changes),
        "native identical",
        native_match,
        flush=True,
    )
    if lost_poses or any("bodyHash" in r["fields"] for r in changes):
        raise SystemExit("Motion or depth-mask regression")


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
    editions = [("before", a.before_url, a.before_publication), ("after", a.after_url, a.after_publication)]
    for e, u, p in editions:
        native(p, w, e)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for photos in (False, True):
            jobs = [
                pool.submit(capture, u, load(w / (e + "-native.json")), w, e, m, photos)
                for e, u, p in editions
                for m in MODES
            ]
            for job in jobs:
                job.result()
        jobs = [pool.submit(markings, u, load(w / (e + "-native.json")), w, e) for e, u, p in editions]
        for job in jobs:
            job.result()
    check_contrast(a.before_url, a.after_url, w)
    seal(w)


if __name__ == "__main__":
    main()
