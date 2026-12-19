"""Match actors around four Rosevault platform screens.

Generate both publications' contact, relay, panels, panels-held and panel-damage ledgers
with RosevaultArrivals. Rerun with --stage seal for the report only.
"""
import argparse
import hashlib
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from bellflower_visibility import DIRECTIONS, WORLD, occupied_views, pair_name
from waxwing_visibility import TRIANGLES
from wildleaf_visibility import (GAIT, OPEN, SAMPLE, VIEWS, actor, archived, load, measure,
                                 original, probe_path, query, view_pair, write)

MESH = "rosevault-waymark"
POLICIES = ("panels", "panels-held", "relay")
TICKS = {
    "c5-a3": range(106, 113), "c1-a4": range(127, 134), "c2-a8": range(274, 299),
    "c1-a2": range(105, 111), "c3-a5": range(29, 34), "c3-a6": range(33, 38),
    "c1-a7": range(3), "c5-a7": range(3),
}
PRIOR = {"c3-a1": [*range(44, 57), *range(94, 107)], "c5-a3": range(147, 151),
         "c1-a3": range(112, 116)}
PHOTOS = {
    "c5-a3": (108, 109, 110), "c1-a4": (129, 130, 131),
    "c2-a8": (277, 278, 293, 294), "c1-a2": (107, 108),
    "c3-a5": (31,), "c3-a6": (35,), "c1-a7": (0, 1), "c5-a7": (0, 1),
}


def selected(label):
    if label["view"] == "occupied":
        return label["pair"] == "c5-a7" and label["marks"] == "ab" and label["tick"] in (20, 21)
    if label["tick"] not in PHOTOS.get(label["pair"], ()):
        return False
    if label["pair"] == "c2-a8":
        return label["marks"] == "ba" and label["view"] in ("aim", "hold")
    return label["view"] == "aim" and (label["marks"] == "ab" or label["pair"] in ("c5-a3", "c1-a4"))


def moving_views(page, ledger, policy):
    inputs, labels = {}, {}
    hold = policy == "panels-held"
    for a in ledger["assignments"]:
        pair, seq = pair_name(a), a["samples"]
        if hold and pair != "c2-a8":
            continue
        ticks = (PRIOR if policy == "relay" else TICKS)[pair]
        marks = (a["cyanMark"] + a["amberMark"]).lower()
        for camera, rival, direction in DIRECTIONS:
            frames = []
            for i, s in enumerate(seq[:ticks[-1]+1]):
                p = actor(s[rival])
                if hold and i and s[rival] == seq[i-1][rival]:
                    p["isMoving"] = False
                frames.append(dict(tick=i, actor=p))
            poses = page.evaluate(GAIT, frames)
            for t in ticks:
                assert seq[t]["tick"] == t
                observer, shot = actor(seq[t][camera]), seq[t][direction]
                views = [("hold" if hold else "aim", shot["aimYaw"], poses[t])]
                if not hold:
                    exact = {**poses[t], **{k: seq[t][rival][k] for k in ("x", "y", "z", "yaw")}}
                    views.extend((("native", shot["aimYaw"], exact), ("travel", observer["yaw"], poses[t])))
                for view, angle, target in views:
                    key = f"{pair}-{marks}/{observer['id']}/{view}/{t}"
                    inputs[key] = query({**observer, "yaw": angle}, target, t)
                    labels[key] = dict(pair=pair, marks=marks, seat=observer["id"], view=view,
                                       tick=t, pulse=shot["pulseReaches"], sight=shot["torsoSight"], policy=policy)
    return inputs, labels


def floor_probes(page, inputs):
    groups = {k: [[a["x"], a["z"]] for a in (q["camera"], *q["actors"])]
              for k, q in inputs.items() if "/travel/" not in k}
    bounds = [(-8, 2, -3, 6), (-7, 2, 8, 16)]
    groups["grid"] = [[x / 10, z / 10] for x0, x1, z0, z1 in bounds
                      for x in range(x0 * 10, x1 * 10 + 1) for z in range(z0 * 10, z1 * 10 + 1)]
    values = page.evaluate("""groups => Object.fromEntries(Object.entries(groups).map(([k, g]) =>
        [k, g.map(([x,z]) => [x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z)])]))""", groups)
    raw = json.dumps(values, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return dict(bounds=bounds, grid=len(values["grid"]), feet=sum(map(len, values.values()))-len(values["grid"]),
                sha256=hashlib.sha256(raw).hexdigest())


def render(url, work, edition, mode):
    width, height, smooth = VIEWS[mode]
    dest = work / edition / mode
    dest.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", WORLD))
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        inputs, labels = {}, {}
        for group in (*POLICIES, "contact"):
            ledger = load(work / f"{edition}-{group}.json")
            assert ledger["mapRevision"] == revision and ledger["world"] == WORLD and ledger["tickRate"] == 60
            q, l = occupied_views(ledger) if group == "contact" else moving_views(page, ledger, group)
            assert not (q.keys() & inputs.keys())
            inputs.update(q)
            labels.update(l)
        assert len(inputs) == len(labels) == 1448
        if mode == "640-off":
            write(work / f"{edition}-floor.json", floor_probes(page, inputs))
        tokens = {k: json.dumps(q, sort_keys=True, separators=(",", ":")) for k, q in inputs.items()}
        unique = measure(page, {token: inputs[k] for k, token in tokens.items()})
        rows = {k: unique[token] for k, token in tokens.items()}
        photos = {}
        if mode == "640-off":
            for k, meta in labels.items():
                if selected(meta):
                    name = k.replace("/", "-") + ".png"
                    original(page, inputs[k]).save(dest / name)
                    photos[k] = name
        write(dest / "readings.json", dict(revision=revision, rows=rows, labels=labels, photos=photos))
        print(edition, mode, len(rows), "views", len(photos), "photos", flush=True)
        if edition == "after":
            old = load(work / "before" / mode / "readings.json")
            assert old["labels"] == labels
            changed = {k: (inputs[k], old["rows"][k], y) for k, y in rows.items() if old["rows"][k] != y}
            isolate(page, dest, changed)


def run(url, publication, ledgers, work, edition):
    for name in (*POLICIES, "contact"):
        shutil.copyfile(ledgers / f"{edition}-rosevault-{name}.json", work / f"{edition}-{name}.json")
    data = load(work / f"{edition}-panels.json")
    digest = hashlib.sha256((publication / "PrismYard.Server.dll").read_bytes()).hexdigest()
    assert data["serverSha256"] == digest
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(render, url, work, edition, mode) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, dest, changes):
    counts = page.evaluate("""ids => {
        const s = view.scene, selected = s.meshes.filter(m => ids.includes(m.id));
        if (selected.length !== ids.length || selected.some(m => !m.decoration || !m.faces.length))
            throw Error("Missing decorative Waymark mesh");
        const meshes = s.meshes.map(m => ids.includes(m.id) ? {...m,faces:[]} : m);
        view.depot.setScene({...s, meshes}, "yerevan");
        return Object.fromEntries(selected.map(m => [m.id, m.faces.length]));
    }""", [MESH])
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


def segments(work, edition):
    for policy in POLICIES:
        for a in load(work / f"{edition}-{policy}.json")["assignments"]:
            pair = pair_name(a)
            marks = (a["cyanMark"] + a["amberMark"]).lower()
            for f in a["samples"]:
                if policy == "relay" or f["tick"] in TICKS[pair]:
                    yield f"{policy}/{pair}-{marks}/{f['tick']}", f


def controls(url, work, edition):
    """Repeat occupied shots with just the intervening ally omitted."""
    panels, occupied = [load(work / f"{edition}-{p}.json") for p in ("panels", "contact")]
    rays = {k: [[f[team][field] for field in ("x", "torsoY", "z")] for team in ("cyan", "amber")]
            for k, f in segments(work, edition)}
    src = work / edition / "640-off"
    rows = load(src / "readings.json")["rows"]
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
        assert revision == panels["mapRevision"] == occupied["mapRevision"]
        hits = dict(zip(rays, page.evaluate(TRIANGLES, list(rays.values())), strict=True))
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=640, height=360, smooth=False))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        omitted = measure(page, altered)
        post = load(Path(__file__).resolve().parents[1] / "verification/arda-worlds/bellflower/post/post.json")
        if edition == "before":
            assert revision == post["revision"]
        inputs, labels = moving_views(page, panels, "panels")
        assert len(post["frames"]) == len(post["poses"]) == 12
        for tag, frame in post["frames"].items():
            k = f"c5-a3-{frame['marks'].lower()}/{frame['seat']}/aim/{frame['tick']}"
            assert labels[k]["sight"] == frame["open"] and inputs[k] == post["poses"][tag], k
        write(work / f"{edition}-controls.json", dict(revision=revision, hits=hits, omitted=omitted))
        print(edition, len(hits), "static segments", len(omitted), "recipient checks",
              sum(bool(r["onBody"]) for r in omitted.values()), "visible without intervening ally", flush=True)


def static_report(out, work, before, after):
    counts, repaired, overlaid = {}, {}, {}
    assert before.keys() == after.keys() and len(before) == 1198
    for k, frame in segments(work, "before"):
        x, y = before[k], after[k]
        clear = frame["cyanToAmber"]["torsoSight"]
        assert clear == frame["amberToCyan"]["torsoSight"]
        assert x == [hit for hit in y if hit[0] != MESH], k
        assert bool(y) != clear and not (clear and x), k
        policy = k.split("/")[0]
        group = counts.setdefault(policy, Counter())
        group["segments"] += 1
        group["clear"] += clear
        group["repaired"] += bool(y) and not x
        if y and not x:
            repaired[k] = y
        elif y and y != x:
            overlaid[k] = [hit for hit in y if hit[0] == MESH]
    assert counts["relay"]["clear"] == 504 and counts["relay"]["repaired"] == 2
    assert counts["panels"]["clear"] == 56 and counts["panels"]["repaired"] == 16
    assert counts["panels-held"]["clear"] == 50
    unique = {k.split("/", 1)[1] for k in repaired}
    assert len(unique) == 16
    return dict(segments=len(before), byTape=counts, repaired=repaired, distinctRepaired=len(unique),
                alsoIntercepted=overlaid, intersections=archived(out, "rays.json.gz", dict(before=before, after=after)))


def seal(work):
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    source, builds = {}, {}
    for edition in ("before", "after"):
        ledgers = {name: load(work / f"{edition}-{name}.json") for name in (*POLICIES, "contact")}
        first = ledgers["panels"]
        builds[edition] = dict(revision=first["mapRevision"], serverSha256=first["serverSha256"])
        for name, data in ledgers.items():
            assert data["mapRevision"] == first["mapRevision"]
            if name != "contact":
                assert data["serverSha256"] == first["serverSha256"]
        selected_frames = dict(segments(work, edition))
        source[edition] = dict(frames=selected_frames, contact=ledgers["contact"]["assignments"],
                               roster=ledgers["contact"]["rosterAtSpawn"], floors=load(work / f"{edition}-floor.json"))
        if edition == "before":
            baseline = ledgers
        else:
            for name in ledgers:
                assert baseline[name]["assignments"] == ledgers[name]["assignments"]
    assert source["before"] == source["after"]
    prior, current = [load(work / f"{e}-controls.json") for e in builds]
    assert prior["revision"] == builds["before"]["revision"] and current["revision"] == builds["after"]["revision"]
    geometry = static_report(out, work, prior["hits"], current["hits"])
    ally = {e: d["omitted"] for e, d in (("before", prior), ("after", current))}
    assert len(ally["before"]) == 84 and ally["before"].keys() == ally["after"].keys()
    assert all(r["onBody"] for group in ally.values() for r in group.values())
    counts, series, samples, photos, lost = {}, {}, {}, [], []
    total = Counter()
    for mode in VIEWS:
        a, b = [load(work / e / mode / "readings.json") for e in builds]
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
            view = label["view"]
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
            else:
                if view in ("aim", "native", "hold") and label["pulse"]:
                    assert x["onBody"] and y["onBody"], k
                path = label["policy"] + "/" + k.rsplit("/", 1)[0]
                seq = views.setdefault(path, dict(before=[], after=[]))
                assert label["tick"] == (PRIOR if label["policy"] == "relay" else TICKS)[label["pair"]][len(seq["before"])]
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
        assert len(records) == 1448 and len(views) == 136
        assert controls["replayed"] == sum(g["readingsChanged"] for g in groups.values())
        for g in groups.values():
            total.update(g)
        counts[mode] = dict(views=groups, isolation=controls, rgbReplayDifferences=len(rgb))
        samples[mode], series[mode] = records, views

    assert total["pairs"] == 4344
    report = dict(builds=builds, world=WORLD, nativeMatched=True, floorLookup=source["before"]["floors"],
                  bellflowerPostPoses=12, pairedComparisons=total["pairs"], totals=total, lost=lost, modes=counts,
                  ticks={p: {k: list(v) for k, v in tape.items()} for p, tape in
                         (("panels", TICKS), ("panels-held", {"c2-a8": TICKS["c2-a8"]}), ("relay", PRIOR))},
                  bodyPixels=series, photos=photos, staticGeometry=geometry,
                  panelDamage=substitution_report(out, work, builds),
                  recipients=dict(frames=244, checkedViews=208, hiddenPerMode=84,
                                  allyRemoved640=archived(out, "ally.json.gz", ally)),
                  poses=archived(out, "poses.json.gz", source["before"]),
                  samples=archived(out, "samples.json.gz", samples),
                  methods=[
                      "Use native positions at 60 Hz for both marks and seats. Aim and hold measure the interpolated "
                      "20 Hz target, native uses its exact position with interpolated gait, travel keeps walking yaw. "
                      "Each array follows its named tape and pair. Check all 12 C5/A3 cameras, rivals and opening "
                      "states against Bellflower post/post.json in both builds.",
                      "On occupied ticks 0–23, 59 and 60 place both runners at their recorded positions and "
                      "all other players at spawn. Measure the actual damage recipient. Repeat hidden shots at "
                      "640 without C1 ahead of C5 or A3 ahead of A7 as a visual control. Separately check the "
                      "18 C2 shots at A8 received by A7 in the full room at ticks 277–294 on the reversed route.",
                      "Compare actor masks including equipment without boot shadows. Count colour changes caused "
                      "by the actor in natural light. For each changed reading hide the Waymark mesh and restore it, "
                      "requiring matching alpha and visibility in both states. Keep colour differences with samples.",
                      "Trace each torso segment against static triangle fans. Hits list mesh, face, material and "
                      "fraction from Cyan. Relay repeats two C5/A3 gaps from panels. Hash key-sorted compact JSON "
                      "floor groups [x,z,material,height] with a 10 cm grid in each [xMin,xMax,zMin,zMax]."
                  ])
    write(out / "waymark-sight.json", report)
    print(dict(total), len(photos), "photo pairs", geometry["distinctRepaired"], "repaired", flush=True)
    assert not lost


def substitutions(url, ledgers, work, edition):
    """C2 aims over the hinge at A8 while A7 receives the shot."""
    panels = load(work / f"{edition}-panels.json")
    roster = load(work / f"{edition}-contact.json")["rosterAtSpawn"]
    damage = load(ledgers / f"{edition}-rosevault-panel-damage.json")
    assert damage["mapRevision"] == panels["mapRevision"] and damage["serverSha256"] == panels["serverSha256"]
    assignment = next(a for a in panels["assignments"] if pair_name(a) == "c2-a8" and a["cyanMark"] == "B")
    inputs = {}
    for d in damage["assignments"]:
        if d["full"]["cyanRecipient"] != "a7":
            continue
        assert (d["c"], d["a"], d["mark"], d["hold"]) == (2, 8, "B", False)
        assert d["duel"]["cyanRecipient"] is None and d["full"]["otherRecipientPoses"]["a7"] == roster["a7"]
        tick = d["tick"]
        frame = assignment["samples"][tick]
        seats = {**roster, "a8": frame["amber"], "c2": frame["cyan"]}
        camera = {**actor(seats["c2"]), "yaw": frame["cyanToAmber"]["aimYaw"]}
        q = query(camera, actor(seats["a7"]), tick)
        q["actors"] = [actor(v) for k, v in seats.items() if k != "c2"]
        inputs[str(tick)] = q
    assert list(inputs) == list(map(str, range(277, 295)))
    records = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for mode, (width, height, smooth) in VIEWS.items():
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(url.rstrip("/") + "/health")
            assert page.evaluate(OPEN.replace("gyumri", WORLD)) == panels["mapRevision"]
            page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
            page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
            records[mode] = measure(page, inputs)
            print(edition, mode, "A7 visible", sum(bool(v["onBody"]) for v in records[mode].values()), flush=True)
            if mode == "640-off":
                for tick in ("277", "294"):
                    original(page, inputs[tick]).save(work / edition / mode / f"c2-a8-ba-c2-recipient-{tick}.png")
            page.close()
    write(work / f"{edition}-substitutions.json",
          dict(revision=panels["mapRevision"], records=records, damage=damage["assignments"]))


def substitution_report(out, work, builds):
    before, after = [load(work / f"{e}-substitutions.json") for e in builds]
    assert before["revision"] == builds["before"]["revision"] and after["revision"] == builds["after"]["revision"]
    assert before["damage"] == after["damage"] and len(after["damage"]) == 120
    a, b = before["records"], after["records"]
    summary = {}
    for mode in VIEWS:
        assert a[mode].keys() == b[mode].keys() and len(b[mode]) == 18
        summary[mode] = dict(visible=sum(bool(r["onBody"]) for r in b[mode].values()),
                             maskChanges=sum(a[mode][t]["bodyHash"] != r["bodyHash"] for t, r in b[mode].items()))
        assert all(a[mode][t]["onBody"] and r["onBody"] for t, r in b[mode].items())
    images = []
    for tick in ("277", "294"):
        k = f"c2-a8-ba/c2/recipient/{tick}"
        name = k.replace("/", "-") + ".png"
        paths = [work / e / "640-off" / name for e in builds]
        row = dict(before=a["640-off"][tick], after=b["640-off"][tick])
        image = view_pair(out, work, "640-off", k, name, row, paths[0].read_bytes() != paths[1].read_bytes())
        image["files"].setdefault("before", image["files"]["after"])
        images.append(image)
    return dict(cases=120, substitution="C2 to A7 instead of no recipient in the duel", ticks=[277, 294],
                extraComparisons=54, summary=summary, photos=images,
                records=archived(out, "a7.json.gz", dict(damage=after["damage"], before=a, after=b)))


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
    for edition in ("before", "after"):
        if args.stage in (edition, "all"):
            url = getattr(args, edition + "_url")
            run(url, getattr(args, edition + "_publication"), args.ledgers, work, edition)
            controls(url, work, edition)
            substitutions(url, args.ledgers, work, edition)
    if args.stage in ("seal", "all"):
        seal(work)


if __name__ == "__main__":
    main()
