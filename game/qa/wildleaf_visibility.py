"""Measure Reedline gallery and herbarium views against the two native approach ledgers.

Run ParallaxArrivals --world reedline for each publication before capturing its views.
"""
import argparse
import hashlib
import json
import math
import shutil
from concurrent.futures import ThreadPoolExecutor
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from bellcord_visibility import VIEWS, view_pair, windows
from highbeam_visibility import archived
from lampline_check import (GAIT, KESTREL, OPEN, SAMPLE, actor, load, native, original,
                            probe_path, query, write)
from slipmark_visibility import sample_floor
from sunletter_visibility import measure

WORLD = "reedline-conservatory"
GROUPS = ("equipment", "contact", "parked")
PHOTOS = {
    "c8-a6-ab": (155, 156, 157, 158, 159, 160, 499, 500),
    "c8-a6-ba": (156, 159, 441, 442),
    "c7-a6-ab": (347, 348, 349, 558, 559),
    "c7-a6-ba": (347, 348, 349, 552, 553),
    "c8-a4-ab": (499, 500),
    "c8-a4-ba": (440, 441),
    "c4-a8-ba": (364, 385, 386),
}


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    hold = {first + dt for dt in range(-3, 13)} | {final - 1, final}
    ticks = set(hold)
    for direction in ("cyanWindows", "amberWindows"):
        for start, end in assignment[direction]:
            for edge in (start, end + 1):
                if edge > final:
                    continue
                pad = 8 if "-a6-" in name else 3
                ticks.update(range(edge - pad, edge + pad + 1))
    if name.startswith("c8-a6"):
        ticks.update(range(140, 176))
        ticks.update(range(432, 453))
        ticks.update(range(488, 510))
    if name.startswith("c7-a6"):
        ticks.update(range(334, 362))
        ticks.update(range(544, 569))
    return sorted(t for t in ticks if 0 <= t <= final), sorted(t for t in hold if 0 <= t <= final)


def photo(label):
    name, t, kind = label["assignment"], label["tick"], label["site"]
    if kind == "aim":
        return t in PHOTOS.get(name, ())
    return kind == "travel" and (name, t) in {("c8-a6-ab", 156), ("c7-a6-ab", 348)}


@dataclass(frozen=True)
class Survey:
    world: str
    ledger: str
    release: str
    meshes: tuple[str, ...]
    ticks: Callable
    take_photo: Callable
    expected: tuple[int, ...]
    method: str
    archive: Callable | None = None
    check_archive: Callable | None = None
    floor_grid: Callable | None = None
    native_scenario: str | None = None
    changed_holds: int = 0
    original_meshes: tuple[str, ...] = ()

    @property
    def groups(self):
        return GROUPS if self.archive is None else (*GROUPS, "archive")


WILDLEAF = Survey(
    WORLD, "reedline", "Wildleaf", ("wildleaf-cues",), sample_ticks, photo, (848, 3204, 288),
    "Corner walks use staggered cameras and opposing lanes. Test the downpipe, northwest "
    "herbarium corner and north door from both sides in each travel direction with all four "
    "standing and crouched stance pairs. Sample native feet in 10 cm bands around corners and "
    "25 cm at the door.",
)


def local_views(page, equipment):
    inputs, labels = {}, {}
    for route in equipment["routes"]:
        seq = route["samples"]
        path = "/".join([route["site"], route["face"], route["posture"],
                         "back" if route.get("returning") else "out"])
        gait = page.evaluate(GAIT, [dict(tick=r["tick"], actor=r["actor"]) for r in seq])
        for frame, pose in zip(seq, gait, strict=True):
            if frame["measure"]:
                t = frame["tick"]
                key = f"{path}/{t}"
                inputs[key] = query(frame["camera"], {**pose, **frame["actor"]}, t)
                labels[key] = dict(site=route["site"], tick=t, pulse=frame["pulse"])
    assert len(equipment["routes"]) == 16 * len(equipment["sites"]) and len(inputs) == len(labels)
    return inputs, labels


def local_photos(page, dest, inputs, baseline, sites):
    """Choose a half-visible rival in each direction at both full and crouched height."""
    routes, gallery = {}, {}
    for key in inputs:
        _, _, posture, direction, _ = key.split("/")
        if direction == "out" and posture in ("SS", "CC") and baseline[key]["unobstructed"]:
            routes.setdefault(key.rsplit("/", 1)[0], []).append(key)
    assert len(routes) == 4 * len(sites)
    for path, keys in sorted(routes.items()):
        key = min(keys, key=lambda k: abs(baseline[k]["body"] / baseline[k]["unobstructed"] - .5))
        name = key.replace("/", "-") + ".png"
        original(page, inputs[key]).save(dest / name)
        gallery[key] = name
    return gallery


def race_views(page, source, holds, parked, survey=WILDLEAF):
    queries, labels = {}, {}
    changed = 0
    for assignment, held in zip(source["assignments"], holds["assignments"], strict=True):
        seq, freeze = assignment["samples"], held["samples"]
        assert [r["tick"] for r in seq] == [r["tick"] for r in freeze] == list(range(len(seq)))
        assert seq[0] == freeze[0]
        assert all(assignment[k] == held[k] for k in ("cyanMark", "amberMark"))
        changed += any(assignment[k] != held[k] for k in ("cyanWindows", "amberWindows"))
        pair = seq[0]["cyan"]["id"] + "-" + seq[0]["amber"]["id"]
        name = pair + "-" + (assignment["cyanMark"] + assignment["amberMark"]).lower()
        stationary = [s for s in ("cyan", "amber") if freeze[-1][s] == freeze[-2][s]]
        assert len(stationary) == 1
        side = stationary[0]
        first = next(i for i, f in enumerate(freeze) if f[side] == freeze[-1][side])
        moving, stopped = survey.ticks(held if parked else assignment, name, first)
        ticks = stopped if parked else moving
        if parked:
            seq = freeze
            assert all(f[side] == seq[-1][side] for f in seq[first:])
            for frame in seq[first + 1:]:
                frame[side]["isMoving"] = False
        for seat, rival, ray in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            actors = [actor(frame[rival]) for frame in seq]
            remote = page.evaluate(GAIT, [dict(tick=t, actor=a) for t, a in enumerate(actors)])
            for t in ticks:
                frame, exact, pose = seq[t], actors[t], remote[t]
                cam, line = actor(frame[seat]), frame[ray]
                yaw = line["aimYaw"]
                bearing = math.atan2(exact["x"] - cam["x"], exact["z"] - cam["z"])
                assert abs(math.remainder(yaw - bearing, 2 * math.pi)) < 1e-9
                views = [("parked" if parked else "aim", yaw, pose)]
                if not parked:
                    target = {**pose, **{k: exact[k] for k in ("x", "y", "z", "yaw")}}
                    views.extend((("native", yaw, target), ("travel", cam["yaw"], pose)))
                for label, angle, model in views:
                    key = f"{name}/{cam['id']}/{label}/{t}"
                    queries[key] = query({**cam, "yaw": angle}, model, t)
                    labels[key] = dict(site=label, tick=t, assignment=name, pulse=line["pulseReaches"],
                                       sight=line["torsoSight"])
    assert changed == survey.changed_holds
    return queries, labels


def record(url, work, edition, mode, survey=WILDLEAF):
    dest = work / edition / mode
    dest.mkdir(exist_ok=True, parents=True)
    equipment = load(work / f"{edition}-equipment.json")
    width, height, smooth = VIEWS[mode]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        rev = page.evaluate(OPEN.replace("gyumri", survey.world))
        assert rev == equipment["revision"]
        if edition == "before" and mode == "640-off" and survey.original_meshes:
            meshes = page.evaluate("ids=>view.scene.meshes.filter(m=>ids.includes(m.id))",
                                   list(survey.original_meshes))
            assert len(meshes) == len(survey.original_meshes)
            write(work / "before-faces.json", dict(revision=rev, meshes=meshes))
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        cache, controls, floors = {}, {}, {}
        moving, held = (load(work / f"{edition}-{name}.json") for name in ("contact", "parked"))
        for data in (moving, held):
            assert data["mapRevision"] == rev and data["tickRate"] == 60 and data["world"] == survey.world
        for family, expected in zip(survey.groups, survey.expected, strict=True):
            if family == "archive":
                inputs, labels = survey.archive()
            elif family == "equipment":
                inputs, labels = local_views(page, equipment)
            else:
                inputs, labels = race_views(page, moving, held, family == "parked", survey)
            assert len(inputs) == len(labels) == expected
            if mode == "640-off":
                floors.update(sample_floor(page, inputs))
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
                if family == "equipment":
                    gallery = local_photos(page, dest, inputs, baseline, equipment["sites"])
                else:
                    for key, pose in inputs.items():
                        if survey.take_photo(labels[key]):
                            name = key.replace("/", "-") + ".png"
                            original(page, pose).save(dest / name)
                            gallery[key] = name
            write(target, dict(revision=rev, observations=rows, gallery=gallery, labels=labels))
            print(edition, mode, family, len(rows), "body changes",
                  sum(v["bodyHash"] != baseline[k]["bodyHash"] for k, v in rows.items()), flush=True)
        if floors:
            write(work / f"{edition}-floors.json", floors)
            if survey.floor_grid:
                write(work / f"{edition}-grid.json", survey.floor_grid(page, rev))
        if edition == "after":
            isolate(page, controls, dest, survey)


def run_build(url, contacts, publication, work, edition, survey=WILDLEAF):
    native(publication, work, edition, replace(KESTREL, world=survey.native_scenario or survey.world))
    for kind in ("contact", "parked"):
        shutil.copyfile(contacts / f"{edition}-{survey.ledger}-{kind}.json", work / f"{edition}-{kind}.json")
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode, survey) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, controls, dest, survey=WILDLEAF):
    removed = page.evaluate("""([world, ids]) => {
        const scene = view.scene, parts = scene.meshes.filter(m => ids.includes(m.id));
        if (parts.length !== ids.length || parts.some(m => !m.decoration || !m.faces.length))
            throw Error("Each marking must occupy a separate decorative mesh");
        const meshes = scene.meshes.map(m => ids.includes(m.id) ? {...m, faces: []} : m);
        view.depot.setScene({...scene, meshes}, world);
        return parts.reduce((n, m) => n + m.faces.length, 0);
    }""", [survey.world, list(survey.meshes)])
    query_set = {k: v[0] for k, v in controls.items()}
    hidden = measure(page, query_set)
    detail = {}
    if survey.original_meshes:
        work = dest.parents[1]
        original = load(work / "before-faces.json")
        assert original["revision"] == load(work / "before-equipment.json")["revision"]
        assert sorted(m["id"] for m in original["meshes"]) == sorted(survey.original_meshes)
        residual = {k: q for k, (q, old, _) in controls.items() if hidden[k] != old}
        detail = dict(originalMeshes=survey.original_meshes, requiringOriginals=len(residual))
        if residual:
            page.evaluate("""([world, remove, original]) => {
                const scene=view.scene;
                const saved=new Map(original.map(m=>[m.id, m]));
                const meshes=scene.meshes.map(m=>saved.get(m.id) ?? (remove.includes(m.id)?{...m,faces:[]}:m));
                view.depot.setScene({...scene, meshes}, world);
            }""", [survey.world, list(survey.meshes), original["meshes"]])
            hidden.update(measure(page, residual))
    page.evaluate("world=>view.depot.setScene(view.scene,world)", survey.world)
    restored = measure(page, query_set)
    failures = [k for k, (_, a, b) in controls.items() if hidden[k] != a or restored[k] != b]
    print(dest.name, "changed", len(query_set), "unexplained", len(failures), flush=True)
    write(dest / "controls.json", dict(faces=removed, changes=len(query_set), failures=failures, **detail))


def verify_inputs(work, survey=WILDLEAF):
    builds, traces = {}, {}
    for edition in ("before", "after"):
        equipment, contact, parked = (load(work / f"{edition}-{s}.json")
                                      for s in GROUPS)
        assert equipment["revision"] == contact["mapRevision"] == parked["mapRevision"]
        assert equipment["world"] == contact["world"] == parked["world"] == survey.world
        for path in equipment["routes"]:
            expected = tuple(c == "C" for c in path["posture"])
            assert all((s["camera"]["crouching"], s["actor"]["crouching"]) == expected for s in path["samples"])
        builds[edition] = dict(revision=equipment["revision"], serverSha256=equipment["serverSha256"])
        traces[edition] = dict(sites=equipment["sites"], routes=equipment["routes"],
                               assignments=contact["assignments"], parked=parked["assignments"])
    if traces["before"] != traces["after"]:
        raise ValueError("Native poses, sight or pulse changed")
    floors = load(work / "before-floors.json")
    if floors != load(work / "after-floors.json"):
        raise ValueError("Client floor material, height or camera and rival positions changed")
    raw = json.dumps(floors, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    assert len(floors) == sum(survey.expected) - survey.expected[1] // 3
    assert all(len(pair) == 2 for pair in floors.values())
    lookup = dict(samples=2 * len(floors), sha256=hashlib.sha256(raw).hexdigest(),
                  materialChanges=0, heightChanges=0,
                  method="Each key stores the camera and rival x, z, floorAt material, and heightAt. Travel "
                         "repeats aim positions. SHA-256 covers identical compact key-sorted JSON in both builds.")
    return builds, traces["after"], lookup


def lane_exposure(rows, expected=6):
    """Keep a blocked pulse distinct from a body completely hidden by the same corner."""
    lanes = {}
    for key, sample in rows.items():
        if "assignment" in sample or sample["site"] == "archive":
            continue
        lane = key.rsplit("/", 3)[0]
        group = lanes.setdefault(lane, dict(reaches=0, blocked=0, hidden=0, visibleWhileBlocked=0,
                                            hiddenWhenReachable=0))
        visible, reaches = bool(sample["after"]["onBody"]), sample["pulse"]
        group["reaches" if reaches else "blocked"] += 1
        group["hidden"] += not visible
        group["visibleWhileBlocked"] += visible and not reaches
        group["hiddenWhenReachable"] += not visible and reaches
    assert len(lanes) == expected and all(r["reaches"] and r["blocked"] for r in lanes.values())
    return lanes


def seal(work, survey=WILDLEAF):
    builds, inputs, floors = verify_inputs(work, survey)
    out = work / "sealed"
    (out / "photos").mkdir(exist_ok=True, parents=True)
    totals, records, ranges, controls = {}, {}, {}, {}
    changes, risks, photos = [], [], []
    for mode in VIEWS:
        totals[mode], records[mode] = {}, {}
        for family in survey.groups:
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
        assert len(records[mode]) == sum(survey.expected)
        ranges[mode] = windows(records[mode])
        controls[mode] = load(work / "after" / mode / "controls.json")
        assert controls[mode]["changes"] == sum(row["mode"] == mode for row in changes)
    if survey.archive:
        poses, labels = survey.archive()
        inputs["archive"] = poses
        for rows in records.values():
            for key, label in labels.items():
                assert all(rows[key][field] == value for field, value in label.items())
    if survey.original_meshes:
        inputs["originalMeshes"] = load(work / "before-faces.json")
    report = dict(world=survey.world, builds=builds, nativeMatched=True, nativeWalks=len(inputs["routes"]),
                  floorLookup=floors, pairedComparisons=sum(map(len, records.values())), totals=totals,
                  laneExposure={m: lane_exposure(rows, 2 * len(inputs["sites"])) for m, rows in records.items()},
                  windows=ranges, photos=photos, changes=changes, alphaOrLostPlayer=risks, background=controls,
                  inputs=archived(out, "poses.json.gz", inputs), samples=archived(out, "samples.json.gz", records),
                  methods=[
                      survey.method,
                      "Contact controls use native 60 Hz poses and complete 20 Hz observation history from spawn. "
                      "Aim tracks the native torso bearing with interpolated rivals. Native puts the rival on its "
                      "exact pose with the same gait. Travel preserves the observer's own heading. Parked uses "
                      "the first arrival's fixed pose and clears its movement flag after arrival.",
                      "All intervals are inclusive and limited to measured windows. The two letters after the seat "
                      "pair are Cyan and Amber marks. Local photos use the baseline pose nearest half exposure. "
                      "Arrival holds sample from three ticks before first entry through twelve ticks after "
                      "entry, then the last two ticks.",
                      "Body alpha excludes boot shadows. The same body without depth testing distinguishes a hidden "
                      "rival from one outside the frame. On-body colour counts compare RGB with and without the "
                      "actor, retaining the shadow. They cannot establish human recognition or network behaviour.",
                      f"For changed readings, suppress only the {survey.release} cue faces. Check the former reading "
                      "exactly and restore the new reading with all artwork visible again."
                  ])
    if survey.archive:
        report["archiveVisible"] = {}
        for mode, rows in records.items():
            by_count = {}
            for key, label in labels.items():
                group = by_count.setdefault(label["prior360"], dict(tested=0, before=0, after=0))
                group["tested"] += 1
                for edition in builds:
                    group[edition] += bool(rows[key][edition]["onBody"])
            report["archiveVisible"][mode] = by_count
        if survey.check_archive:
            report["archiveMasks"] = survey.check_archive(records["360-off"])
    if survey.floor_grid:
        grids = []
        for edition, info in builds.items():
            grid = load(work / f"{edition}-grid.json")
            assert grid.pop("revision") == info["revision"]
            grids.append(grid)
        if grids[0] != grids[1]:
            raise ValueError("Client floor changed under the decoration")
        report["floorGrid"] = grids[0]
    write(out / f"{survey.release.lower()}-sight.json", report)
    print(report["pairedComparisons"], "pairs", len(photos), "photo pairs", len(changes), "changes", len(risks), "risks")
    if risks or any(c["failures"] for c in controls.values()):
        raise RuntimeError(f"Changed body mask, lost colour or failed attribution: {risks[:6]}")


def main(survey=WILDLEAF, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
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
                      work, edition, survey)
    if args.stage in ("all", "seal"):
        seal(work, survey)


if __name__ == "__main__":
    main()
