"""Check Rosevault's relay with the live moving pair, both marks and prior roster recipients.

Run RosevaultArrivals for each publication first. Contact and relay ledgers must
belong to the corresponding server. Controls run on the gameplay renderer.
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

from waxwing_visibility import TRIANGLES
from wildleaf_visibility import (GAIT, KESTREL, OPEN, SAMPLE, VIEWS, actor, archived, load, local_views,
                                 measure, native, original, probe_path, query, view_pair, write)

WORLD = "yerevan"
MESHES = ("rosevault-bellflower", "rosevault-calls")
TIMES = {"c3-a1": [*range(40, 60), *range(92, 110)], "c5-a3": list(range(142, 157)),
         "c1-a3": list(range(112, 117))}
DETAIL = {"c3-a1": (45, 46, 53, 54, 96, 97, 102, 103), "c5-a3": (148, 149), "c1-a3": (114,)}
DIRECTIONS = (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan"))


def pair_name(row):
    start = row["samples"][0]
    return start["cyan"]["id"] + "-" + start["amber"]["id"]


def relay_views(page, ledger):
    inputs, labels = {}, {}
    for a in ledger["assignments"]:
        pair, seq = pair_name(a), a["samples"]
        if pair not in TIMES:
            continue
        marks = (a["cyanMark"] + a["amberMark"]).lower()
        for camera, rival, field in DIRECTIONS:
            actors = [actor(f[rival]) for f in seq]
            poses = page.evaluate(GAIT, [dict(tick=i, actor=p) for i, p in enumerate(actors)])
            for t in TIMES[pair]:
                f = seq[t]
                assert f["tick"] == t
                observer, shot, pose = actor(f[camera]), f[field], poses[t]
                exact = {**pose, **{k: actors[t][k] for k in ("x", "y", "z", "yaw")}}
                seat = observer["id"]
                for view, yaw, target in (("aim", shot["aimYaw"], pose), ("native", shot["aimYaw"], exact),
                                          ("travel", observer["yaw"], pose)):
                    k = f"{pair}-{marks}/{seat}/{view}/{t}"
                    inputs[k] = query({**observer, "yaw": yaw}, target, t)
                    labels[k] = dict(pair=pair, marks=marks, seat=seat, view=view, tick=t,
                                     pulse=shot["pulseReaches"], sight=shot["torsoSight"])
    assert len(inputs) == 12 * sum(len(v) for v in TIMES.values())
    return inputs, labels


def occupied_views(ledger):
    """Aim at the advancing rival while measuring the actual occupied-room victim."""
    inputs, labels = {}, {}
    for a in ledger["assignments"]:
        pair, seq = pair_name(a), a["samples"]
        marks = (a["cyanMark"] + a["amberMark"]).lower()
        assert pair in ("c1-a7", "c5-a7")
        for t, f in enumerate(seq):
            assert f["tick"] == t
            occupied = f["occupied"]
            assert occupied["cyanRecipient"] == ("a3" if t <= 20 else "a7")
            assert occupied["amberRecipient"] == ("c1" if t else None)
            if t > 23 and t < 59:
                continue
            roster = {k: actor(v) for k, v in ledger["rosterAtSpawn"].items()}
            for side in ("cyan", "amber"):
                roster[f[side]["id"]] = actor(f[side])
            assert len(roster) == 16
            for camera, rival, field in DIRECTIONS:
                observer = {**actor(f[camera]), "yaw": f[field]["aimYaw"]}
                seat = observer["id"]
                recipient = occupied[camera + "Recipient"]
                target = recipient or f[rival]["id"]
                k = f"{pair}-{marks}/{seat}/occupied/{t}"
                q = query(observer, roster[target], t)
                q["actors"] = [p for k, p in roster.items() if k != seat]
                inputs[k] = q
                labels[k] = dict(pair=pair, marks=marks, seat=seat, view="occupied", tick=t, target=target,
                                 pulse=recipient is not None, recipient=recipient)
    assert len(inputs) == 208
    return inputs, labels


def photograph(k, label):
    if label.get("view") == "aim":
        return label["tick"] in DETAIL[label["pair"]] and (
            label["marks"] == "ab" or label["tick"] in (46, 54, 97, 149))
    if label.get("view") == "occupied":
        return label["pair"] == "c5-a7" and label["marks"] == "ab" and label["tick"] in (20, 21)
    return k in {"relay/west/SS/out/8", "relay/east/SS/out/8",
                 "relay/west/CC/out/0", "relay/east/CC/out/0"}


def floor_checks(page, inputs):
    points = {k: [[p["x"], p["z"]] for p in (q["camera"], *q["actors"])]
              for k, q in inputs.items() if "/travel/" not in k}
    bounds = [[-4, 2, -6, -2], [-5, 0, -1, 6]]
    points["grid"] = [[x / 10, z / 10] for a, b, c, d in bounds
                      for x in range(10 * a, 10 * b + 1) for z in range(10 * c, 10 * d + 1)]
    readings = page.evaluate("""groups => Object.fromEntries(Object.entries(groups).map(([k, g]) =>
        [k, g.map(([x,z]) => [x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z)])]))""", points)
    raw = json.dumps(readings, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return dict(bounds=bounds, grid=len(points["grid"]), feet=sum(map(len, points.values())) - len(points["grid"]),
                sha256=hashlib.sha256(raw).hexdigest())


def record(url, work, edition, mode):
    dest = work / edition / mode
    dest.mkdir(parents=True, exist_ok=True)
    width, height, smooth = VIEWS[mode]
    equipment, primary, occupied = (load(work / f"{edition}-{k}.json") for k in ("equipment", "relay", "contact"))
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", WORLD))
        assert revision == equipment["revision"] == primary["mapRevision"] == occupied["mapRevision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        inputs, labels = relay_views(page, primary)
        questions, notes = occupied_views(occupied)
        inputs.update(questions)
        labels.update(notes)
        questions, notes = local_views(page, equipment)
        for key in questions:
            if key.startswith("relay/"):
                inputs[key], labels[key] = questions[key], notes[key]
        assert len(inputs) == len(labels) == 1256
        if mode == "640-off":
            write(work / f"{edition}-floors.json", floor_checks(page, inputs))
        keys = {k: json.dumps(q, separators=(",", ":"), sort_keys=True) for k, q in inputs.items()}
        unique = measure(page, {v: inputs[k] for k, v in keys.items()})
        rows = {k: unique[v] for k, v in keys.items()}
        photos = {}
        if mode == "640-off":
            for k, label in labels.items():
                if photograph(k, label):
                    name = k.replace("/", "-") + ".png"
                    original(page, inputs[k]).save(dest / name)
                    photos[k] = name
        write(dest / "samples.json", dict(revision=revision, labels=labels, rows=rows, photos=photos))
        print(edition, mode, len(rows), "views", len(photos), "photos", flush=True)
        if edition == "after":
            prior = load(work / "before" / mode / "samples.json")
            assert prior["labels"] == labels
            changes = {k: (inputs[k], prior["rows"][k], y) for k, y in rows.items() if prior["rows"][k] != y}
            isolate(page, dest, changes)


def isolate(page, dest, changes):
    counts = page.evaluate("""ids => {
        const s = view.scene, selected = s.meshes.filter(m => ids.includes(m.id));
        if (selected.length !== ids.length || selected.some(m => !m.decoration || !m.faces.length))
            throw Error("Missing decorative relay parts");
        const meshes = s.meshes.map(m => ids.includes(m.id) ? {...m,faces:[]} : m);
        view.depot.setScene({...s, meshes}, "yerevan");
        return Object.fromEntries(selected.map(m => [m.id, m.faces.length]));
    }""", list(MESHES))
    inputs = {k: q for k, (q, _, _) in changes.items()}
    blank = measure(page, inputs)
    page.evaluate("() => view.depot.setScene(view.scene, 'yerevan')")
    restored = measure(page, inputs)
    rgb = {}
    for k, (_, old, new) in changes.items():
        for a, b in ((old, blank[k]), (new, restored[k])):
            assert a["bodyHash"] == b["bodyHash"] and a["unobstructed"] == b["unobstructed"], k
            assert bool(a["onBody"]) == bool(b["onBody"]), k
        if old != blank[k] or new != restored[k]:
            rgb[k] = dict(without=blank[k], restored=restored[k])
    write(dest / "control.json", dict(faces=counts, replayed=len(inputs), rgb=rgb))
    print(dest.name, "isolated", len(inputs), "RGB differences", len(rgb), flush=True)


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, replace(KESTREL, world=WORLD))
    for name in ("relay", "contact"):
        shutil.copyfile(ledgers / f"{edition}-rosevault-{name}.json", work / f"{edition}-{name}.json")
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode) for mode in VIEWS]
        for job in jobs:
            job.result()


def controls(url, work, edition):
    """Check the full relay tape and the ally standing across an occupied shot."""
    relay, occupied = [load(work / f"{edition}-{name}.json") for name in ("relay", "contact")]
    rays = {}
    for a in relay["assignments"]:
        pair = pair_name(a)
        marks = (a["cyanMark"] + a["amberMark"]).lower()
        for frame in a["samples"]:
            k = f"{pair}-{marks}/{frame['tick']}"
            rays[k] = [[frame[team][field] for field in ("x", "torsoY", "z")] for team in ("cyan", "amber")]
    assert len(rays) == 1026
    src = work / edition / "640-off"
    rows = load(src / "samples.json")["rows"]
    poses, labels = occupied_views(occupied)
    altered = {}
    for key, pose in poses.items():
        label = labels[key]
        if not label["pulse"] or rows[key]["body"]:
            continue
        ally = {"c5": "c1", "a7": "a3"}[label["seat"]]
        reduced = [p for p in pose["actors"] if p["id"] != ally]
        assert len(reduced) == 14 and ally != pose["target"]
        altered[key] = {**pose, "actors": reduced}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": 640, "height": 360})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", WORLD))
        assert revision == relay["mapRevision"] == occupied["mapRevision"]
        hits = dict(zip(rays, page.evaluate(TRIANGLES, list(rays.values())), strict=True))
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=640, height=360, smooth=False))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        omitted = measure(page, altered)
        if edition == "before":
            for key in ("c5-a7-ab/c5/occupied/20", "c5-a7-ab/a7/occupied/1"):
                name = key.replace("/", "-")
                original(page, poses[key]).save(src / f"{name}-full.png")
                original(page, altered[key]).save(src / f"{name}-ally-removed.png")
        write(work / f"{edition}-controls.json", dict(revision=revision, hits=hits, omitted=omitted))
        print(edition, len(hits), "static segments", len(omitted), "recipient checks",
              sum(bool(r["onBody"]) for r in omitted.values()), "visible without intervening ally", flush=True)


def static_report(out, ledger, before, after):
    mismatches = {"before": [], "after": []}
    clear, restored = 0, {}
    for a in ledger["assignments"]:
        pair = pair_name(a)
        marks = (a["cyanMark"] + a["amberMark"]).lower()
        for s in a["samples"]:
            k = f"{pair}-{marks}/{s['tick']}"
            x, y = before[k], after[k]
            clear += s["cyanToAmber"]["torsoSight"]
            assert s["cyanToAmber"]["torsoSight"] == s["amberToCyan"]["torsoSight"]
            assert x == [hit for hit in y if hit[0] not in MESHES]
            for name, hits in (("before", x), ("after", y)):
                if s["cyanToAmber"]["torsoSight"]:
                    assert not hits, k
                elif not hits:
                    mismatches[name].append(k)
            if not x and y:
                restored[k] = y
    assert len(before) == len(after) == 1026 and clear == 504
    assert len(mismatches["before"]) == 18
    for marks in ("ab", "ba"):
        for pair, ticks in (("c3-a1", (45, 54, 96, 103, 104, 105)), ("c5-a3", (148,))):
            assert all(f"{pair}-{marks}/{tick}" in restored for tick in ticks)
    return dict(segments=len(before), clear=clear, blockedWithoutSurface=mismatches, repaired=restored,
                intersections=archived(out, "relay-rays.json.gz", dict(before=before, after=after)))


def seal(work):
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    source = {}
    builds = {}
    for edition in ("before", "after"):
        equipment, relay, contact, controls, floor = [load(work / f"{edition}-{name}.json")
                                                       for name in ("equipment", "relay", "contact", "controls", "floors")]
        assert equipment["revision"] == relay["mapRevision"] == contact["mapRevision"] == controls["revision"]
        assert relay["serverSha256"] == equipment["serverSha256"]
        builds[edition] = dict(revision=equipment["revision"], serverSha256=equipment["serverSha256"])
        source[edition] = dict(routes=[r for r in equipment["routes"] if r["site"] == "relay"],
                               relay=relay["assignments"], roster=contact["rosterAtSpawn"],
                               contact=contact["assignments"], floors=floor)
    assert source["before"] == source["after"] and len(source["before"]["routes"]) == 16
    prior, current = [load(work / f"{e}-controls.json") for e in builds]
    geometry = static_report(out, relay, prior["hits"], current["hits"])
    ally = {e: d["omitted"] for e, d in (("before", prior), ("after", current))}
    assert len(ally["before"]) == 84 and ally["before"].keys() == ally["after"].keys()
    assert all(r["onBody"] for group in ally.values() for r in group.values())
    examples = {}
    for key in ("c5-a7-ab-c5-occupied-20", "c5-a7-ab-a7-occupied-1"):
        examples[key] = {}
        for variant in ("full", "ally-removed"):
            name = f"{key}-{variant}.png"
            shutil.copyfile(work / "before" / "640-off" / name, out / "photos" / name)
            examples[key][variant] = f"photos/{name}"
    counts, series, samples, photos, lost = {}, {}, {}, [], []
    total = Counter()
    for mode in VIEWS:
        a, b = [load(work / e / mode / "samples.json") for e in builds]
        assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
        assert a["labels"] == b["labels"] and a["photos"] == b["photos"]
        assert a["rows"].keys() == b["rows"].keys() == b["labels"].keys()
        controls = load(work / "after" / mode / "control.json")
        rgb = controls.pop("rgb")
        groups, records, views = {}, {}, {}
        for k, label in b["labels"].items():
            x, y = a["rows"][k], b["rows"][k]
            assert x["unobstructed"] == y["unobstructed"] and x["box"] == y["box"]
            records[k] = dict(**label, before=x, after=y)
            if k in rgb:
                records[k]["control"] = rgb[k]
            view = label.get("view", "local")
            g = groups.setdefault(view, Counter())
            g["pairs"] += 1
            g["readingsChanged"] += x != y
            g["maskChanges"] += x["bodyHash"] != y["bodyHash"]
            g["fewerPixels"] += x["body"] > y["body"]
            g["pulse"] += label["pulse"]
            g["pulseVisible"] += label["pulse"] and bool(y["onBody"])
            g["pulseOutsideFrame"] += label["pulse"] and not y["unobstructed"]
            g["lostActors"] += bool(x["onBody"]) and not y["onBody"]
            g["newlyVisible"] += not x["onBody"] and bool(y["onBody"])
            if (x["body"] and not y["body"]) or (x["onBody"] and not y["onBody"]):
                lost.append(dict(mode=mode, key=k, pulse=label["pulse"], before=x["body"]))
            if view == "occupied":
                if label["pulse"] and not y["onBody"]:
                    assert k in ally["after"] and not x["onBody"]
                assert bool(x["onBody"]) == bool(y["onBody"])
            elif view != "local":
                path = k.rsplit("/", 1)[0]
                seq = views.setdefault(path, dict(before=[], after=[]))
                assert label["tick"] == TIMES[label["pair"]][len(seq["before"])]
                seq["before"].append(x["body"])
                seq["after"].append(y["body"])
                if view == "aim" and label["tick"] in (46, 97, 149):
                    assert label["pulse"] and x["onBody"] and y["onBody"]
            if k in b["photos"]:
                name = b["photos"][k]
                paths = [work / e / mode / name for e in builds]
                item = view_pair(out, work, mode, k, name, records[k], paths[0].read_bytes() != paths[1].read_bytes())
                item["files"].setdefault("before", item["files"]["after"])
                photos.append({**item, "beforeBody": x["body"], "pulse": label["pulse"]})
        assert len(records) == 1256 and len(views) == 36
        assert controls["replayed"] == sum(g["readingsChanged"] for g in groups.values())
        for g in groups.values():
            total.update(g)
        counts[mode] = dict(views=groups, isolation=controls, rgbReplayDifferences=len(rgb))
        samples[mode], series[mode] = records, views

    assert total["pairs"] == 3768
    report = dict(builds=builds, world=WORLD, nativeMatched=True, nativeWalks=16, floorLookup=floor,
                  pairedComparisons=total["pairs"], totals=total, lost=lost, modes=counts, ticks=TIMES,
                  bodyPixels=series, photos=photos, staticGeometry=geometry,
                  recipients=dict(frames=244, checkedViews=208, hiddenPerMode=84,
                                  allyRemoved640=archived(out, "ally.json.gz", ally), baselineExamples=examples),
                  poses=archived(out, "poses.json.gz", source["before"]),
                  samples=archived(out, "samples.json.gz", samples),
                  methods=[
                      "Compare native movement and all damage recipients in both ledgers. Follow each relay pair "
                      "with both assignments at 60 Hz. Aim uses the 20 Hz rival pose, native uses exact positions "
                      "with interpolated gait, travel retains walking yaw. Each body array uses its pair's tick list.",
                      "At the platform sample the native occupied roster at 0–23, 59 and 60. Both advancing actors "
                      "use their recorded poses and all others stay at spawn. Keep the aim on the advancing rival "
                      "while measuring the actual recipient. Repeat hidden shots at 640 without C1 ahead of C5 "
                      "or A3 ahead of A7. This is a visual control only.",
                      "Measure alpha without boot shadows and natural colour with and without each actor. Replay "
                      "every changed reading with both new meshes removed and restored. Require exact alpha "
                      "and visibility at each step. Store colour variations with those readings.",
                      "Intersect each torso segment with all static triangle fans. Entries list mesh, face, "
                      "material and fraction from Cyan. Floor hash covers key-sorted compact JSON groups of "
                      "[x,z,material,height], including a 10 cm grid in each listed [xMin,xMax,zMin,zMax]."
                  ])
    write(out / "bellflower-sight.json", report)
    print(dict(total), len(photos), "photo pairs", len(geometry["repaired"]), "repaired", flush=True)
    assert not any(row["pulse"] for row in lost)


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
            controls(url, work, edition)
    if args.stage in ("seal", "all"):
        seal(work)


if __name__ == "__main__":
    main()
