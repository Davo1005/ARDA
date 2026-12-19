"""Check the dispatch locker against Waxwing poses and fresh 60 Hz native routes.

Run ParallaxArrivals --world coil on each publication first. Both servers are
needed for --stage seal to compare the actual static triangles.
"""
import argparse
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from fender_visibility import checked, runs
from waxwing_visibility import TRIANGLES, WAXWING, courier_checks, courier_rays
from wildleaf_visibility import (GAIT, KESTREL, OPEN, SAMPLE, VIEWS, actor, archived, load, local_views,
                                 measure, native, original, probe_path, query, race_views, sample_floor,
                                 verify_inputs, view_pair, write)

ARCHIVE = Path(__file__).resolve().parents[1] / "verification/arda-worlds/waxwing/motion"
WINDOW = range(32, 43)
MESH = "coil-rivet"


def history(work):
    """Use prior readings only after matching build, footsteps and both native policies."""
    report = load(ARCHIVE / "waxwing-sight.json")
    routes = load(work / "before-equipment.json")
    assert all(routes[k] == v for k, v in report["builds"]["after"].items())
    reference = checked(ARCHIVE, report["inputs"])
    assert all(routes[k] == reference[k] for k in ("sites", "routes"))
    assert load(work / "before-contact.json")["assignments"] == reference["assignments"]
    assert load(work / "before-parked.json")["assignments"] == reference["parked"]
    samples = checked(ARCHIVE, report["samples"])
    assert sum(len(v) for v in samples.values()) == report["pairedComparisons"] == 20568
    return {mode: {k: v["after"] for k, v in series.items()} for mode, series in samples.items()}


def focus(label):
    return label.get("assignment", "").startswith("c2-a2-") and label["tick"] in WINDOW


def photo(key, label):
    if focus(label):
        return label["tick"] in (35, 36, 37, 38) and label["site"] == "aim"
    return key in {
        "locker/south/SS/out/0", "locker/south/SS/out/8", "locker/south/CC/back/124",
        "locker/north/SS/out/64", "locker/north/SS/out/67", "locker/north/CC/back/8",
    }


NORTH = {"c2-a5": (107,), "c2-a7": (108,), "c4-a5": (30,), "c6-a3": (40, 41), "c6-a8": (1, 2, 3)}


def north_views(page, ledger):
    inputs, labels = {}, {}
    for a in ledger["assignments"]:
        seq = a["samples"]
        pair = seq[0]["cyan"]["id"] + "-" + seq[0]["amber"]["id"]
        name = pair + "-" + (a["cyanMark"] + a["amberMark"]).lower()
        ticks = NORTH[pair]
        for camera, rival, direction in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            targets = [actor(s[rival]) for s in seq[:ticks[-1]+2]]
            poses = page.evaluate(GAIT, [dict(tick=i, actor=p) for i, p in enumerate(targets)])
            for t in range(ticks[0] - 1, ticks[-1] + 2):
                s = seq[t]
                observer, line = actor(s[camera]), s[direction]
                assert t == s["tick"]
                exact = {**poses[t], **{k: targets[t][k] for k in ("x", "y", "z", "yaw")}}
                for label, angle, target in (("aim", line["aimYaw"], poses[t]), ("native", line["aimYaw"], exact),
                                             ("travel", observer["yaw"], poses[t])):
                    key = f"{name}/{observer['id']}/{label}/{t}"
                    labels[key] = dict(site=label, tick=t, assignment=name,
                                       pulse=line["pulseReaches"], sight=line["torsoSight"])
                    inputs[key] = query({**observer, "yaw": angle}, target, t)
    assert len(inputs) == 216
    return inputs, labels


def record_north(page, work, edition, mode, revision, changes):
    ledger = load(work / f"{edition}-north.json")
    assert ledger["mapRevision"] == revision
    inputs, labels = north_views(page, ledger)
    rows = measure(page, inputs)
    if edition == "after":
        prior = load(work / "before" / mode / "north.json")
        assert prior["labels"] == labels
        for key, y in rows.items():
            x = prior["rows"][key]
            if x != y:
                changes[key] = inputs[key], x, y
    if mode == "640-off":
        write(work / f"{edition}-north-floors.json", sample_floor(page, inputs))
    write(work / edition / mode / "north.json", dict(revision=revision, rows=rows, labels=labels, photos={}))


def record(url, work, edition, mode, prior):
    dest = work / edition / mode
    dest.mkdir(parents=True, exist_ok=True)
    width, height, smooth = VIEWS[mode]
    equipment, moving, parked = [load(work / f"{edition}-{name}.json") for name in WAXWING.groups]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", WAXWING.world))
        assert revision == equipment["revision"] == moving["mapRevision"] == parked["mapRevision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        cache, floors, changes = {}, {}, {}
        for group in ("contact", "parked", "equipment"):
            if group == "equipment":
                inputs, labels = local_views(page, equipment)
            else:
                inputs, labels = race_views(page, moving, parked, group == "parked", WAXWING)
            assert len(inputs) == WAXWING.expected[WAXWING.groups.index(group)]
            if mode == "640-off":
                floors.update(sample_floor(page, inputs))
            tokens = {k: json.dumps(q, sort_keys=True, separators=(",", ":")) for k, q in inputs.items()}
            fresh = {k for k, l in labels.items() if focus(l) or l["site"] == "locker"}
            selected = fresh if edition == "before" else inputs.keys()
            batch = {v: inputs[k] for k, v in tokens.items() if k in selected and v not in cache}
            cache.update(measure(page, batch))
            rows = {k: cache[v] if k in selected else prior[k] for k, v in tokens.items()}
            if edition == "before":
                assert all(rows[k] == prior[k] for k in fresh)
            else:
                base = load(work / "before" / mode / f"{group}.json")
                assert base["labels"] == labels
                for k, y in rows.items():
                    x = base["rows"][k]
                    if x != y:
                        changes[k] = (inputs[k], x, y)
            photos = {}
            if mode == "640-off":
                for k, label in labels.items():
                    if photo(k, label):
                        name = k.replace("/", "-") + ".png"
                        original(page, inputs[k]).save(dest / name)
                        photos[k] = name
            write(dest / f"{group}.json", dict(revision=revision, rows=rows, labels=labels, photos=photos))
            print(edition, mode, group, len(rows), "changed so far", len(changes), flush=True)
        record_north(page, work, edition, mode, revision, changes)
        if floors:
            write(work / f"{edition}-floors.json", floors)
            write(work / f"{edition}-grid.json", WAXWING.floor_grid(page, revision))


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, replace(KESTREL, world=WAXWING.world))
    for group in ("contact", "parked", "north"):
        shutil.copyfile(ledgers / f"{edition}-coil-{group}.json", work / f"{edition}-{group}.json")
    baseline = history(work) if edition == "before" else {}
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode, baseline.get(mode)) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, dest, saved):
    """Reverse the new mesh only. Verify both readings and retain exact pixel losses."""
    face_count = page.evaluate("""id => {
        const scene=view.scene, m=scene.meshes.find(x=>x.id===id);
        if (!m?.decoration || !m.faces.length) throw Error("Missing decorative locker guard");
        const meshes=scene.meshes.map(x=>x.id===id ? {...x,faces:[]} : x);
        view.depot.setScene({...scene,meshes},"tokyo");
        return m.faces.length;
    }""", MESH)
    source = SAMPLE.replace("return {body:r.v.length", "return {pixels:Array.from(r.v),body:r.v.length")
    assert source != SAMPLE
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", source)
    queries = {k: q for k, (q, _, _) in saved.items()}
    original_rows = measure(page, queries)
    page.evaluate("() => view.depot.setScene(view.scene, 'tokyo')")
    restored = measure(page, queries)
    occlusions, differences = {}, {}
    confirmed = 0
    for k, (_, old, new) in saved.items():
        a, b = [{p // 256: p % 256 for p in rows[k].pop("pixels", [])} for rows in (original_rows, restored)]
        x, y = original_rows[k], restored[k]
        for original, replayed in ((old, x), (new, y)):
            assert original["bodyHash"] == replayed["bodyHash"] and bool(original["onBody"]) == bool(replayed["onBody"]), k
            assert all(original[f] == replayed[f] for f in ("body", "alpha", "unobstructed", "box"))
        if old != x or new != y:
            differences[k] = dict(before=x, after=y)
        confirmed += x != y
        assert len(a) == old["body"] and len(b) == new["body"]
        if a != b:
            common = a.keys() & b.keys()
            occlusions[k] = dict(removed=sorted(a.keys() - b.keys()), added=sorted(b.keys() - a.keys()),
                                 reduced=sorted(i for i in common if b[i] < a[i]),
                                 increased=sorted(i for i in common if b[i] > a[i]))
    write(dest / "isolation.json", dict(reproduced=len(saved), faces=face_count, occlusions=occlusions,
                                        differentRGB=differences, confirmed=confirmed))
    print(dest.name, "reproduced", len(saved), "changed masks", len(occlusions), flush=True)


def replay(urls, work, mode):
    """Recapture every discrepancy on the actual Waxwing server before isolating its cause."""
    width, height, smooth = VIEWS[mode]
    keys, originals, results, queries = {}, {}, {}, {}
    for group in (*WAXWING.groups, "north"):
        a, b = [load(work / e / mode / f"{group}.json") for e in urls]
        keys[group] = [k for k, x in a["rows"].items() if x != b["rows"][k]]
        originals.update(a["rows"])
        results.update(b["rows"])
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in urls.items():
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(url.rstrip("/") + "/health")
            rev = page.evaluate(OPEN.replace("gyumri", WAXWING.world))
            assert rev == load(work / f"{edition}-equipment.json")["revision"]
            page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
            page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
            if edition == "before":
                equipment, moving, parked = [load(work / f"before-{g}.json") for g in WAXWING.groups]
                for group, affected in keys.items():
                    if not affected:
                        continue
                    if group == "equipment":
                        inputs, _ = local_views(page, equipment)
                    elif group == "north":
                        inputs, _ = north_views(page, load(work / "before-north.json"))
                    else:
                        inputs, _ = race_views(page, moving, parked, group == "parked", WAXWING)
                    queries.update({k: inputs[k] for k in affected})
                direct = measure(page, queries)
                refreshed = {k: x for k, x in direct.items() if x != originals[k]}
                write(work / "before" / mode / "refreshed.json", refreshed)
                print(mode, "recaptured", len(direct), "RGB refresh", len(refreshed), flush=True)
                assert all(v["bodyHash"] == originals[k]["bodyHash"] and
                           bool(v["onBody"]) == bool(originals[k]["onBody"]) for k, v in refreshed.items())
                changes = {k: (q, direct[k], results[k]) for k, q in queries.items() if direct[k] != results[k]}
            else:
                isolate(page, work / "after" / mode, changes)
            page.close()


def replay_all(urls, work):
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(replay, urls, work, mode) for mode in VIEWS]
        for job in jobs:
            job.result()


def extra_photos(page, work, edition):
    """Show the last sliver at tick 34 even if it disappears after fitting the guard."""
    dest = work / edition / "640-off"
    data = load(dest / "contact.json")
    page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=640, height=360, smooth=False))
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
    inputs, _ = race_views(page, load(work / f"{edition}-contact.json"),
                           load(work / f"{edition}-parked.json"), False, WAXWING)
    samples = {k: inputs[k] for k in ("c2-a2-ab/c2/aim/34", "c2-a2-ba/c2/aim/34")}
    for key, r in measure(page, samples).items():
        assert r == data["rows"][key]
        name = key.replace("/", "-") + ".png"
        original(page, samples[key]).save(dest / name)
        data["photos"][key] = name
    write(dest / "contact.json", data)


def static_checks(work, urls, builds):
    rays, clear = courier_rays(work)
    north = load(work / "after-north.json")
    assert north["assignments"] == load(work / "before-north.json")["assignments"]
    corners = set()
    for a in north["assignments"]:
        seq = a["samples"]
        pair = seq[0]["cyan"]["id"] + "-" + seq[0]["amber"]["id"]
        marks = (a["cyanMark"] + a["amberMark"]).lower()
        ticks = NORTH[pair]
        for t in range(ticks[0] - 1, ticks[-1] + 2):
            s = seq[t]
            k = f"{pair}-{marks}/{t}"
            rays[k] = [[s[seat][axis] for axis in ("x", "torsoY", "z")] for seat in ("cyan", "amber")]
            if t in ticks:
                assert any(f["index"] == 107 for f in s["cyanToAmber"]["centreHit"]["faces"])
                corners.add(k)
    trials = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in urls.items():
            page = browser.new_page(viewport={"width": 640, "height": 360})
            page.goto(url.rstrip("/") + "/health")
            assert page.evaluate(OPEN.replace("gyumri", WAXWING.world)) == builds[edition]["revision"]
            trials[edition] = dict(zip(rays, page.evaluate(TRIANGLES, list(rays.values())), strict=True))
            extra_photos(page, work, edition)
            page.close()
    old, new = trials["before"], trials["after"]
    trace = load(ARCHIVE / "waxwing-sight.json")["staticGeometry"]["intersections"]
    assert {k: old[k] for k in clear} == checked(ARCHIVE, trace)
    guards = {k: [v for v in hits if v[0] == MESH] for k, hits in new.items()}
    for k in rays:
        assert old[k] == [v for v in new[k] if v[0] != MESH]
    assert len(clear) == 1940 and sum(clear.values()) == 1094
    assert all(clear[k] == (not new[k]) for k in clear)
    repairs = [k for k in clear if not old[k] and new[k]]
    assert len(repairs) == 4 and all(k.endswith("/36") and guards[k] for k in repairs)
    assert len(corners) == 16 and all(guards[k] for k in corners)
    north_hits = {k: dict(before=old[k], after=new[k]) for k in sorted(rays.keys() - clear.keys())}
    return dict(segments=len(clear), clear=sum(clear.values()), staticHitsBefore=sum(bool(old[k]) for k in clear),
                staticHitsAfter=sum(bool(new[k]) for k in clear), guardOnly=True,
                repairs={k: guards[k] for k in repairs}, north={k: guards[k] for k in sorted(corners)},
                reference=trace, samples=archived(work / "sealed", "rivets.json.gz", dict(
                    added={k: v for k, v in guards.items() if k in clear and v}, north=north_hits)),
                method="Intersect each native torso segment with the static faces in instance coordinates. "
                       "Require identical results after excluding coil-rivet. Each hit lists mesh, face index, "
                       "material and fraction along the segment from Cyan. The northern control includes "
                       "neighbouring ticks and retains other blockers between the guard and Amber.")


def seal(work, urls):
    builds, routes, floors = verify_inputs(work, WAXWING)
    grids = [load(work / f"{e}-grid.json") for e in builds]
    for grid, build in zip(grids, builds.values(), strict=True):
        assert grid.pop("revision") == build["revision"]
    assert grids[0] == grids[1]
    north_floors = [load(work / f"{e}-north-floors.json") for e in builds]
    assert north_floors[0] == north_floors[1] and len(north_floors[0]) == 144
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    static = static_checks(work, urls, builds)
    baseline = history(work)
    previous = load(ARCHIVE / "waxwing-sight.json")
    assert floors == previous["floorLookup"] and grids[0] == previous["floorGrid"]
    counts, sequences, changed, photos, north, refresh = {}, {}, {}, [], {}, {}
    total = Counter()
    for mode in VIEWS:
        refresh[mode] = load(work / "before" / mode / "refreshed.json")
        isolation = load(work / "after" / mode / "isolation.json")
        masks = isolation.pop("occlusions")
        replayed = isolation.pop("differentRGB", {})
        isolation["rgbReadingDifferences"] = len(replayed)
        isolation.setdefault("confirmed", isolation["reproduced"])
        buckets, timeline, edits, losses = {}, {}, {}, {}
        north[mode] = {}
        for group, size in zip((*WAXWING.groups, "north"), (*WAXWING.expected, 216), strict=True):
            a, b = [load(work / e / mode / f"{group}.json") for e in builds]
            assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
            assert a["labels"] == b["labels"] and a["photos"] == b["photos"]
            assert a["rows"].keys() == b["rows"].keys() == b["labels"].keys()
            assert len(b["rows"]) == size
            stats = Counter()
            for k, label in b["labels"].items():
                reference, y = a["rows"][k], b["rows"][k]
                x = refresh[mode].get(k, reference)
                assert reference["bodyHash"] == x["bodyHash"] and bool(reference["onBody"]) == bool(x["onBody"])
                if group == "north":
                    north[mode][k] = dict(**label, before=x, after=y)
                else:
                    assert baseline[mode][k] == reference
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
                stats["playableVisible"] += playable and bool(y["onBody"])
                stats["playableOutside"] += playable and not y["unobstructed"]
                stats["removedPixels"] += removed
                stats["addedPixels"] += added
                stats["reducedAlpha"] += len(delta.get("reduced", ()))
                stats["increasedAlpha"] += len(delta.get("increased", ()))
                stats["partialBodyLoss"] += bool(removed and y["body"])
                stats["playablePartialBodyLoss"] += bool(playable and removed and y["body"])
                stats["lostActors"] += lost
                stats["lostPlayableActors"] += lost and playable
                stats["newlyVisible"] += not x["onBody"] and bool(y["onBody"])
                if playable and not y["onBody"]:
                    assert not y["unobstructed"] and label["site"] == "travel", k
                if lost:
                    assert not playable and focus(label) and k.endswith(("/c2/aim/34", "/c2/parked/34")), k
                    losses[k] = dict(before=x["body"], after=y["body"], pulse=playable)
                if x != y:
                    edits[k] = dict(before=x, after=y, pulse=playable,
                                    pixels={name: runs(indices) for name, indices in delta.items() if indices})
                    if k in replayed:
                        edits[k]["replay"] = replayed[k]
                if focus(label):
                    path = k.rsplit("/", 1)[0]
                    series = timeline.setdefault(path, dict(before=[], after=[]))
                    assert label["tick"] == WINDOW.start + len(series["before"])
                    series["before"].append(x["body"])
                    series["after"].append(y["body"])
                    if label["tick"] == 37 and label["site"] != "travel":
                        assert playable and x["onBody"] and y["onBody"]
                if k in b["photos"]:
                    name = b["photos"][k]
                    different = (work / "before" / mode / name).read_bytes() != (work / "after" / mode / name).read_bytes()
                    photo_pair = view_pair(out, work, mode, k, name, dict(after=y), different)
                    photo_pair["files"].setdefault("before", photo_pair["files"]["after"])
                    photos.append({**photo_pair, "beforeBody": x["body"], "pulse": playable})
            buckets[group] = dict(stats)
            total.update(stats)
        assert len(timeline) == 16 and all(len(v["before"]) == len(WINDOW) for v in timeline.values())
        assert len(edits) == isolation["reproduced"] and masks.keys() <= edits.keys()
        counts[mode] = dict(checks=buckets, isolation=isolation, blockedLosses=losses)
        sequences[mode], changed[mode] = timeline, edits

    assert total["pairs"] == 20568 + 648 and not total["lostPlayableActors"]
    report = dict(builds=builds, world=WAXWING.world, nativeWalks=len(routes["routes"]),
                  nativeMatched=True, floorLookup=floors, floorGrid=grids[0],
                  northFloorLookup=archived(out, "north-feet.json.gz", north_floors[0]),
                  additionalFloorSamples=2 * len(north_floors[0]), pairedComparisons=total["pairs"],
                  totals=dict(total), modes=counts, staticGeometry=static, courier=courier_checks(work),
                  firstTick=WINDOW.start, lastTick=WINDOW.stop-1, bodyPixels=sequences, photos=photos,
                  reference=dict(release="Waxwing", poses=previous["inputs"], samples=previous["samples"]),
                  recaptured=archived(out, "recaptured.json.gz", refresh),
                  changes=archived(out, "changes.json.gz", changed), north=archived(out, "north.json.gz", north),
                  methods=[
                      "Compare all 20,568 Waxwing readings after checking the archived poses and samples. "
                      "Recapture every locker walk and C2/A2 ticks 32–42 on the original server. Require "
                      "exact agreement before comparing each release frame. Include 648 fresh comparisons "
                      "on the north side, both cameras at each corner tick and one tick either side.",
                      "Aim tracks torso bearing with interpolated gait. Native uses exact rival positions. "
                      "Travel keeps the walking camera heading. Parked holds the first arrival. Body alpha "
                      "excludes boot shadows and includes held equipment. Test natural colour separately.",
                      "Where any reading differs, replay it on the Waxwing server. Store changed baseline "
                      "colour readings separately and require the same exact alpha and visible status. "
                      "For each changed release reading suppress coil-rivet only. Require the prior alpha map and "
                      "restore the new alpha after reinstating the guard. Require the same visible status in "
                      "natural colour and retain both RGB measurements when replay values vary. Each key records "
                      "readings and exact pixel runs [start, length] with start = y * width + x, top-left "
                      "origin. Reduced and increased denote alpha changes on retained pixels."
                  ])
    write(out / "rivet-sight.json", report)
    print(dict(total), len(photos), "photo pairs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    for name in ("before_publication", "after_publication", "ledgers", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    urls = dict(before=args.before_url, after=args.after_url)
    for edition, url in urls.items():
        if args.stage in (edition, "all"):
            run(url, getattr(args, edition + "_publication"), args.ledgers, work, edition)
    if args.stage in ("after", "all"):
        replay_all(urls, work)
    if args.stage in ("seal", "all"):
        seal(work, urls)


if __name__ == "__main__":
    main()
