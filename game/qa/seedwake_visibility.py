"""Pair Rime Ferry moving visibility at the nursery, receiver and landing.

Run ParallaxArrivals/run.py with --world rime for both builds, then supply its sealed folder.
"""
import argparse
import hashlib
import json
import math
import shutil
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from bellcord_visibility import VIEWS, intervals, view_pair, windows
from playwright.sync_api import sync_playwright

from highbeam_visibility import archived
from lampline_check import (GAIT, KESTREL, OPEN, SAMPLE, actor, load, native, original,
                            probe_path, query, write)
from sunletter_visibility import equipment_photos, measure


SCENARIO = replace(KESTREL, world="stockholm", release="seedwake", contact_name="rime",
                   amber_id="a8", equipment_description="the nursery, sluice and ferry landing")

PHOTO_TICKS = (*range(185, 189), *range(319, 325))


def equipment_cases(page, equipment):
    questions, labels = {}, {}
    for route in equipment["routes"]:
        seq = route["samples"]
        motion = page.evaluate(GAIT, [dict(tick=r["tick"], actor=r["actor"]) for r in seq])
        direction = "back" if route.get("returning") else "out"
        path = "/".join([route["site"], route["face"], route["posture"], direction])
        for frame, presented in zip(seq, motion, strict=True):
            if not frame["measure"]:
                continue
            tick = frame["tick"]
            key = f"{path}/{tick}"
            questions[key] = query(frame["camera"], {**presented, **frame["actor"]}, tick)
            labels[key] = dict(tick=tick, site=route["site"], pulse=frame["pulse"])
    assert len(questions) == 1392
    return questions, labels


def nursery_checks(page, equipment):
    """Re-aim the two fixed art-check cameras at rivals moving behind the tray pins."""
    queries, labels = equipment_cases(page, equipment)
    views, info = {}, {}
    # These cameras also inspect a standing rival at the far corner and the centre.
    stops = {"west": (-23.55, -10.74, -10.3798273), "east": (-17.15, -8.4, -12.5585915)}
    for lane in sorted({k.rsplit("/", 1)[0] for k in queries if k.startswith("trays/")}):
        side = lane.split("/")[1]
        x, z, marker = stops[side]
        keys = sorted((k for k in queries if k.startswith(lane + "/")),
                      key=lambda k: abs(queries[k]["actors"][0]["z"] - marker))[:5]
        for k in keys:
            q = queries[k]
            rival = q["actors"][0]
            camera = {**q["camera"], "x": x, "z": z, "yaw": math.atan2(rival["x"] - x, rival["z"] - z)}
            key = k.replace("trays/", "nursery/")
            views[key] = {**q, "camera": camera}
            info[key] = dict(site="nursery", tick=labels[k]["tick"], eye=[x, z], actorZ=rival["z"])
    assert len(views) == 80
    return views, info


def race_cases(page, source, parked):
    questions, labels = {}, {}
    for assignment in source["assignments"]:
        code = (assignment["cyanMark"] + assignment["amberMark"]).lower()
        seq = assignment["samples"]
        assert [f["tick"] for f in seq] == list(range(406))
        entry = next(f["tick"] for f in seq if f["cyan"]["y"] >= 1.1)
        if parked:
            for frame in seq[entry + 1:]:
                assert all(frame["cyan"][k] == seq[entry]["cyan"][k] for k in ("x", "y", "z", "yaw"))
                frame["cyan"]["isMoving"] = False
        for side, other, ray in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            targets = [actor(frame[other]) for frame in seq]
            remote = page.evaluate(GAIT, [dict(tick=t, actor=a) for t, a in enumerate(targets)])
            for t, (frame, target, visible) in enumerate(zip(seq, targets, remote, strict=True)):
                cam = actor(frame[side])
                assert {cam["id"], target["id"]} == {"c7", "a8"}
                assert target["modelId"] == cam["modelId"] == "fitter"
                aim = frame[ray]["aimYaw"]
                assert abs(math.remainder(aim - math.atan2(target["x"]-cam["x"],
                                                         target["z"]-cam["z"]), 2*math.pi)) < 1e-10
                views = [("parked" if parked else "aim", aim, visible)]
                if not parked:
                    exact = {**visible, **{k: target[k] for k in ("x", "y", "z", "yaw")}}
                    views.extend([("travel", cam["yaw"], visible), ("native", aim, exact)])
                for label, heading, rival in views:
                    key = f"{code}/{cam['id']}/{label}/{t}"
                    questions[key] = query({**cam, "yaw": heading}, rival, t)
                    labels[key] = dict(tick=t, site=label, pulse=frame[ray]["pulseReaches"],
                                       sight=frame[ray]["torsoSight"])
    assert len(questions) == (1624 if parked else 4872)
    return questions, labels


def record(url, work, edition, mode, groups=("equipment", "nursery", "contact", "parked")):
    directory = work / edition / mode
    directory.mkdir(exist_ok=True, parents=True)
    equipment = load(work / f"{edition}-equipment.json")
    width, height, smooth = VIEWS[mode]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SCENARIO.world))
        assert revision == equipment["revision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        renderer = page.evaluate("""() => {
            const gl=view.depot.gl, ext=gl.getExtension("WEBGL_debug_renderer_info");
            return gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER);
        }""")
        # Samples can be shared only when the full query, including actor pose, clock,
        # camera and stance, is identical in the same renderer and publication.
        cache = {}
        for family in groups:
            if family == "equipment":
                inputs, labels = equipment_cases(page, equipment)
            elif family == "nursery":
                inputs, labels = nursery_checks(page, equipment)
            else:
                source = load(work / f"{edition}-{family}.json")
                assert source["world"] == SCENARIO.world and source["mapRevision"] == revision
                assert source["tickRate"] == 60
                inputs, labels = race_cases(page, source, family == "parked")
            tokens = {k: json.dumps(v, sort_keys=True, separators=(",", ":")) for k, v in inputs.items()}
            unique = {token: inputs[k] for k, token in tokens.items() if token not in cache}
            cache.update(measure(page, unique))
            rows = {k: cache[token] for k, token in tokens.items()}
            gallery = {}
            if family == "equipment" and mode == "360-on":
                reference = rows if edition == "before" else load(
                    work / "before" / mode / "equipment.json")["observations"]
                gallery = equipment_photos(page, directory, inputs, reference)
            if family in ("contact", "parked") and mode == "640-off":
                for key, pose in inputs.items():
                    if labels[key]["tick"] in PHOTO_TICKS and labels[key]["site"] != "native":
                        name = key.replace("/", "-") + ".png"
                        original(page, pose).save(directory / name)
                        gallery[key] = name
            write(directory / f"{family}.json", dict(revision=revision, observations=rows, gallery=gallery,
                                                    renderer=renderer, labels=labels))
            print(edition, mode, family, len(rows), flush=True)


def run_build(url, contacts, work, edition):
    for kind in ("contact", "parked"):
        shutil.copyfile(contacts / f"{edition}-rime-{kind}.json", work / f"{edition}-{kind}.json")
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(url, work, mode, icewire=False):
    """Hide one release's artwork for the observations with changed colour."""
    width, height, smooth = VIEWS[mode]
    dest = work / "after" / mode
    equipment = load(work / "after-equipment.json")
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SCENARIO.world))
        assert revision == equipment["revision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        inputs, old, new = {}, {}, {}
        for group in ("equipment", "contact", "parked", "nursery"):
            a = load(work / "before" / mode / f"{group}.json")["observations"]
            b = load(dest / f"{group}.json")["observations"]
            changed = [k for k in a if a[k] != b[k]]
            if not changed:
                continue
            if group == "equipment":
                views, _ = equipment_cases(page, equipment)
            elif group == "nursery":
                views, _ = nursery_checks(page, equipment)
            else:
                contact = load(work / f"after-{group}.json")
                views, _ = race_cases(page, contact, group == "parked")
            for key in changed:
                inputs[key], old[key], new[key] = views[key], a[key], b[key]
        assert measure(page, inputs) == new
        details = {}
        fixtures = ("icewire-channel",) if icewire else (
            "frontline-salvage", "frontline-foundry", "rime-ferry")
        for mesh in fixtures:
            removed = page.evaluate("""([id, prefix]) => {
                const scene = view.scene, part = scene.meshes.find(m=>m.id===id);
                const kept = part.faces.filter(f=>!f.material.startsWith(prefix));
                if(prefix==="iw" && (!part.decoration || kept.length))
                    throw Error("Channel marks must occupy a separate decorative mesh outside the floor lookup");
                const meshes = scene.meshes.map(m=>m.id===id ? {...m,faces:kept} : m);
                view.depot.setScene({...scene,meshes},'stockholm');
                return part.faces.length-kept.length;
            }""", [mesh, "iw" if icewire else "sw"])
            assert removed
            rows = measure(page, inputs)
            details[mesh] = dict(faces=removed, restored=[k for k in rows if rows[k] == old[k]],
                                 retained=sum(rows[k] == new[k] for k in rows))
        page.evaluate("()=>view.depot.setScene(view.scene,'stockholm')")
        assert measure(page, inputs) == new
        unexplained = sorted(set(inputs) - {k for r in details.values() for k in r["restored"]})
        print(mode, "changed", len(inputs), "unexplained", len(unexplained), flush=True)
        write(dest / "background.json", dict(changes=len(inputs), controls=details,
                                              restored=True, unexplained=unexplained))


def canal_controls(records, inputs):
    """Count high-visibility crossing frames where the native pulse is still blocked."""
    checks = {}
    for family, kind in (("assignments", "aim"), ("parked", "parked")):
        for assignment in inputs[family]:
            pair = (assignment["cyanMark"] + assignment["amberMark"]).lower()
            for seat, direction in (("c7", "cyanToAmber"), ("a8", "amberToCyan")):
                key = f"{pair}/{seat}/{kind}"
                counts = {}
                for mode, rows in records.items():
                    seen = []
                    for f in assignment["samples"]:
                        ray = f[direction]
                        if ray["pulseReaches"]:
                            continue
                        if not any(face["index"] == 19 for face in ray["pulseHit"]["faces"]):
                            continue
                        view = rows[f"{key}/{f['tick']}"]["after"]
                        if view["unobstructed"] > 0 and 10 * view["onBody"] >= 9 * view["unobstructed"]:
                            seen.append(f["tick"])
                    counts[mode] = dict(ticks=len(seen), windows=intervals(seen))
                checks[key] = counts
    return checks


def matched_inputs(work):
    builds = {}
    poses = {}
    for edition in ("before", "after"):
        equipment = load(work / f"{edition}-equipment.json")
        races = load(work / f"{edition}-contact.json")
        parked = load(work / f"{edition}-parked.json")
        assert equipment["revision"] == races["mapRevision"] == parked["mapRevision"]
        assert equipment["world"] == races["world"] == parked["world"] == SCENARIO.world
        assert races["tickRate"] == parked["tickRate"] == 60
        assert len(equipment["routes"]) == 48
        builds[edition] = dict(revision=equipment["revision"], serverSha256=equipment["serverSha256"])
        poses[edition] = dict(sites=equipment["sites"], routes=equipment["routes"],
                              assignments=races["assignments"], parked=parked["assignments"])
    if poses["before"] != poses["after"]:
        raise ValueError("Native positions or signed sightlines changed between publications")
    return builds, poses["after"]


def floor_lookup(work, before_url, after_url):
    """Check the published client's material and height at each target centre."""
    probes = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in (("before", before_url), ("after", after_url)):
            page = browser.new_page(viewport={"width": 640, "height": 360})
            page.goto(url.rstrip("/") + "/health")
            source = load(work / f"{edition}-contact.json")
            revision = page.evaluate(OPEN.replace("gyumri", SCENARIO.world))
            assert revision == source["mapRevision"]
            queries, _ = race_cases(page, source, False)
            # Travel repeats the same target pose as aim, with a different camera yaw.
            points = {k: [q["actors"][0]["x"], q["actors"][0]["z"]]
                      for k, q in queries.items() if "/travel/" not in k}
            assert len(points) == 3248
            probes[edition] = page.evaluate("""pts => Object.fromEntries(Object.entries(pts).map(
                ([k,[x,z]]) => [k,[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z)]]))""", points)
            page.close()
    if probes["before"] != probes["after"]:
        raise RuntimeError("Target position, surface material or client floor height changed")
    raw = json.dumps(probes["after"], sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return dict(samples=len(points), materialChanges=0, heightChanges=0, sha256=hashlib.sha256(raw).hexdigest(),
                method="Both C7/A8 assignments and directions, ticks 0 through 405. Each native and interpolated "
                       "aim key maps to target x, z, floorAt material and heightAt in the published client. "
                       "Digest uses compact sorted JSON for the identical records on both builds.")


def seal(work, icewire=False, floor=None):
    out = work / "sealed"
    (out / "photos").mkdir(exist_ok=True, parents=True)
    builds, inputs = matched_inputs(work)
    totals, renderers, records, first_sight = {}, {}, {}, {}
    changes, risks, photos = [], [], []
    for mode in VIEWS:
        totals[mode], records[mode] = {}, {}
        for family in ("equipment", "contact", "parked", "nursery"):
            runs = {e: load(work / e / mode / f"{family}.json") for e in builds}
            assert all(d["revision"] == builds[e]["revision"] for e, d in runs.items())
            before, after = runs["before"], runs["after"]
            if family == "equipment":
                renderers[mode] = {e: d["renderer"] for e, d in runs.items()}
            assert before["labels"] == after["labels"]
            assert before["observations"].keys() == after["observations"].keys() == after["labels"].keys()
            for key, label in after["labels"].items():
                a, b = before["observations"][key], after["observations"][key]
                assert key not in records[mode] and a.keys() == b.keys()
                records[mode][key] = dict(**label, before=a, after=b)
                group = totals[mode].setdefault(label["site"], dict(
                    samples=0, outside=0, clear=0, covered=0, partial=0))
                group["samples"] += 1
                if not b["unobstructed"]:
                    group["outside"] += 1
                elif not b["body"]:
                    group["covered"] += 1
                elif b["body"] == b["unobstructed"]:
                    group["clear"] += 1
                else:
                    group["partial"] += 1
                fields = [k for k in b if b[k] != a[k]]
                if fields:
                    changes.append(dict(mode=mode, key=key, fields=fields,
                                        before=a["onBody"], after=b["onBody"]))
                if (a["bodyHash"] != b["bodyHash"] or a["unobstructed"] != b["unobstructed"]
                        or bool(a["onBody"]) != bool(b["onBody"])):
                    risks.append([mode, key])
            assert before["gallery"] == after["gallery"]
            for key, name in after["gallery"].items():
                row = records[mode][key]
                retain = family == "equipment" or (row["site"] == "aim" and row["tick"] in (187, 320, 321, 322))
                if icewire and row["site"] == "parked" and row["tick"] in (320, 321, 322):
                    retain = True
                photos.append(view_pair(out, work, mode, key, name, row, retain))
        assert len(records[mode]) == 7968
        first_sight[mode] = windows(records[mode])
    assert len(photos) == 132
    report = dict(world=SCENARIO.world, builds=builds, renderers=renderers, nativeMatched=True,
                  nativeWalks=len(inputs["routes"]), pairedComparisons=sum(map(len, records.values())),
                  canal=canal_controls(records, inputs),
                  background={m: load(work / "after" / m / "background.json") for m in VIEWS},
                  totals=totals, windows=first_sight, photos=photos, changes=changes, alphaOrLostPlayer=risks,
                  inputs=archived(out, "poses.json.gz", inputs), samples=archived(out, "samples.json.gz", records),
                  methods=[
                      "A Wayfinder runs along both sides of the nursery and sluice, and across the raised landing with the distant ferry in the background. All four stance pairs travel both directions. Poses sample native feet at 25 cm intervals and the published client gait at 20 Hz.",
                      "Two additional camera positions from the tray and market art checks follow the five closest samples to each earlier occlusion marker, in both travel directions and all four stance pairs. These cameras only measure appearance.",
                      "Aim faces the rival's true torso bearing throughout both 406-frame C7/A8 assignments. Parked keeps Cyan at its true first deck pose and yaw, clearing its movement flag thereafter. Both use the on-time 20 Hz remote presentation.",
                      "Additional controls throughout both assignments follow movement yaw (travel) or use the native target position and yaw with the same gait and aimed camera (native). Windows are inclusive and limited to the sampled ranges.",
                      "Canal controls count 60 Hz ticks when block 19 stops the native pulse but at least nine tenths of the rival's unobstructed on-screen body pixels contribute colour. This threshold describes a pixel count, not a player recognition test.",
                      ("Contrast controls verify that the channel markings occupy a decorative mesh excluded from the floor lookup. They hide only those markings, check each changed reading against the earlier one, then restore all artwork." if icewire else
                       "Contrast controls hide the new markings on one fixture at a time. Each restored key matches the earlier measurement exactly. The final pass restores all artwork."),
                      "Depth-tested body alpha excludes boot shadows. Natural colour is the RGB change on that mask when suppressing the actor but retaining the shadow. A clear-depth control distinguishes offscreen and hidden bodies. These local measurements do not establish actual network latency or human recognition.",
                      "The two letters in each race camera filename are the Cyan and Amber marks, respectively. The 640 by 360 photos show the same ticks on both builds. The 360 by 204 equipment shots select the earlier standing and crouched frames nearest half exposure."
                  ])
    if icewire:
        assert floor and floor["samples"] == 3248
        report["floorLookup"] = floor
    write(out / ("icewire-sight.json" if icewire else "seedwake-sight.json"), report)
    print(report["pairedComparisons"], "paired observations,", len(changes), "changes,", len(risks), "risks")
    if risks:
        raise RuntimeError(f"Changed body mask or lost colour: {risks[:8]}")
    if icewire and any(c["unexplained"] or set(c["controls"]) != {"icewire-channel"}
                       for c in report["background"].values()):
        raise RuntimeError("Icewire contrast controls failed to recover the earlier actor readings")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before_url", "after_url"):
        parser.add_argument(name)
    for name in ("before_publication", "after_publication", "contacts", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    parser.add_argument("--icewire", action="store_true", help="Compare Seedwake with the Icewire channel markings.")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage in ("all", edition):
            native(getattr(args, edition + "_publication"), work, edition, SCENARIO)
            run_build(getattr(args, edition + "_url"), args.contacts, work, edition)
            if edition == "after":
                with ThreadPoolExecutor(3) as pool:
                    jobs = [pool.submit(isolate, args.after_url, work, mode, args.icewire) for mode in VIEWS]
                    for job in jobs:
                        job.result()
    if args.stage in ("all", "seal"):
        floor = floor_lookup(work, args.before_url, args.after_url) if args.icewire else None
        seal(work, args.icewire, floor)


if __name__ == "__main__":
    main()
