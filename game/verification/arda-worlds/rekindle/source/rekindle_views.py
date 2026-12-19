"""Compare native Coalclay ramp choices, equipment walkbys and signed guide cameras."""

import argparse
import gzip
import hashlib
import json
import math
import shutil
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from coalclay_motion_check import (
    MODES,
    OPEN,
    SAMPLE,
    frame_input,
    load,
    native as cover_tracks,
    probe_path,
    write,
)
from eastwind_check import native as ramp_tracks
from flaskline_check import original, read_query


def packed(path, value):
    path.write_bytes(gzip.compress(json.dumps(value, separators=(",", ":")).encode(), mtime=0))


def approach_cases(page, edition, native_dir, ramp):
    with gzip.open(native_dir / f"{edition}-east-tracks.json.gz", "rt", encoding="utf8") as fp:
        tracks = json.load(fp)
    choices = load(native_dir / f"{edition}-coalclay-choices.json")
    headings = unpack(native_dir / f"{edition}-east-yaw.json.gz")
    if not tracks["mapRevision"] == choices["mapRevision"] == headings["mapRevision"] == ramp["revision"]:
        raise ValueError("Route and equipment fixtures belong to different worlds or editions.")
    yaw = {(p["id"], p["mode"]): p["yaw"] for p in headings["paths"]}
    continuation = {p["id"]: p for p in headings["automaticPostEntry"]}
    paths = {(p["id"], p["mode"]): p for p in tracks["paths"]}
    if len(paths) != 64:
        raise ValueError("Expected two routes for each of 16 seats and two marks.")
    fixed = {
        "east": ramp["coldKilns"][0]["actor"],
        "west": next(
            r
            for r in ramp["routes"]
            if r["lane"] == "south" and r["direction"] == "west" and r["posture"] == "SS"
        )["frames"][0]["actor"],
    }
    template = ramp["coldKilns"][0]["camera"]

    def placement(p, t, race):
        if race and p["mode"] == "auto" and t > p["deckTick"]:
            c = continuation[p["id"]]
            return c["samples"][t - c["startTick"]]
        return [*p["samples"][t][1:4], yaw[p["id"], p["mode"]][t]]

    def mover(p, t, name, race=False):
        x, y, z, facing = placement(p, t, race)
        return {
            **template,
            "id": name,
            "team": p["team"],
            "modelId": "fitter",
            "x": x,
            "y": y,
            "z": z,
            "yaw": facing,
            "isMoving": t > 0 and math.dist((x, y, z), placement(p, max(t - 1, 0), race)[:3]) > 1e-6,
        }

    cases = {}

    def add(path, t, opponent, label, metadata, race=False):
        camera = mover(path, t, "observer", race)
        dx, dz = opponent["x"] - camera["x"], opponent["z"] - camera["z"]
        for look, yaw in (("aim", math.atan2(dx, dz)), ("travel", camera["yaw"])):
            cases[label + "/" + look] = dict(
                tick=t,
                camera={**camera, "yaw": yaw},
                actor=opponent,
                distanceM=math.hypot(dx, dz),
                **metadata,
            )

    for (seat, mode), p in paths.items():
        s = p["samples"]
        low, high = p["rampTick"], p["deckTick"]
        events = {
            "toe": low,
            "half": min(range(low, high + 1), key=lambda t: abs(s[t][2] - 0.7)),
            "deck": high,
            "mark": p["markTick"],
        }
        if p.get("groundReturnTick") is not None:
            end = p["groundReturnTick"]
            events.update(
                descent=min(range(p["markTick"], end + 1), key=lambda t: abs(s[t][2] - 0.7)), ground=end
            )
        for event, tick in events.items():
            for side, target in fixed.items():
                actor = {**target, "team": "amber" if p["team"] == "cyan" else "cyan"}
                add(p, tick, actor, f"route/{seat}/{mode}/{event}/{side}-rival", {"surface": s[tick][4]})
    # Use the native pulse-free torso visibility windows; compare a moving opponent's model independently.
    combinations = {
        "westWest": ("auto", "auto"),
        "westEast": ("auto", "east"),
        "eastWest": ("east", "auto"),
        "eastEast": ("east", "east"),
    }
    gait = {}

    def moving_rival(p, t):
        key = (p["id"], p["mode"])
        if key not in gait:
            end = (
                p["markTick"]
                if p["mode"] == "east"
                else p["deckTick"] + len(continuation[p["id"]]["samples"]) - 1
            )
            rows = [placement(p, i, True) for i in range(end + 1)]
            gait[key] = page.evaluate(
                """async ({rows,base})=>{
              const {RivalMotion}=await import('/rival-motion.js'), motion=new RivalMotion();
              return rows.map(([x,y,z,yaw],i)=>{const time=4500+1000*i/60;
                if(i%3===0)motion.observe({...base,x,y,z,yaw,isMoving:i!==0},time);
                const pose=motion.sample(time);return [pose.walkPhase,pose.walkAmount];});
            }""",
                {"rows": rows, "base": mover(p, 0, "rival")},
            )
        phase, amount = gait[key][t]
        return {**mover(p, t, "rival", True), "walkPhase": phase, "walkAmount": amount}

    for pair in choices["pairs"]:
        if (pair["cyanId"], pair["amberId"]) not in (("c1-A", "a1-B"), ("c1-A", "a2-B"), ("c5-B", "a6-A")):
            continue
        for choice, (cm, am) in combinations.items():
            c, a = paths[pair["cyanId"], cm], paths[pair["amberId"], am]
            trial = pair["choices"][choice]
            ticks = {trial["throughTick"]}
            first = trial["firstMutualSightTick"]
            if first is not None:
                ticks.update((max(0, first - 1), first))
            for start, stop in trial["mutualWindows"]:
                ticks.update(t for t in (start - 1, start, stop, stop + 1) if 0 <= t <= trial["throughTick"])
            for t in sorted(ticks):
                for p, q in ((c, a), (a, c)):
                    target = moving_rival(q, t)
                    add(
                        p,
                        t,
                        target,
                        f"race/{c['id']}_{a['id']}/{choice}/{p['team']}/{t}",
                        {
                            "firstMutual": t == first,
                            "nativeTorsoSight": t == first
                            or any(start <= t <= stop for start, stop in trial["mutualWindows"]),
                        },
                        True,
                    )
    return cases


GUIDES = """async()=>{const t=await import('/frontline-tour.js'),w='gyumri',s=view.scene;
const stops=[...t.frontlineStops(w,s),t.returnCrossing(w,s),t.districtView(w)];
for(const key of ['crewView','machineLog','coverView']){
 const stop=t[key](w,s); stops.push({...stop,lowPanel:key!=='coverView'});
 if(stop.alternate)stops.push(stop.alternate);
}return stops;}"""


def capture(url, work, native_dir, edition, mode):
    folder = work / edition / mode
    folder.mkdir(exist_ok=True, parents=True)
    ramp, cover = [load(work / k / f"{edition}-native.json") for k in ("ramps", "cover")]
    if ramp["revision"] != cover["revision"] or ramp["serverSha256"] != cover["serverSha256"]:
        raise ValueError("Native replay publications differ.")
    cases = {}
    for site, fixture in (("ramp", ramp), ("cover", cover)):
        for path in fixture["routes"]:
            group = "/".join((site, path["lane"], path.get("dir", path.get("direction")), path["posture"]))
            for f in path["frames"]:
                cases[f"{group}/{f['tick']}"] = f
    for f in ramp["coldKilns"]:
        cases["cold/" + f["posture"]] = f
    width, height, smooth = MODES[mode]
    with sync_playwright() as pw, pw.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
    ) as br:
        page = br.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        if page.evaluate(OPEN) != ramp["revision"]:
            raise ValueError("Browser and server map differ")
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>window.readBody=(0,eval)(src)", SAMPLE)
        driver = page.evaluate("""()=>{const g=view.depot.gl,e=g.getExtension('WEBGL_debug_renderer_info');
        return g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER);}""")
        cases.update(approach_cases(page, edition, native_dir, ramp))
        groups = defaultdict(list)
        for key, frame in cases.items():
            groups[json.dumps(frame_input(frame), sort_keys=True, separators=(",", ":"))].append(key)
        bundles = list(groups.values())
        rows = {}
        for i in range(0, len(bundles), 20):
            batch = bundles[i : i + 20]
            for group, result in zip(
                batch, read_query(page, [frame_input(cases[g[0]]) for g in batch]), strict=True
            ):
                for k in group:
                    rows[k] = result
        photos = {}

        def photograph(key, q, zoom=1):
            im = original(page, q, zoom)
            name = hashlib.sha256(im.tobytes()).hexdigest()[:22] + ".png"
            if not (folder / name).is_file():
                im.save(folder / name, compress_level=2)
            photos[key] = dict(file=name, camera=q["camera"], actors=q["actors"], zoom=zoom)

        if mode in ("360-on", "800-off"):
            for pose in page.evaluate(GUIDES):
                for zoom in (1, 2):
                    camera = {
                        **ramp["coldKilns"][0]["camera"],
                        "x": pose["x"],
                        "z": pose["z"],
                        "y": pose.get("detailHeight", pose.get("y", 0)) if zoom == 2 else pose.get("y", 0),
                        "crouching": zoom == 2 and pose.get("lowPanel", False),
                        "yaw": pose["yaw"],
                    }
                    photograph(
                        f"guide/{pose['name']}/{zoom}x",
                        dict(camera=camera, actors=[], target="rival", timeMs=4500),
                        zoom,
                    )
            album = set()
            for k in cases:
                fields = k.split("/")
                if (
                    fields[0] == "route"
                    and fields[1] == "c1-A"
                    and fields[3] in ("toe", "half", "deck", "descent")
                    and fields[4] == "east-rival"
                ):
                    album.add(k)
                if fields[0] == "cold" and fields[1] in ("SS", "CC"):
                    album.add(k)
                if fields[0] == "race" and fields[1] == "c5-B_a6-A" and cases[k]["firstMutual"]:
                    album.add(k)
            for prefix in {k.rsplit("/", 1)[0] for k in cases if k.startswith(("ramp/", "cover/"))}:
                if prefix.endswith(("/SS", "/CC")) and mode == "360-on":
                    ks = [k for k in cases if k.startswith(prefix + "/") and rows[k]["unobstructed"]]
                    if ks:
                        album.add(min(ks, key=lambda k: abs(rows[k]["body"] / rows[k]["unobstructed"] - 0.5)))
            for k in sorted(album):
                photograph(k, frame_input(cases[k]))
        packed(folder / "rows.json.gz", rows)
        write(folder / "photos.json", photos)
        write(
            folder / "run.json",
            dict(revision=ramp["revision"], server=ramp["serverSha256"], cases=len(cases), renderer=driver),
        )
        if mode == "360-on":
            packed(work / f"{edition}-poses.json.gz", cases)
    print(edition, mode, len(cases), "poses", len(photos), "photos", flush=True)


def unpack(path):
    with gzip.open(path, "rt", encoding="utf8") as f:
        return json.load(f)


def seal(work, native_dir):
    out = work / "sealed"
    photos = out / "photos"
    inputs = out / "inputs"
    source = out / "source"
    for folder in (photos, inputs, source):
        folder.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    for name in ("rekindle_views.py", "eastwind_check.py", "coalclay_motion_check.py", "flaskline_check.py"):
        shutil.copyfile(here / name, source / name)
    shutil.copyfile(probe_path(), source / "probe.js")
    for project in ("EastwindMotion", "CoalclayMotion"):
        shutil.copytree(
            here / project, source / project, ignore=shutil.ignore_patterns("bin", "obj"), dirs_exist_ok=True
        )
    poses = unpack(work / "before-poses.json.gz")
    if poses != unpack(work / "after-poses.json.gz"):
        raise ValueError("A rendered native camera or opponent pose changed")
    packed(inputs / "poses.json.gz", poses)
    for edition in ("before", "after"):
        for tail in ("east-tracks.json.gz", "east-yaw.json.gz", "coalclay-choices.json"):
            shutil.copyfile(native_dir / f"{edition}-{tail}", inputs / f"{edition}-{tail}")
        for tag in ("cover", "ramps"):
            packed(inputs / f"{edition}-{tag}.json.gz", load(work / tag / f"{edition}-native.json"))
    report = dict(
        world="gyumri",
        runs={},
        routeComparison={},
        samplesPerFamily={
            family: sum(k.startswith(family + "/") for k in poses)
            for family in ("route", "race", "ramp", "cover", "cold")
        },
        pairedFirstSight={},
        colourChanges={},
        changes=[],
        alphaOrLostPlayer=[],
        gallery="photos.json",
        measurements="inputs/measurements.json.gz",
        poses="inputs/poses.json.gz",
        methods=[
            "All 64 standing routes use the published server's 60 Hz feet and steering yaw. Aim turns toward the opponent. The fixed Wayfinder rivals stand on the east or west ground approach. Paired Fitter racers use exact native tick feet and heading with gait sampled by the published RivalMotion from 20 Hz snapshots. Post-entry racing on the automatic route uses the official racing continuation.",
            "Each local ramp, doorway, van and bank walk retains the original native SS/SC/CS/CC poses, including real camera crouch height. Actor alpha excludes boot shadows. On-body natural RGB is the difference when only that body is suppressed.",
            "The east and west rivals occupy separately validated ground positions. The fixed-rival comparison measures camera visibility at the named progress point; the independent paired race fixture supplies mutual torso visibility.",
        ],
    )
    images = []
    measured = {}
    for mode in MODES:
        ds = [work / e / mode for e in ("before", "after")]
        runs = [load(d / "run.json") for d in ds]
        report["runs"][mode] = dict(zip(("before", "after"), runs))
        a, b = [unpack(d / "rows.json.gz") for d in ds]
        assert set(a) == set(b) == set(poses)
        measured[mode] = {k: {"before": a[k], "after": b[k]} for k in a}
        report["pairedFirstSight"][mode] = {
            k: dict(
                tick=pose["tick"],
                rangeM=pose["distanceM"],
                beforeOnBody=a[k]["onBody"],
                afterOnBody=b[k]["onBody"],
                afterBody=b[k]["body"],
                unobstructedBody=b[k]["unobstructed"],
            )
            for k, pose in poses.items()
            if pose.get("firstMutual")
        }
        count_delta = [b[k]["onBody"] - a[k]["onBody"] for k in a]
        report["colourChanges"][mode] = dict(
            changed=sum(bool(delta) for delta in count_delta),
            minPixelDelta=min(count_delta),
            maxPixelDelta=max(count_delta),
            newlyHidden=sum(bool(a[k]["onBody"]) and not b[k]["onBody"] for k in a),
            newlyVisible=sum(not a[k]["onBody"] and bool(b[k]["onBody"]) for k in a),
        )
        for k in a:
            fields = [field for field in a[k] if a[k][field] != b[k][field]]
            if fields:
                report["changes"].append(dict(key=k, mode=mode, fields=fields))
            if a[k]["bodyHash"] != b[k]["bodyHash"] or (a[k]["onBody"] and not b[k]["onBody"]):
                report["alphaOrLostPlayer"].append(dict(key=k, mode=mode))
        comparisons = {}
        for path in ("auto", "east"):
            for rival in ("west-rival", "east-rival"):
                for look in ("aim", "travel"):
                    ks = [
                        k for k in b if k.startswith("route/") and k.endswith(f"/{path}/half/{rival}/{look}")
                    ]
                    assert len(ks) == 32
                    comparisons[f"{path}/half/{rival}/{look}"] = dict(
                        cases=len(ks),
                        onScreen=sum(bool(b[k]["unobstructed"]) for k in ks),
                        bodyColour=sum(bool(b[k]["onBody"]) for k in ks),
                        medianBodyColour=median(b[k]["onBody"] for k in ks),
                        medianCoverage=median(b[k]["body"] / max(1, b[k]["unobstructed"]) for k in ks),
                        medianRangeM=median(poses[k]["distanceM"] for k in ks),
                    )
        report["routeComparison"][mode] = comparisons
        old, new = [load(d / "photos.json") for d in ds]
        if old.keys() != new.keys():
            raise ValueError("Different gallery selections")
        for k in old:
            info = dict(key=k, mode=mode, camera=old[k]["camera"], zoom=old[k]["zoom"], files={})
            for field in ("camera", "actors", "zoom"):
                if old[k][field] != new[k][field]:
                    raise ValueError("Changed gallery pose at " + k)
            for e, d, r in zip(("before", "after"), ds, (old, new), strict=True):
                name = r[k]["file"]
                if not (photos / name).exists():
                    shutil.copyfile(d / name, photos / name)
                info["files"][e] = "photos/" + name
            with Image.open(out / info["files"]["before"]) as first, Image.open(
                out / info["files"]["after"]
            ) as last:
                delta = ImageChops.difference(first, last)
                info["changedPixels"] = sum(v != (0, 0, 0) for v in delta.getdata())
            images.append(info)
    report["pairedComparisons"] = sum(len(v) for v in measured.values())
    packed(inputs / "measurements.json.gz", measured)
    write(out / "photos.json", dict(records=images))
    write(out / "rekindle-sight.json", report)
    print(
        report["pairedComparisons"],
        "matched poses;",
        len(report["changes"]),
        "different;",
        len(images),
        "photos",
        flush=True,
    )
    if report["alphaOrLostPlayer"]:
        raise RuntimeError("Changed body alpha or newly invisible player; inspect report.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for k in ("before_url", "after_url"):
        ap.add_argument(k)
    for k in ("before_pub", "after_pub", "native_dir", "work"):
        ap.add_argument(k, type=Path)
    ap.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = ap.parse_args()
    for e in ("before", "after"):
        if args.stage not in ("all", e):
            continue
        for name, fn in (("ramps", ramp_tracks), ("cover", cover_tracks)):
            folder = (args.work / name).resolve()
            folder.mkdir(parents=True, exist_ok=True)
            fn(getattr(args, e + "_pub"), folder, e)
        with ThreadPoolExecutor(3) as p:
            list(p.map(lambda m: capture(getattr(args, e + "_url"), args.work, args.native_dir, e, m), MODES))
    if args.stage in ("seal", "all"):
        seal(args.work, args.native_dir)


if __name__ == "__main__":
    main()
