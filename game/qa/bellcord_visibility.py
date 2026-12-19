"""Pair Switchyard moving visibility at the tram, taped scanner and rail lock.

Run ParallaxArrivals/run.py with --world switchyard for both builds, then supply its sealed folder.
"""
import argparse
import math
import shutil
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from highbeam_visibility import archived
from lampline_check import (GAIT, KESTREL, OPEN, SAMPLE, actor, load, native, original,
                            probe_path, query, write)
from sunletter_visibility import equipment_photos, measure


SCENARIO = replace(KESTREL, world="depot", release="bellcord", contact_name="switchyard",
                   amber_id="a2", equipment_description="the last tram, taped scanner and rail lock")
VIEWS = {"640-off": (640, 360, False), "360-on": (360, 204, True), "360-off": (360, 204, False)}
PHOTO_TICKS = (*range(119, 124), *range(512, 517))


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
    assert len(questions) == 1072
    return questions, labels


def race_cases(page, source, parked):
    questions, labels = {}, {}
    for assignment in source["assignments"]:
        code = (assignment["cyanMark"] + assignment["amberMark"]).lower()
        seq = assignment["samples"]
        assert [f["tick"] for f in seq] == list(range(573))
        entry = next(f["tick"] for f in seq if f["amber"]["y"] >= .8)
        if parked:
            for frame in seq[entry + 1:]:
                assert all(frame["amber"][k] == seq[entry]["amber"][k] for k in ("x", "y", "z", "yaw"))
                frame["amber"]["isMoving"] = False
        for side, other, ray in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            targets = [actor(frame[other]) for frame in seq]
            remote = page.evaluate(GAIT, [dict(tick=t, actor=a) for t, a in enumerate(targets)])
            for t, (frame, target, visible) in enumerate(zip(seq, targets, remote, strict=True)):
                cam = actor(frame[side])
                assert {cam["id"], target["id"]} == {"c7", "a2"}
                assert target["modelId"] == cam["modelId"] == "fitter"
                aim = frame[ray]["aimYaw"]
                assert abs(math.remainder(aim - math.atan2(target["x"]-cam["x"],
                                                         target["z"]-cam["z"]), 2*math.pi)) < 1e-10
                views = [("parked" if parked else "aim", aim, visible)]
                if not parked and (80 <= t < 190 or t >= 472):
                    exact = {**visible, **{k: target[k] for k in ("x", "y", "z", "yaw")}}
                    views.extend([("travel", cam["yaw"], visible), ("native", aim, exact)])
                for label, heading, rival in views:
                    key = f"{code}/{cam['id']}/{label}/{t}"
                    questions[key] = query({**cam, "yaw": heading}, rival, t)
                    labels[key] = dict(tick=t, site=label, pulse=frame[ray]["pulseReaches"],
                                       sight=frame[ray]["torsoSight"])
    assert len(questions) == (2292 if parked else 3980)
    return questions, labels


CONTRAST = {"contact": ("ba/a2/native/572", "tram"), "equipment": ("lock/east/SS/out/52", "lock")}


def record(url, work, edition, mode, groups=("contact", "parked", "equipment"), contrast_only=False):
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
        for family in groups:
            if family == "equipment":
                inputs, labels = equipment_cases(page, equipment)
            else:
                source = load(work / f"{edition}-{family}.json")
                assert source["world"] == SCENARIO.world and source["mapRevision"] == revision
                assert source["tickRate"] == 60
                inputs, labels = race_cases(page, source, family == "parked")
            if mode == "640-off" and family in CONTRAST:
                key, label = CONTRAST[family]
                pose = inputs[key]
                if contrast_only:
                    saved = load(directory / f"{family}.json")
                    assert saved["revision"] == revision
                    assert measure(page, {key: pose})[key] == saved["observations"][key]
                out = work / "sealed" / "contrast"
                out.mkdir(parents=True, exist_ok=True)
                original(page, pose).save(out / f"{label}-{edition}.png")
            if contrast_only:
                continue
            rows = measure(page, inputs)
            gallery = {}
            if family == "equipment" and mode == "360-on":
                reference = rows if edition == "before" else load(
                    work / "before" / mode / "equipment.json")["observations"]
                gallery = equipment_photos(page, directory, inputs, reference)
            if family != "equipment" and mode == "640-off":
                for key, pose in inputs.items():
                    closing = key.startswith("ba/") and labels[key]["site"] == "aim"
                    if ((labels[key]["tick"] in PHOTO_TICKS and labels[key]["site"] != "native")
                            or (closing and labels[key]["tick"] in (173, 174))):
                        name = key.replace("/", "-") + ".png"
                        original(page, pose).save(directory / name)
                        gallery[key] = name
            write(directory / f"{family}.json", dict(revision=revision, observations=rows, gallery=gallery,
                                                    renderer=renderer, labels=labels))
            print(edition, mode, family, len(rows), flush=True)


def run_build(url, contacts, work, edition):
    for kind in ("contact", "parked"):
        shutil.copyfile(contacts / f"{edition}-switchyard-{kind}.json", work / f"{edition}-{kind}.json")
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(url, work, mode):
    """Remove only Bellcord artwork for the observations with changed colour."""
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
        for group in ("equipment", "contact", "parked"):
            a = load(work / "before" / mode / f"{group}.json")["observations"]
            b = load(dest / f"{group}.json")["observations"]
            changed = [k for k in a if a[k] != b[k]]
            if not changed:
                continue
            if group == "equipment":
                views, _ = equipment_cases(page, equipment)
            else:
                contact = load(work / f"after-{group}.json")
                views, _ = race_cases(page, contact, group == "parked")
            for key in changed:
                inputs[key], old[key], new[key] = views[key], a[key], b[key]
        assert measure(page, inputs) == new
        details = {}
        for mesh in ("frontline-salvage", "frontline-foundry", "frontline-screen-5", "frontline-folio"):
            removed = page.evaluate("""id => {
                const scene = view.scene, part = scene.meshes.find(m=>m.id===id);
                const kept = part.faces.filter(f=>!f.material.startsWith("bc"));
                const meshes = scene.meshes.map(m=>m.id===id ? {...m,faces:kept} : m);
                view.depot.setScene({...scene,meshes},'depot');
                return part.faces.length-kept.length;
            }""", mesh)
            assert removed
            rows = measure(page, inputs)
            details[mesh] = dict(faces=removed, restored=[k for k in rows if rows[k] == old[k]],
                                 retained=sum(rows[k] == new[k] for k in rows))
        page.evaluate("()=>view.depot.setScene(view.scene,'depot')")
        assert measure(page, inputs) == new
        unexplained = sorted(set(inputs) - {k for r in details.values() for k in r["restored"]})
        print(mode, "changed", len(inputs), "unexplained", len(unexplained), flush=True)
        write(dest / "background.json", dict(changes=len(inputs), controls=details,
                                              restored=True, unexplained=unexplained))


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


def intervals(ticks):
    result = []
    for t in ticks:
        if result and t == result[-1][1] + 1:
            result[-1][1] = t
        else:
            result.append([t, t])
    return result


def windows(rows):
    result = {}
    groups = {}
    for key, value in rows.items():
        if "sight" in value:
            groups.setdefault(key.rsplit("/", 1)[0], []).append(value)
    for group, values in sorted(groups.items()):
        seq = sorted(values, key=lambda v: v["tick"])
        result[group] = dict(
            measured=intervals(r["tick"] for r in seq),
            sight=intervals(r["tick"] for r in seq if r["sight"]),
            pulse=intervals(r["tick"] for r in seq if r["pulse"]),
            before=intervals(r["tick"] for r in seq if r["before"]["onBody"]),
            after=intervals(r["tick"] for r in seq if r["after"]["onBody"]))
    return result


def view_pair(out, work, mode, key, name, sample, keep_before):
    images, files = [], {}
    for edition in ("before", "after"):
        path = work / edition / mode / name
        with Image.open(path) as pic:
            assert pic.size == VIEWS[mode][:2]
            images.append(pic.convert("RGB"))
        if edition == "after" or keep_before:
            files[edition] = f"photos/{edition}-{name}"
            shutil.copyfile(path, out / files[edition])
    diff = ImageChops.difference(*images)
    changed = sum(diff.convert("L", (1, 1, 1, 0)).histogram()[1:])
    state = sample["after"]
    return dict(mode=mode, key=key, files=files, changed=changed, changedBounds=diff.getbbox(),
                actorBox=state["box"], onBody=state["onBody"], unobstructed=state["unobstructed"],
                body=state["body"])


def seal(work):
    out = work / "sealed"
    (out / "photos").mkdir(exist_ok=True, parents=True)
    builds, inputs = matched_inputs(work)
    totals, renderers, records, first_sight = {}, {}, {}, {}
    changes, risks, photos = [], [], []
    for mode in VIEWS:
        totals[mode], records[mode] = {}, {}
        for family in ("equipment", "contact", "parked"):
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
                retain = family == "equipment" or (row["site"] == "aim" and row["tick"] in (121, 173, 174, 514))
                photos.append(view_pair(out, work, mode, key, name, row, retain))
        assert len(records[mode]) == 7344
        first_sight[mode] = windows(records[mode])
    report = dict(world=SCENARIO.world, builds=builds, renderers=renderers, nativeMatched=True,
                  nativeWalks=len(inputs["routes"]), pairedComparisons=sum(map(len, records.values())),
                  background={m: load(work / "after" / m / "background.json") for m in VIEWS},
                  totals=totals, windows=first_sight, photos=photos, changes=changes, alphaOrLostPlayer=risks,
                  inputs=archived(out, "poses.json.gz", inputs), samples=archived(out, "samples.json.gz", records),
                  methods=[
                      "Wayfinder walks both sides of the tram, AI rail lock and taped scanner in both directions and all four stance pairs. The western lane of the scanner crosses the original ramp. Gait uses the published 20 Hz interpolator with authoritative native foot positions at each 25 cm sample.",
                      "Aim faces the rival's true torso bearing throughout both 573-frame C7/A2 assignments. Parked keeps Amber at its true first deck pose and yaw, clearing its movement flag thereafter. Both use the on-time 20 Hz remote presentation.",
                      "Additional controls at ticks 80–189 and 472–572 follow movement yaw (travel) or use the native target position and yaw with the same gait and aimed camera (native). Windows are inclusive and limited to the sampled ranges.",
                      "Contrast controls hide the new artwork on one fixture at a time. Restored samples recover the previous body and colour measurements. The final pass restores all artwork and checks the published result.",
                      "Depth-tested body alpha excludes boot shadows. Natural colour is the RGB change on that mask when suppressing the actor but retaining the shadow. A clear-depth control distinguishes offscreen and hidden bodies. These local measurements do not establish actual network latency or human recognition.",
                      "The two letters in each camera filename are the Cyan and Amber marks, respectively. The 640 by 360 photos show the same ticks on both builds. The 360 by 204 equipment shots select the earlier standing and crouched frames nearest half exposure."
                  ])
    write(out / "bellcord-sight.json", report)
    print(report["pairedComparisons"], "paired observations,", len(changes), "changes,", len(risks), "risks")
    if risks:
        raise RuntimeError(f"Changed body mask or lost colour: {risks[:8]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before_url", "after_url"):
        parser.add_argument(name)
    for name in ("before_publication", "after_publication", "contacts", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "contrast", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage == "contrast":
            record(getattr(args, edition + "_url"), work, edition, "640-off", CONTRAST, contrast_only=True)
        if args.stage in ("all", edition):
            native(getattr(args, edition + "_publication"), work, edition, SCENARIO)
            run_build(getattr(args, edition + "_url"), args.contacts, work, edition)
            if edition == "after":
                with ThreadPoolExecutor(3) as pool:
                    jobs = [pool.submit(isolate, args.after_url, work, mode) for mode in VIEWS]
                    for job in jobs:
                        job.result()
    if args.stage in ("all", "seal"):
        seal(work)


if __name__ == "__main__":
    main()
