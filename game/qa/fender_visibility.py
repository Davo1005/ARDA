"""Measure visibility around the receiver's southwest corner against the Rebate release.

Run ParallaxArrivals --world spindle for each publication first. The optional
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

from tidemark_visibility import TIDEMARK
from wildleaf_visibility import (KESTREL, OPEN, SAMPLE, VIEWS, archived, load, local_views,
                                 measure, native, original, probe_path, race_views, sample_floor,
                                 verify_inputs, view_pair, write)

ARCHIVE = Path(__file__).resolve().parents[1] / "verification/arda-worlds"
SURVEY = TIDEMARK
MESH = "spindle-fender"
WINDOWS = {"c1-a6": range(557, 570), "c6-a3": range(544, 555), "c5-a5": range(92, 103)}


def checked(directory, receipt):
    data = (directory / receipt["file"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == receipt["sha256"]
    return json.loads(gzip.decompress(data))


def archived_run(work):
    """Reconstitute the baseline with Tidemark samples and Rebate's checked delta."""
    old, recent = (ARCHIVE / release / "motion" for release in ("tidemark", "rebate"))
    report = load(recent / "rebate-sight.json")
    assert report["builds"]["before"] == load(old / "tidemark-sight.json")["builds"]["after"]
    equipment = load(work / "before-equipment.json")
    assert all(equipment[k] == v for k, v in report["builds"]["after"].items())
    controls = checked(old, report["reference"]["poses"])
    for key in ("sites", "routes"):
        assert controls[key] == equipment[key]
    for name, key in (("contact", "assignments"), ("parked", "parked")):
        assert controls[key] == load(work / f"before-{name}.json")["assignments"]
    original = checked(old, report["reference"]["samples"])
    history = {mode: {k: v["after"] for k, v in rows.items()} for mode, rows in original.items()}
    for mode, changes in checked(recent, report["changes"]).items():
        for k, change in changes.items():
            assert history[mode][k] == change["before"]
            history[mode][k] = change["after"]
    assert sum(map(len, history.values())) == report["pairedComparisons"] == 20718
    return history


def focus(label):
    assignment = label.get("assignment", "").rsplit("-", 1)[0]
    return label["tick"] in WINDOWS.get(assignment, ())


def photograph(key, label):
    if label["site"] == "aim":
        return label["tick"] in {
            "c1-a6-ab": (560, 561, 563, 565, 566), "c1-a6-ba": (560, 563, 566),
            "c6-a3-ab": (548, 549), "c6-a3-ba": (549,),
            "c5-a5-ab": (97,), "c5-a5-ba": (97,),
        }.get(label["assignment"], ())
    return key in {
        "receiver/east/CC/out/22", "receiver/east/SS/out/20",
        "receiver/west/CC/out/22", "receiver/west/SS/out/20",
        "channel/north/CC/out/33", "channel/north/SS/out/52",
        "channel/south/CC/out/33", "channel/south/SS/out/52",
        "channel/south/CS/back/47", "channel/south/CS/back/49",
        "channel/south/CS/back/52", "channel/south/CS/back/64",
    }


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
            fresh = {k for k in inputs if focus(labels[k])}
            check = fresh if before else inputs.keys()
            batch = {t: inputs[k] for k, t in tokens.items() if k in check and t not in cache}
            cache.update(measure(page, batch))
            rows = {k: cache[t] if k in check else history[k] for k, t in tokens.items()}
            if before:
                assert all(rows[k] == history[k] for k in fresh)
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
            print(edition, mode, family, len(rows), "t97", rows.get("c5-a5-ba/a5/aim/97", {}).get("body"),
                  "changed so far", len(saved), flush=True)
        if before:
            assert history.keys() == all_queries.keys()
        if floors:
            write(work / f"{edition}-floors.json", floors)
            write(work / f"{edition}-grid.json", SURVEY.floor_grid(page, revision))
        if not before:
            isolate(page, dest, saved)


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, replace(KESTREL, world=SURVEY.world))
    for name in ("contact", "parked"):
        shutil.copyfile(ledgers / f"{edition}-spindle-{name}.json", work / f"{edition}-{name}.json")
    history = archived_run(work) if edition == "before" else {}
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode, history.get(mode)) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, dest, saved):
    """Reverse the new mesh only. Verify both readings and retain exact pixel losses."""
    face_count = page.evaluate("""id => {
        const scene=view.scene, m=scene.meshes.find(x=>x.id===id);
        if (!m?.decoration || !m.faces.length) throw Error("Missing decorative fender");
        const meshes=scene.meshes.map(x=>x.id===id ? {...x,faces:[]} : x);
        view.depot.setScene({...scene,meshes},"cape-town");
        return m.faces.length;
    }""", MESH)
    source = SAMPLE.replace("return {body:r.v.length", "return {pixels:Array.from(r.v),body:r.v.length")
    assert source != SAMPLE
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", source)
    queries = {k: q for k, (q, _, _) in saved.items()}
    original_rows = measure(page, queries)
    page.evaluate("() => view.depot.setScene(view.scene, 'cape-town')")
    restored = measure(page, queries)
    occlusions = {}
    for k, (_, old, new) in saved.items():
        a, b = [{p // 256: p % 256 for p in rows[k].pop("pixels", [])} for rows in (original_rows, restored)]
        assert original_rows[k] == old and restored[k] == new, k
        assert len(a) == old["body"] and len(b) == new["body"]
        if a != b:
            common = a.keys() & b.keys()
            occlusions[k] = dict(removed=sorted(a.keys() - b.keys()), added=sorted(b.keys() - a.keys()),
                                 reduced=sorted(i for i in common if b[i] < a[i]),
                                 increased=sorted(i for i in common if b[i] > a[i]))
    write(dest / "isolation.json", dict(reproduced=len(saved), faces=face_count, occlusions=occlusions))
    print(dest.name, "reproduced", len(saved), "changed masks", len(occlusions), flush=True)


def corner_hits(traces):
    """Check the five-tick interruption in both directions, independent of body coverage."""
    hits = {}
    for row in traces["assignments"]:
        seq = row["samples"]
        if (seq[0]["cyan"]["id"], seq[0]["amber"]["id"]) != ("c1", "a6"):
            continue
        marks = (row["cyanMark"] + row["amberMark"]).lower()
        for seat, direction in (("c1", "cyanToAmber"), ("a6", "amberToCyan")):
            series = []
            for tick in range(560, 567):
                shot = seq[tick][direction]
                clear = tick in (560, 566)
                assert seq[tick]["tick"] == tick
                assert shot["pulseReaches"] == shot["torsoSight"] == clear
                for key in ("centreHit", "pulseHit"):
                    hit = shot[key]
                    if clear:
                        assert hit is None
                    else:
                        assert [f["index"] for f in hit["faces"]] == [84]
                h = shot["centreHit"]
                series.append(None if clear else [84, h["x"], h["y"], h["z"]])
            hits[f"c1-a6-{marks}/{seat}"] = series
    assert len(hits) == 4
    return hits


def runs(indices):
    """Lossless consecutive pixel runs, ordered from the top left of the frame."""
    spans = []
    for i in indices:
        if spans and i == sum(spans[-1]):
            spans[-1][1] += 1
        else:
            spans.append([i, 1])
    return spans


def timeline(window, mode, key, label, x, y):
    path = key.rsplit("/", 1)[0]
    series = window.setdefault(path, dict(before=[], after=[]))
    tick = label["tick"]
    pair = label["assignment"].rsplit("-", 1)[0]
    assert tick == WINDOWS[pair].start + len(series["before"])
    series["before"].append(x["body"])
    series["after"].append(y["body"])
    if label["site"] == "travel":
        return
    if pair == "c1-a6" and 560 <= tick <= 566:
        assert label["pulse"] == label["sight"] == (tick in (560, 566))
        assert x["onBody"] and y["onBody"], key
    elif (pair, tick) in (("c5-a5", 97), ("c6-a3", 549)):
        assert label["pulse"] and label["sight"] and y["onBody"] and x == y, key
        if "/a5/" in path:
            assert y["body"] == (5 if mode == "360-off" else 12)


def seal(work):
    builds, traces, lookup = verify_inputs(work, SURVEY)
    history = archived_run(work)
    previous = load(ARCHIVE / "rebate/motion/rebate-sight.json")
    grids = [load(work / f"{e}-grid.json") for e in builds]
    for grid, build in zip(grids, builds.values(), strict=True):
        assert grid.pop("revision") == build["revision"]
    assert grids[0] == grids[1] and grids[0]["positions"] == 42844
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    counts, sequences, changed, photos = {}, {}, {}, []
    total = Counter()
    for mode in VIEWS:
        matched = load(work / "after" / mode / "isolation.json")
        masks = matched.pop("occlusions")
        buckets, window, edits, losses = {}, {}, {}, {}
        for family, expected in zip(SURVEY.groups, SURVEY.expected, strict=True):
            a, b = [load(work / e / mode / f"{family}.json") for e in builds]
            assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
            assert a["labels"] == b["labels"] and a["photos"] == b["photos"]
            assert a["rows"].keys() == b["rows"].keys() == b["labels"].keys()
            assert len(b["rows"]) == expected
            stats = Counter()
            for k, label in b["labels"].items():
                x, y = a["rows"][k], b["rows"][k]
                assert history[mode][k] == x
                assert x["unobstructed"] == y["unobstructed"] and x["box"] == y["box"]
                delta = masks.get(k, {})
                assert (x["bodyHash"] != y["bodyHash"]) == bool(delta)
                removed, added = (len(delta.get(name, ())) for name in ("removed", "added"))
                assert x["body"] - removed + added == y["body"]
                lost = (x["body"] > 0 and not y["body"]) or (x["onBody"] > 0 and not y["onBody"])
                playable = label["pulse"]
                stats["pairs"] += 1
                stats["maskChanges"] += bool(delta)
                stats["colourOnlyChanges"] += x != y and not delta
                stats["pulseReaches"] += playable
                stats["removedPixels"] += removed
                stats["addedPixels"] += added
                stats["reducedAlpha"] += len(delta.get("reduced", ()))
                stats["increasedAlpha"] += len(delta.get("increased", ()))
                stats["partialBodyLoss"] += bool(removed and y["body"])
                stats["playablePartialBodyLoss"] += bool(playable and removed and y["body"])
                stats["lostActors"] += lost
                stats["lostPlayableActors"] += lost and playable
                stats["newlyVisible"] += not x["onBody"] and bool(y["onBody"])
                if lost:
                    assert not playable and k == "channel/south/CS/back/49", k
                    losses[k] = dict(before=x["body"], after=y["body"], pulse=playable)
                if x != y:
                    edits[k] = dict(before=x, after=y, pulse=playable,
                                    pixels={name: runs(indices) for name, indices in delta.items() if indices})
                if focus(label):
                    timeline(window, mode, k, label, x, y)
                if mode == "640-off":
                    assert (k in b["photos"]) == photograph(k, label)
                if k in b["photos"]:
                    photo = view_pair(out, work, mode, k, b["photos"][k], dict(after=y), True)
                    photos.append({**photo, "beforeBody": x["body"], "pulse": playable})
            buckets[family] = dict(stats)
            total.update(stats)
        for pair, ticks in WINDOWS.items():
            subset = [v for key, v in window.items() if key.startswith(pair + "-")]
            assert len(subset) == 12 and all(len(v["before"]) == len(ticks) for v in subset)
        assert len(edits) == matched["reproduced"] and masks.keys() <= edits.keys()
        counts[mode] = dict(checks=buckets, isolation=matched, blockedLosses=losses)
        sequences[mode], changed[mode] = window, edits

    assert total["pairs"] == 20718 and not total["lostPlayableActors"]
    report = dict(builds=builds, world=SURVEY.world, nativeWalks=len(traces["routes"]),
                  nativeMatched=True, floorLookup=lookup, floorGrid=grids[0],
                  pairedComparisons=total["pairs"], totals=dict(total), modes=counts,
                  windows={name: [ticks.start, ticks.stop - 1] for name, ticks in WINDOWS.items()},
                  bodyPixels=sequences, photos=photos, centreHits560to566=corner_hits(traces),
                  reference=dict(**previous["reference"], rebate=previous["changes"]),
                  changes=archived(out, "changes.json.gz", changed),
                  methods=[
                      "Reconstruct Rebate from checked Tidemark poses and readings, then apply the checked Rebate "
                      "changes. Recapture every frame of the three inclusive windows in both assignments, from each "
                      "side. Require exact agreement before testing all poses on the new publication.",
                      "Aim follows torso bearing with 20 Hz gait interpolation. Native uses the exact recorded pose. "
                      "Travel preserves walking yaw. Count visible body pixels without boot shadows. Separately "
                      "compare natural colour with and without the actor. Parts visible over cover do not imply "
                      "that the centre is clear. Centre entries are null when clear or [block, x, y, z].",
                      "For each changed reading remove only spindle-fender and verify the Rebate reading. Restore "
                      "it and verify the Fender reading. Each changed ID contains the native pulse flag, both "
                      "readings and exact pixel locations. Runs are [start, length] using zero-based y * width + x "
                      "from the top left. Reduced and increased refer to alpha changes at retained pixels."
                  ])
    write(out / "fender-sight.json", report)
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
