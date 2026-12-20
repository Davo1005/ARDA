"""Replay the six Fender controls, native walks, C2/A8 and three elevated approaches.

Run ParallaxArrivals with --world spindle for both publications first.
"""
import argparse
import hashlib
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from fender_visibility import (ARCHIVE, KESTREL, OPEN, SAMPLE, SURVEY, VIEWS, WINDOWS, archived, checked,
                               corner_hits, focus, load, local_views, measure, native, original,
                               photograph, probe_path, race_views, runs, sample_floor, timeline,
                               verify_inputs, view_pair, write)

MESH = "spindle-breakline"


def capture(page, inputs, cache):
    tokens = {k: json.dumps(q, sort_keys=True, separators=(",", ":")) for k, q in inputs.items()}
    batch = {t: inputs[k] for k, t in tokens.items() if t not in cache}
    cache.update(measure(page, batch))
    return {k: cache[t] for k, t in tokens.items()}


def readings(page, work, edition, mode, family, inputs, labels, cache, changed, keep, revision):
    dest = work / edition / mode
    rows = capture(page, inputs, cache)
    photos = {}
    if mode == "640-off":
        for key, label in labels.items():
            if keep(key, label):
                name = key.replace("/", "-") + ".png"
                original(page, inputs[key]).save(dest / name)
                photos[key] = name
    if edition == "after":
        prior = load(work / "before" / mode / f"{family}.json")
        assert prior["labels"] == labels and prior["photos"] == photos
        base = prior["rows"]
        changed.update({k: (inputs[k], base[k], v) for k, v in rows.items() if v != base[k]})
        lost = [k for k, v in rows.items() if base[k]["onBody"] and not v["onBody"]]
        print(mode, family, "lost", len(lost), lost[:5], flush=True)
    write(dest / f"{family}.json", dict(revision=revision, labels=labels, rows=rows, photos=photos))
    print(edition, mode, family, len(rows), "changed so far", len(changed), flush=True)


def record(url, work, edition, mode, family_set):
    dest = work / edition / mode
    dest.mkdir(parents=True, exist_ok=True)
    width, height, smooth = VIEWS[mode]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SURVEY.world))
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        cache, changed, floors = {}, {}, {}
        if family_set == "controls":
            equipment, moving, parked = [load(work / f"{edition}-{g}.json") for g in SURVEY.groups]
            assert revision == equipment["revision"] == moving["mapRevision"] == parked["mapRevision"]
            if mode == "640-off":
                write(work / f"{edition}-grid.json", SURVEY.floor_grid(page, revision))
            for family in ("contact", "parked", "equipment"):
                if family == "equipment":
                    inputs, labels = local_views(page, equipment)
                else:
                    inputs, labels = race_views(page, moving, parked, family == "parked", SURVEY)
                assert len(inputs) == SURVEY.expected[SURVEY.groups.index(family)]
                if mode == "640-off":
                    floors.update(sample_floor(page, inputs))
                readings(page, work, edition, mode, family, inputs, labels, cache, changed, photograph, revision)
            if floors:
                write(work / f"{edition}-floors.json", floors)
        else:
            inputs, labels = shoulder(page, work, edition, revision)
            if mode == "640-off":
                write(work / f"{edition}-shoulder-floors.json", sample_floor(page, inputs))
            readings(page, work, edition, mode, "edge", inputs, labels, cache, changed, keep_edge, revision)
        if edition == "after":
            isolate(page, dest, changed, family_set)


def run_group(url, work, edition, family_set):
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode, family_set) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, dest, saved, family_set):
    """Reverse the new mesh only. Verify both readings and retain exact pixel losses."""
    face_count = page.evaluate("""id => {
        const scene=view.scene, m=scene.meshes.find(x=>x.id===id);
        if (!m?.decoration || !m.faces.length) throw Error("Missing decorative shoulder");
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
    write(dest / f"isolation-{family_set}.json", dict(reproduced=len(saved), faces=face_count, occlusions=occlusions))
    print(dest.name, "reproduced", len(saved), "changed masks", len(occlusions), flush=True)


TRAVERSE = {
    "c2-a8": [*range(370, 374), *range(398, 450), *range(536, 544)],
    "c1-a7": list(range(617, 633)), "c2-a7": list(range(628, 655)), "c5-a7": list(range(628, 645)),
}


def traverse_ticks(assignment, name, first):
    ticks = TRAVERSE[name.rsplit("-", 1)[0]]
    assert ticks[-1] < first
    return ticks, [first - 1, first, first + 1, first + 10]


def shoulder(page, work, edition, revision):
    source, frozen = [load(work / f"{edition}-{g}.json") for g in ("shoulder", "shoulder-held")]
    assert source["mapRevision"] == frozen["mapRevision"] == revision
    assert source["serverSha256"] == frozen["serverSha256"] == load(work / f"{edition}-equipment.json")["serverSha256"]
    survey = replace(SURVEY, ticks=traverse_ticks)
    inputs, labels = race_views(page, source, frozen, False, survey)
    held, flags = race_views(page, source, frozen, True, survey)
    assert len(inputs) == 1488 and len(held) == 64
    inputs.update(held)
    labels.update(flags)
    for k, label in list(labels.items()):
        if k.startswith("c2-a8-") and label["site"] == "aim" and 399 <= label["tick"] <= 448:
            q = inputs[k]
            key = k.replace("/aim/", "/crouched/")
            inputs[key] = {**q, "camera": {**q["camera"], "crouching": True},
                           "actors": [{**q["actors"][0], "crouching": True}]}
            labels[key] = {**label, "site": "crouched", "pulse": None, "sight": None}
    assert len(labels) == len(inputs) == 1752
    return inputs, labels


def keep_edge(key, label):
    k = label["assignment"]
    if k.startswith("c2-a8-"):
        if label["site"] == "crouched":
            return k.endswith("-ba") and label["tick"] in (399, 423, 448)
        return label["site"] == "aim" and label["tick"] in (399, 423, 448, 537, 540, 541)
    return label["site"] == "aim" and label["tick"] in {
        "c1-a7-ab": (629, 630), "c2-a7-ab": (649, 650), "c2-a7-ba": (651, 652),
        "c5-a7-ba": (641, 642),
    }.get(k, ())


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, replace(KESTREL, world=SURVEY.world))
    for name in ("contact", "parked", "shoulder", "shoulder-held"):
        shutil.copyfile(ledgers / f"{edition}-spindle-{name}.json", work / f"{edition}-{name}.json")
    for family_set in ("edge", "controls"):
        run_group(url, work, edition, family_set)


def check_baseline(work):
    """Compare the fresh control measurements to the complete Fender record."""
    tidemark, rebate, fender = (ARCHIVE / name / "motion" for name in ("tidemark", "rebate", "fender"))
    report = load(fender / "fender-sight.json")
    ref = report["reference"]
    equipment = load(work / "before-equipment.json")
    assert report["builds"]["after"]["revision"] == equipment["revision"]
    poses = checked(tidemark, ref["poses"])
    for name in ("sites", "routes"):
        assert equipment[name] == poses[name]
    assert poses["assignments"] == load(work / "before-contact.json")["assignments"]
    assert poses["parked"] == load(work / "before-parked.json")["assignments"]
    source = checked(tidemark, ref["samples"])
    prior = {mode: {k: v["after"] for k, v in rows.items()} for mode, rows in source.items()}
    for path, receipt in ((rebate, ref["rebate"]), (fender, report["changes"])):
        for mode, changes in checked(path, receipt).items():
            for k, edit in changes.items():
                assert prior[mode][k] == edit["before"], k
                prior[mode][k] = edit["after"]
    assert sum(map(len, prior.values())) == report["pairedComparisons"] == 20718
    for mode in VIEWS:
        recapture = {}
        for group in SURVEY.groups:
            recapture.update(load(work / "before" / mode / f"{group}.json")["rows"])
        assert recapture == prior[mode]
    return dict(**ref, fender=report["changes"], recaptured=report["pairedComparisons"])


def verify_shoulders(work, builds):
    for family in ("shoulder", "shoulder-held"):
        old, new = [load(work / f"{e}-{family}.json") for e in builds]
        assert old["assignments"] == new["assignments"] and len(old["assignments"]) == 8
        for data, build in zip((old, new), builds.values(), strict=True):
            assert data["mapRevision"] == build["revision"] and data["serverSha256"] == build["serverSha256"]
            assert data["world"] == SURVEY.world and data["tickRate"] == 60
        for a in old["assignments"]:
            seq = a["samples"]
            if (seq[0]["cyan"]["id"], seq[0]["amber"]["id"]) != ("c2", "a8"):
                continue
            for tick in [*range(399, 449), *range(537, 542)]:
                for direction in ("cyanToAmber", "amberToCyan"):
                    shot = seq[tick][direction]
                    assert shot["torsoSight"] == shot["pulseReaches"] == (tick == 541)
                    if tick < 541:
                        assert 84 in [v["index"] for v in shot["centreHit"]["faces"]]
    floors, other = [load(work / f"{e}-shoulder-floors.json") for e in builds]
    assert floors == other and len(floors) == 1256
    raw = json.dumps(floors, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return dict(samples=2 * len(floors), sha256=hashlib.sha256(raw).hexdigest(),
                materialChanges=0, heightChanges=0)


def summarize(rows, labels, after, masks):
    changes, losses = {}, {}
    stats = Counter()
    for key, label in labels.items():
        x, y = rows[key], after[key]
        assert x["unobstructed"] == y["unobstructed"] and x["box"] == y["box"]
        delta = masks.get(key, {})
        assert (x["bodyHash"] != y["bodyHash"]) == bool(delta)
        removed, added = (len(delta.get(name, ())) for name in ("removed", "added"))
        assert x["body"] - removed + added == y["body"]
        lost = (x["body"] > 0 and not y["body"]) or (x["onBody"] > 0 and not y["onBody"])
        playable = label["pulse"] is True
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
            losses[key] = dict(before=x["body"], after=y["body"], pulse=label["pulse"])
        if x != y:
            changes[key] = dict(before=x, after=y, pulse=label["pulse"],
                                pixels={k: runs(indices) for k, indices in delta.items() if indices})
    return stats, changes, losses


def record_window(window, mode, key, label, x, y):
    """Pin the actual C6/A3 opening beside the new lip. Retain older checks elsewhere."""
    pair = label["assignment"].rsplit("-", 1)[0]
    if pair != "c6-a3" or label["tick"] != 549 or label["site"] == "travel":
        timeline(window, mode, key, label, x, y)
        return
    path = key.rsplit("/", 1)[0]
    assert label["pulse"] and label["sight"] and x["onBody"] and y["onBody"]
    assert len(window[path]["before"]) == label["tick"] - WINDOWS[pair].start
    expected_loss = 0
    if mode == "640-off" and "/a3/" in path:
        expected_loss = {"aim": 7, "native": 4}[label["site"]]
    assert x["body"] - y["body"] == expected_loss, key
    window[path]["before"].append(x["body"])
    window[path]["after"].append(y["body"])


def seal(work):
    builds, traces, lookup = verify_inputs(work, SURVEY)
    reference = check_baseline(work)
    extra_feet = verify_shoulders(work, builds)
    grids = [load(work / f"{e}-grid.json") for e in builds]
    for grid, build in zip(grids, builds.values(), strict=True):
        assert grid.pop("revision") == build["revision"]
    assert grids[0] == grids[1] and grids[0]["positions"] == 42844
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    counts, sequences, changed, photos, baseline = {}, {}, {}, [], {}
    total = Counter()
    for mode in VIEWS:
        buckets, window, edits, losses, controls = {}, {}, {}, {}, {}
        for group in ("controls", "edge"):
            matched = load(work / "after" / mode / f"isolation-{group}.json")
            masks = matched.pop("occlusions")
            previous_count = len(edits)
            families = zip(SURVEY.groups, SURVEY.expected, strict=True) if group == "controls" else [("edge", 1752)]
            for family, expected in families:
                a, b = [load(work / e / mode / f"{family}.json") for e in builds]
                assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
                assert a["labels"] == b["labels"] and a["photos"] == b["photos"]
                assert a["rows"].keys() == b["rows"].keys() == b["labels"].keys()
                assert len(b["rows"]) == expected
                stats, differences, lost = summarize(a["rows"], a["labels"], b["rows"], masks)
                assert not edits.keys() & differences.keys()
                edits.update(differences)
                losses.update(lost)
                total.update(stats)
                buckets[family] = stats
                if group == "edge":
                    baseline[mode] = a["rows"]
                    if mode == "640-off":
                        baseline["labels"] = a["labels"]
                for k, label in b["labels"].items():
                    x, y = a["rows"][k], b["rows"][k]
                    if focus(label):
                        record_window(window, mode, k, label, x, y)
                    elif group == "edge":
                        path = k.rsplit("/", 1)[0]
                        line = window.setdefault(path, dict(ticks=[], before=[], after=[]))
                        line["ticks"].append(label["tick"])
                        line["before"].append(x["body"])
                        line["after"].append(y["body"])
                        if label["site"] != "travel" and label["pulse"]:
                            assert x["onBody"] and y["onBody"], k
                    if k in b["photos"]:
                        name = b["photos"][k]
                        paths = [work / e / mode / name for e in builds]
                        different = paths[0].read_bytes() != paths[1].read_bytes()
                        photo = view_pair(out, work, mode, k, name, dict(after=y), different)
                        photo["files"].setdefault("before", photo["files"]["after"])
                        photos.append({**photo, "beforeBody": x["body"], "pulse": label["pulse"]})
            assert matched["reproduced"] == len(edits) - previous_count and masks.keys() <= edits.keys()
            controls[group] = matched
        for pair, ticks in WINDOWS.items():
            subset = [v for key, v in window.items() if key.startswith(pair + "-")]
            assert len(subset) == 12 and all(len(v["before"]) == len(ticks) for v in subset)
        counts[mode] = dict(checks=buckets, isolation=controls, losses=losses)
        sequences[mode], changed[mode] = window, edits

    report = dict(builds=builds, world=SURVEY.world, nativeWalks=len(traces["routes"]),
                  nativeMatched=True, floorLookup=lookup, traverseFeet=extra_feet, floorGrid=grids[0],
                  pairedComparisons=total["pairs"], totals=total, modes=counts,
                  windows={name: [ticks.start, ticks.stop - 1] for name, ticks in WINDOWS.items()},
                  bodyPixels=sequences, photos=photos, centreHits560to566=corner_hits(traces),
                  reference=reference, edgeBaseline=archived(out, "traverse.json.gz", baseline),
                  changes=archived(out, "changes.json.gz", changed),
                  methods=[
                      "Run all 192 native walks using both teams and four posture pairs. Recapture the 20,718 "
                      "Fender controls on Waymark and compare to the checked Tidemark, Rebate and Fender records. "
                      "Take additional poses from the native shoulder and shoulder-held ledgers.",
                      "Aim uses 20 Hz rival interpolation, native restores exact positions with gait, and travel "
                      "keeps walking yaw. Parked samples straddle the first arrival. Crouched is a visual check "
                      "using the same C2/A8 poses with both crouch flags on. It has no native pulse result.",
                      "Measure visible actor and equipment pixels without boot shadows. Also compare natural colour "
                      "with and without the actor. Pixels showing above a screen need not be on a clear centre ray.",
                      "For each changed frame remove only spindle-breakline and restore it. Verify exact readings "
                      "both ways. Changed pixels are [start, length] runs on zero-based y * width + x. Reduced "
                      "and increased count alpha changes on retained pixels."
                  ])
    write(out / "breakline-sight.json", report)
    print(dict(total), len(photos), "photo pairs")
    assert total["pairs"] == 25974 and not total["lostPlayableActors"]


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
