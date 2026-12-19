"""Verify east market jamb visibility against the archived Spokeline release.

Run ParallaxArrivals --world frostwheel for each publication first. The optional
--stage switch allows the before run to finish while the next build publishes.
"""
import argparse
import gzip
import hashlib
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from spokeline_visibility import SPOKELINE, sample_ticks
from wildleaf_visibility import (KESTREL, OPEN, SAMPLE, VIEWS, archived, load, local_views,
                                 measure, native, original, probe_path, race_views, sample_floor,
                                 verify_inputs, view_pair, write)

HISTORY = Path(__file__).resolve().parents[1] / "verification/arda-worlds/spokeline/motion"
WINDOW = range(339, 385)
HALL = "montreal-market-hall"


def expanded(assignment, name, first):
    motion, held = sample_ticks(assignment, name, first)
    if name.startswith("c7-a2-"):
        motion = sorted(set(motion).union(WINDOW))
    return motion, held


SURVEY = replace(SPOKELINE, ticks=expanded, expected=(3434, 2928, 408))


def archived_run(work):
    """Use old readings only for the very same build, native movement and sight."""
    report = load(HISTORY / "spokeline-sight.json")

    def checked(name):
        item = report[name]
        data = (HISTORY / item["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == item["sha256"]
        return json.loads(gzip.decompress(data))

    equipment = load(work / "before-equipment.json")
    assert all(equipment[k] == v for k, v in report["builds"]["after"].items())
    controls = checked("inputs")
    for key in ("sites", "routes"):
        assert controls[key] == equipment[key]
    for name, key in (("contact", "assignments"), ("parked", "parked")):
        assert controls[key] == load(work / f"before-{name}.json")["assignments"]
    samples = checked("samples")
    assert sum(map(len, samples.values())) == report["pairedComparisons"] == 19086
    return {m: {k: v["after"] for k, v in rows.items()} for m, rows in samples.items()}


def photograph(key, label):
    if label["site"] == "aim" and label["assignment"] == "c7-a2-ba":
        return label["tick"] in (341, 342, 349, 350)
    return key in {"court-north/east/CC/out/29", "court-south/east/SS/out/21",
                   "c7-a2-ab/a2/aim/511", "c8-a2-ba/a2/aim/494"}


def record(url, work, edition, mode, history):
    before = edition == "before"
    dest = work / edition / mode
    dest.mkdir(parents=True, exist_ok=True)
    width, height, smooth = VIEWS[mode]
    equipment, moving, parked = [load(work / f"{edition}-{g}.json") for g in SURVEY.groups]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SURVEY.world))
        assert revision == equipment["revision"] == moving["mapRevision"] == parked["mapRevision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        if mode == "640-off":
            hall = page.evaluate("id=>view.scene.meshes.find(m=>m.id===id)", HALL)
            write(work / f"{edition}-hall.json", hall)
        all_queries, floors, saved, cache = {}, {}, {}, {}
        for family in ("contact", "parked", "equipment"):
            if family == "equipment":
                inputs, labels = local_views(page, equipment)
            else:
                inputs, labels = race_views(page, moving, parked, family == "parked", SURVEY)
            assert len(inputs) == SURVEY.expected[SURVEY.groups.index(family)]
            all_queries.update(inputs)
            if mode == "640-off":
                floors.update(sample_floor(page, inputs))
            tokens = {k: json.dumps(q, sort_keys=True, separators=(",", ":")) for k, q in inputs.items()}
            fresh = {k for k in inputs if family == "contact" and k.startswith("c7-a2-")
                     and labels[k]["tick"] in WINDOW}
            if before:
                assert all(k in fresh for k in inputs if k not in history)
            check = fresh if before else inputs.keys()
            batch = {t: inputs[k] for k, t in tokens.items() if k in check and t not in cache}
            cache.update(measure(page, batch))
            rows = {k: cache[t] if k in check else history[k] for k, t in tokens.items()}
            if before:
                assert all(rows[k] == history[k] for k in fresh if k in history)
            else:
                prior = load(work / "before" / mode / f"{family}.json")
                assert prior["labels"] == labels
                base = prior["rows"]
                for key, value in rows.items():
                    if value != base[key]:
                        saved[key] = (inputs[key], base[key], value)
            photos = {}
            if mode == "640-off":
                for key, label in labels.items():
                    if photograph(key, label):
                        name = key.replace("/", "-") + ".png"
                        original(page, inputs[key]).save(dest / name)
                        photos[key] = name
            write(dest / f"{family}.json", dict(revision=revision, labels=labels, rows=rows, photos=photos))
            print(edition, mode, family, len(rows), "t342", rows.get("c7-a2-ba/a2/aim/342", {}).get("body"),
                  "changed so far", len(saved), flush=True)
        if before:
            assert history.keys() <= all_queries.keys()
        if floors:
            write(work / f"{edition}-floors.json", floors)
            write(work / f"{edition}-grid.json", SURVEY.floor_grid(page, revision))
        if not before:
            isolate(page, work, dest, saved)


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, replace(KESTREL, world=SURVEY.world))
    for name in ("contact", "parked"):
        shutil.copyfile(ledgers / f"{edition}-frostwheel-{name}.json", work / f"{edition}-{name}.json")
    history = archived_run(work) if edition == "before" else {}
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode, history.get(mode)) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, work, dest, saved):
    """Undo only the shifted vertices, then compare every changed pixel."""
    hall = load(work / "before-hall.json")
    new = page.evaluate("id=>view.scene.meshes.find(m=>m.id===id)", HALL)
    assert hall["faces"] == new["faces"]
    # Inset boxes reconstruct their inner x from centre and depth. Ignore
    # roundoff below 1e-12 m on those unchanged interior corners.
    old_vertices = hall["vertices"]
    assert all(a[1:] == b[1:] for a, b in zip(old_vertices, new["vertices"], strict=True))
    moved = {str(i): a for i, a in enumerate(old_vertices) if abs(a[0] - new["vertices"][i][0]) > 1e-12}
    assert moved and all(14.24 <= new["vertices"][int(i)][0] < a[0]
                         for i, a in moved.items())
    affected = [f for f in hall["faces"] if any(str(i) in moved for i in f["indices"])]
    assert all(f["material"] in ("ashlar", "sillStone") and
               all(13.56 < x < 14.52 and 0 <= y < 3.27 and (.33 < z < 1.19 or 4.81 < z < 5.67)
                   for x, y, z in (hall["vertices"][i] for i in f["indices"])) for f in affected)
    page.evaluate("""([id, moved])=>{
        const s=view.scene, meshes=s.meshes.map(m=>m.id!==id ? m : {
            ...m, vertices:m.vertices.map((v,i)=>moved[i] ?? v)
        });
        view.depot.setScene({...s, meshes},"montreal");
    }""", [HALL, moved])
    source = SAMPLE.replace("return {body:r.v.length", "return {pixels:Array.from(r.v),body:r.v.length")
    assert source != SAMPLE
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", source)
    trials = {k: value[0] for k, value in saved.items()}
    reverted = measure(page, trials)
    page.evaluate("() => view.depot.setScene(view.scene, 'montreal')")
    restored = measure(page, trials)
    losses, gains, reduced = {}, {}, {}
    for k, (_, old, current) in saved.items():
        a, b = [{p // 256: p % 256 for p in frames[k].pop("pixels", [])} for frames in (reverted, restored)]
        assert reverted[k] == old and restored[k] == current, k
        assert len(a) == old["body"] and len(b) == current["body"]
        if a.keys() - b.keys():
            losses[k] = len(a.keys() - b.keys())
        if b.keys() - a.keys():
            gains[k] = len(b.keys() - a.keys())
        dim = sum(b[i] < a[i] for i in a.keys() & b.keys())
        if dim:
            reduced[k] = dim
    write(dest / "isolation.json", dict(movedVertices=len(moved), affectedFaces=len(affected),
          reproduced=len(saved), removedPixels=losses, addedPixels=gains, reducedAlpha=reduced))
    print(dest.name, len(saved), "reverted", len(gains), "gains", len(losses), "losses", flush=True)


def seal(work):
    builds, traces, lookup = verify_inputs(work, SURVEY)
    grids = [load(work / f"{e}-grid.json") for e in builds]
    for grid, build in zip(grids, builds.values(), strict=True):
        assert grid.pop("revision") == build["revision"]
    assert grids[0] == grids[1]
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    counts, sequences, changed, photos = {}, {}, {}, []
    for mode in VIEWS:
        matched = load(work / "after" / mode / "isolation.json")
        added = matched.pop("addedPixels")
        buckets, window, edits = {}, {}, {}
        for family in SURVEY.groups:
            a, b = [load(work / e / mode / f"{family}.json") for e in builds]
            assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
            assert a["labels"] == b["labels"] and a["photos"] == b["photos"]
            assert a["rows"].keys() == b["rows"].keys() == b["labels"].keys()
            stats = Counter()
            for k, label in b["labels"].items():
                x, y = a["rows"][k], b["rows"][k]
                assert x["unobstructed"] == y["unobstructed"] and x["box"] == y["box"]
                stats["pairs"] += 1
                stats["maskChanges"] += x["bodyHash"] != y["bodyHash"]
                stats["newlyVisible"] += not x["onBody"] and bool(y["onBody"])
                stats["lostActors"] += bool(x["onBody"]) and not y["onBody"]
                stats["addedPixels"] += added.get(k, 0)
                if x != y:
                    edits[k] = dict(before=x, after=y, addedPixels=added.get(k, 0))
                if label.get("assignment", "").startswith("c7-a2-") and label["tick"] in WINDOW:
                    path = k.rsplit("/", 1)[0]
                    series = window.setdefault(path, dict(before=[], after=[]))
                    assert label["tick"] == WINDOW.start + len(series["before"])
                    series["before"].append(x["body"])
                    series["after"].append(y["body"])
                    if path.startswith("c7-a2-ba/") and 342 <= label["tick"] <= 381:
                        assert label["sight"] and label["pulse"]
                        if label["site"] != "travel":
                            assert y["onBody"] > 0, k
                if k in b["photos"]:
                    photo = view_pair(out, work, mode, k, b["photos"][k], dict(after=y), True)
                    photos.append({**photo, "beforeBody": x["body"]})
            buckets[family] = dict(stats)
        assert len(window) == 12 and all(len(s["before"]) == len(WINDOW) for s in window.values())
        assert len(edits) == matched["reproduced"]
        assert not matched["removedPixels"] and not matched["reducedAlpha"], mode
        assert not any(v["lostActors"] for v in buckets.values()), mode
        counts[mode], sequences[mode], changed[mode] = dict(checks=buckets, isolation=matched), window, edits

    total = Counter()
    for data in counts.values():
        for group in data["checks"].values():
            total.update(group)
    assert total["pairs"] == sum(SURVEY.expected) * len(VIEWS)
    history = load(HISTORY / "spokeline-sight.json")
    report = dict(builds=builds, world=SURVEY.world, nativeWalks=len(traces["routes"]),
                  nativeMatched=True, floorLookup=lookup, floorGrid=grids[0],
                  pairedComparisons=total["pairs"], totals=dict(total), modes=counts,
                  firstTick=WINDOW.start, lastTick=WINDOW.stop - 1, bodyPixels=sequences, photos=photos,
                  reference=dict(release="Spokeline", poses=history["inputs"], samples=history["samples"]),
                  changes=archived(out, "changes.json.gz", changed),
                  methods=[
                      "Check both seats in both assignments every tick from 339 through 384 inclusive. "
                      "Aim tracks torso bearing with 20 Hz interpolation. Native uses exact opponent pose. "
                      "Travel preserves the walking camera angle. Counts exclude boot shadows.",
                      "Reuse the Spokeline after readings only with matching publication, movement and sight. "
                      "Recapture the entire expanded window and require equality wherever it overlaps. "
                      "The compressed file stores changed readings only, keyed by resolution and pose.",
                      "For every changed reading reverse only the stone vertices at the eastern doorway. "
                      "Verify the former reading, restore the release scene and verify the new reading. "
                      "Test each occupied pixel and its alpha for loss. Count colour visibility separately."
                  ])
    write(out / "archlight-sight.json", report)
    print(dict(total), len(photos), "pairs of photos")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for edition in ("before", "after"):
        parser.add_argument(edition + "_url")
    for name in ("before_publication", "after_publication", "ledgers", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage in (edition, "all"):
            run(getattr(args, edition + "_url"), getattr(args, edition + "_publication"), args.ledgers, work, edition)
    if args.stage in ("seal", "all"):
        seal(work)


if __name__ == "__main__":
    main()
