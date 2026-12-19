"""Compare the locker, drain and end of the Saffron Tideworks screen.

Run ParallaxArrivals --world saffron for each build, including the C7/A3 single-tick control.
"""
import argparse
import hashlib
import json
import math
import shutil
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from bellcord_visibility import VIEWS, view_pair, windows
from highbeam_visibility import archived
from lampline_check import (GAIT, KESTREL, OPEN, SAMPLE, actor, load, native, original,
                            probe_path, query, write)
from slipmark_visibility import door_cases as screen_cases, sample_floor
from sunletter_visibility import equipment_photos, measure

WORLD = "saffron-tideworks"
RACES = ("contact", "parked", "single")
FAMILIES = ("equipment", "conveyor", *RACES)
# A continuous record on C2/A4, then the transitions and first holds on the
# other approaches. Two extra C7/A3 approaches have no parked variant.
RANGES = {
    "c2-a4-ab": ((80, 500),),
    "c2-a4-ba": ((80, 500),),
    "c3-a6-ab": ((417, 423), (480, 486)),
    "c3-a6-ba": ((84, 118), (365, 371), (385, 391)),
    "c7-a6-ab": ((423, 429), (480, 486)),
    "c7-a6-ba": ((362, 368), (385, 391)),
    "c8-a7-ab": ((4, 47), (85, 99), (782, 788), (825, 831)),
    "c8-a7-ba": ((4, 47), (85, 99), (856, 862), (910, 916)),
    "c7-a3-ab": ((156, 172), (554, 568)),
    "c7-a3-ba": ((156, 172), (554, 568)),
}
PHOTO_TICKS = {
    "c2-a4-ab": (82, 83, 119, 120, 444, 445, 448),
    "c2-a4-ba": (82, 83, 111, 112, 119, 120, 142, 143, 447, 448),
    "c7-a3-ab": (163, 164, 165, 560, 561),
    "c7-a3-ba": (163, 164, 165),
    "c3-a6-ba": (88, 92, 93, 106),
    "c8-a7-ab": (88, 96, 97),
}


def photo(label):
    t, name, view = label["tick"], label["assignment"], label["site"]
    if view == "aim":
        return t in PHOTO_TICKS.get(name, ())
    if view == "parked":
        return name.startswith("c2") and t == 500
    return view == "travel" and ((name == "c2-a4-ba" and t == 83) or (name == "c7-a3-ab" and t == 164))


def race_cases(page, source, family):
    held = family == "parked"
    queries, labels = {}, {}
    for assignment in source["assignments"]:
        seq = assignment["samples"]
        pair = seq[0]["cyan"]["id"] + "-" + seq[0]["amber"]["id"]
        name = pair + "-" + (assignment["cyanMark"] + assignment["amberMark"]).lower()
        assert all(f["tick"] == i for i, f in enumerate(seq))
        ticks = [t for a, b in RANGES[name] for t in range(a, b + 1)]
        for direction in ("cyanWindows", "amberWindows"):
            for start, end in assignment[direction]:
                assert start in ticks and (end == len(seq) - 1 or end + 1 in ticks)
        if held:
            parked = [side for side in ("cyan", "amber") if seq[-2][side] == seq[-1][side]]
            assert len(parked) == 1
            side = parked[0]
            first = next(i for i, f in enumerate(seq) if f[side] == seq[-1][side])
            assert first in ticks and all(f[side] == seq[-1][side] for f in seq[first:])
            for frame in seq[first + 1:]:
                frame[side]["isMoving"] = False
        for seat, rival, ray in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            actors = [actor(frame[rival]) for frame in seq[:ticks[-1] + 1]]
            remote = page.evaluate(GAIT, [dict(tick=t, actor=a) for t, a in enumerate(actors)])
            for t in ticks:
                frame, exact, pose = seq[t], actors[t], remote[t]
                cam, line = actor(frame[seat]), frame[ray]
                yaw = line["aimYaw"]
                bearing = math.atan2(exact["x"] - cam["x"], exact["z"] - cam["z"])
                assert abs(math.remainder(yaw - bearing, 2 * math.pi)) < 1e-9
                views = [("parked" if held else "aim", yaw, pose)]
                if not held:
                    target = {**pose, **{k: exact[k] for k in ("x", "y", "z", "yaw")}}
                    views.extend((("native", yaw, target), ("travel", cam["yaw"], pose)))
                for label, angle, model in views:
                    key = f"{name}/{cam['id']}/{label}/{t}"
                    queries[key] = query({**cam, "yaw": angle}, model, t)
                    labels[key] = dict(site=label, tick=t, assignment=name, pulse=line["pulseReaches"],
                                       sight=line["torsoSight"])
    assert len(queries) == {"contact": 6474, "parked": 2158, "single": 384}[family]
    return queries, labels


def record(url, work, edition, mode, families=FAMILIES):
    dest = work / edition / mode
    dest.mkdir(exist_ok=True, parents=True)
    equipment = load(work / f"{edition}-equipment.json")
    width, height, smooth = VIEWS[mode]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        rev = page.evaluate(OPEN.replace("gyumri", WORLD))
        assert rev == equipment["revision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        cache, controls, floors = {}, {}, {}
        for family in families:
            if family in ("equipment", "conveyor"):
                walks = equipment if family == "equipment" else load(work / f"{edition}-conveyor-equipment.json")
                assert walks["revision"] == rev and walks["world"] == WORLD
                inputs, labels = screen_cases(page, walks)
            else:
                data = load(work / f"{edition}-{family}.json")
                assert data["mapRevision"] == rev and data["tickRate"] == 60 and data["world"] == WORLD
                inputs, labels = race_cases(page, data, family)
            if mode == "640-off":
                samples = sample_floor(page, inputs)
                if family == "conveyor":
                    write(work / f"{edition}-conveyor-floors.json", samples)
                else:
                    floors.update(samples)
            tokens = {k: json.dumps(v, sort_keys=True, separators=(",", ":")) for k, v in inputs.items()}
            unique = {token: inputs[k] for k, token in tokens.items() if token not in cache}
            cache.update(measure(page, unique))
            rows = {k: cache[token] for k, token in tokens.items()}
            gallery = {}
            target = dest / f"{family}.json"
            baseline = load(work / "before" / mode / target.name)["observations"] if edition == "after" else rows
            if edition == "after":
                controls.update({k: (inputs[k], baseline[k], r) for k, r in rows.items() if r != baseline[k]})
            if mode == "640-off":
                if family in ("equipment", "conveyor"):
                    gallery = equipment_photos(page, dest, inputs, baseline)
                else:
                    for key, pose in inputs.items():
                        if photo(labels[key]):
                            name = key.replace("/", "-") + ".png"
                            original(page, pose).save(dest / name)
                            gallery[key] = name
            write(target, dict(revision=rev, observations=rows, gallery=gallery, labels=labels))
            print(edition, mode, family, len(rows), "body changes",
                  sum(v["bodyHash"] != baseline[k]["bodyHash"] for k, v in rows.items()), flush=True)
        if floors:
            write(work / f"{edition}-floors.json", floors)
        if edition == "after":
            isolate(page, controls, dest)


def run_build(url, contacts, publication, work, edition):
    native(publication, work, edition, replace(KESTREL, world=WORLD))
    native(publication, work, edition + "-conveyor", replace(KESTREL, world="saffron-conveyor"))
    for kind in RACES:
        shutil.copyfile(contacts / f"{edition}-saffron-{kind}.json", work / f"{edition}-{kind}.json")
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, controls, dest):
    removed = page.evaluate("""() => {
        const scene = view.scene, id = 'tideprint-cues', part = scene.meshes.find(m=>m.id===id);
        if(!part?.decoration || !part.faces.length)
            throw Error("Screen markings must occupy their own decorative mesh");
        view.depot.setScene({...scene,meshes:scene.meshes.map(m=>m.id===id?{...m,faces:[]}:m)},'saffron-tideworks');
        return part.faces.length;
    }""")
    query_set = {k: v[0] for k, v in controls.items()}
    hidden = measure(page, query_set)
    page.evaluate("()=>view.depot.setScene(view.scene,'saffron-tideworks')")
    restored = measure(page, query_set)
    failures = [k for k, (_, a, b) in controls.items() if hidden[k] != a or restored[k] != b]
    print(dest.name, "changed", len(query_set), "unexplained", len(failures), flush=True)
    write(dest / "controls.json", dict(faces=removed, changes=len(query_set), failures=failures))


def verify_inputs(work):
    builds, traces = {}, {}
    for edition in ("before", "after"):
        equipment = load(work / f"{edition}-equipment.json")
        deck = load(work / f"{edition}-conveyor-equipment.json")
        contact, parked, single = (load(work / f"{edition}-{s}.json") for s in RACES)
        assert deck["revision"] == equipment["revision"] and deck["serverSha256"] == equipment["serverSha256"]
        assert equipment["revision"] == contact["mapRevision"] == parked["mapRevision"] == single["mapRevision"]
        assert equipment["world"] == contact["world"] == parked["world"] == single["world"] == WORLD
        builds[edition] = dict(revision=equipment["revision"], serverSha256=equipment["serverSha256"])
        traces[edition] = dict(sites=equipment["sites"] + deck["sites"], routes=equipment["routes"] + deck["routes"],
                               assignments=contact["assignments"], parked=parked["assignments"],
                               single=single["assignments"])
    if traces["before"] != traces["after"]:
        raise ValueError("Native poses, sight or pulse changed")
    floors, revised = [load(work / f"{e}-floors.json") | load(work / f"{e}-conveyor-floors.json")
                       for e in ("before", "after")]
    if floors != revised:
        raise ValueError("Client floor material, height or camera and rival positions changed")
    raw = json.dumps(floors, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    assert len(floors) == 9130
    lookup = dict(samples=2 * len(floors), sha256=hashlib.sha256(raw).hexdigest(),
                  materialChanges=0, heightChanges=0,
                  method="Each key stores the camera and rival x, z, floorAt material, and heightAt. Travel "
                         "repeats aim positions. SHA-256 covers identical compact key-sorted JSON in both builds.")
    return builds, traces["after"], lookup


def seal(work):
    builds, inputs, floors = verify_inputs(work)
    out = work / "sealed"
    (out / "photos").mkdir(exist_ok=True, parents=True)
    totals, records, ranges, controls = {}, {}, {}, {}
    changes, risks, photos = [], [], []
    for mode in VIEWS:
        totals[mode], records[mode] = {}, {}
        for family in FAMILIES:
            a, b = [load(work / e / mode / f"{family}.json") for e in builds]
            assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
            assert a["labels"] == b["labels"] and a["gallery"] == b["gallery"]
            assert a["observations"].keys() == b["observations"].keys() == b["labels"].keys()
            for key, label in b["labels"].items():
                old, new = a["observations"][key], b["observations"][key]
                assert key not in records[mode]
                records[mode][key] = dict(**label, before=old, after=new)
                group = totals[mode].setdefault(label["site"],
                    dict(samples=0, clear=0, covered=0, outside=0, partial=0))
                group["samples"] += 1
                if not new["unobstructed"]:
                    group["outside"] += 1
                elif not new["body"]:
                    group["covered"] += 1
                elif new["body"] == new["unobstructed"]:
                    group["clear"] += 1
                else:
                    group["partial"] += 1
                if old != new:
                    changes.append(dict(mode=mode, key=key, before=old["onBody"], after=new["onBody"],
                                        fields=[k for k in old if old[k] != new[k]]))
                if (old["bodyHash"] != new["bodyHash"] or old["unobstructed"] != new["unobstructed"]
                        or bool(old["onBody"]) != bool(new["onBody"])):
                    risks.append([mode, key])
            for key, name in b["gallery"].items():
                different = (work / "before" / mode / name).read_bytes() != (work / "after" / mode / name).read_bytes()
                item = view_pair(out, work, mode, key, name, records[mode][key], different)
                item["files"].setdefault("before", item["files"]["after"])
                photos.append(item)
        assert len(records[mode]) == 11416
        ranges[mode] = windows(records[mode])
        controls[mode] = load(work / "after" / mode / "controls.json")
        assert controls[mode]["changes"] == sum(row["mode"] == mode for row in changes)
    report = dict(world=WORLD, builds=builds, nativeMatched=True, nativeWalks=len(inputs["routes"]),
                  floorLookup=floors, pairedComparisons=sum(map(len, records.values())), totals=totals,
                  windows=ranges, photos=photos, changes=changes, alphaOrLostPlayer=risks, background=controls,
                  inputs=archived(out, "poses.json.gz", inputs), samples=archived(out, "samples.json.gz", records),
                  methods=[
                      "Three locker views on both sides, two crossing directions, and all four standing and crouched "
                      "combinations. The rival walks six metres on the opposite side. The observer tracks "
                      "from x 6, 7.541 or 8.32 m. Three more views sample the conveyor and slopes from both "
                      "sides at x 14.09 or 19.16 m. The published gait uses native feet at quarter-metre intervals.",
                      "Contact controls use native 60 Hz poses and complete 20 Hz observation history from spawn. "
                      "Aim tracks the native torso bearing with interpolated rivals. Native puts the rival on its "
                      "exact pose with the same gait. Travel preserves the observer's own heading. Parked uses "
                      "the first arrival's fixed pose and clears its movement flag after arrival.",
                      "All intervals are inclusive and limited to measured windows. The two letters after the seat "
                      "pair are Cyan and Amber marks. Screen photos use the baseline pose nearest half exposure.",
                      "Body alpha excludes boot shadows. The same body without depth testing distinguishes a hidden "
                      "rival from one outside the frame. On-body colour counts compare RGB with and without the "
                      "actor, retaining the shadow. They cannot establish human recognition or network behaviour.",
                      "For changed readings, suppress only the Tideprint faces. Check the former reading "
                      "exactly and restore the new reading with all artwork visible again."
                  ])
    write(out / "tideprint-sight.json", report)
    print(report["pairedComparisons"], "pairs", len(photos), "photo pairs", len(changes), "changes", len(risks), "risks")
    if risks or any(c["failures"] for c in controls.values()):
        raise RuntimeError(f"Changed body mask, lost colour or failed attribution: {risks[:6]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before_url", "after_url"):
        parser.add_argument(name)
    for name in ("before_publication", "after_publication", "contacts", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage in ("all", edition):
            run_build(getattr(args, edition + "_url"), args.contacts, getattr(args, edition + "_publication"),
                      work, edition)
    if args.stage in ("all", "seal"):
        seal(work)


if __name__ == "__main__":
    main()
