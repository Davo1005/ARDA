"""Pair Kestrel moving silhouettes and isolate each racer's role in first contact.

Use the sealed contact files produced by KestrelArrivals/run.py. Run --stage
before, --stage after and --stage seal separately, or run both servers together.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import gzip
import hashlib
import json
import math
from pathlib import Path
import shutil

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from lampline_check import (
    GAIT, KESTREL, MODES, OPEN, SAMPLE, actor, capture, load, make_cases, native,
    onset, original, probe_path, query, read_query, write,
)

SCENARIO = replace(KESTREL, release="highbeam", entry_point="highbeam_visibility.py",
                   photo_ticks=frozenset((0, 1, 2, 3, 4, 5, 6, 7, 8, 26, 27, 28, 39, 40)))


def record(url, publication, contacts, work, edition):
    native(publication, work, edition, SCENARIO)
    shutil.copyfile(contacts / f"{edition}-kestrel-contact.json", work / f"{edition}-contact.json")
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(capture, url, work, edition, m, scenario=SCENARIO) for m in MODES]
        for job in jobs:
            job.result()


def stationary_cases(page, contact):
    """Keep one player's spawn pose exactly where the arrival runner held it."""
    queries = {}
    labels = {}
    for assignment in contact["assignments"]:
        name = "c7" + assignment["cyanMark"] + "-a6" + assignment["amberMark"]
        frames = assignment["samples"]
        for mover in ("cyan", "amber"):
            state = mover + "MovesAlone"
            sides = {}
            for team in ("cyan", "amber"):
                raw = frames if team == mover else [frames[0]] * len(frames)
                sides[team] = [actor(f[team]) for f in raw]
                assert not sides[team][0]["isMoving"]
            for team, other, direction in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
                remote = page.evaluate(GAIT, [dict(tick=t, actor=a) for t, a in enumerate(sides[other])])
                for t, frame in enumerate(frames):
                    cam, dst = sides[team][t], sides[other][t]
                    dx, dz = dst["x"] - cam["x"], dst["z"] - cam["z"]
                    screen = contact["focusScreen"]
                    clearance = screen["southEdgeZ"] - cam["z"] - (screen["eastFaceX"] - cam["x"]) * dz / dx
                    assert abs(clearance - frame[state]["clearanceZAtEastFaceM"]) < 1e-10
                    key = f"{name}/{cam['id']}/only-{sides[mover][t]['id']}/20Hz/{t}"
                    queries[key] = query({**cam, "yaw": math.atan2(dx, dz)}, remote[t], t)
                    labels[key] = dict(tick=t, site="held", sight=frame[state][direction], clearance=clearance)
    assert len(queries) == 488
    return queries, labels


def controls(url, work, edition, mode):
    dest = work / edition / mode
    contact = load(work / (edition + "-contact.json"))
    equipment = load(work / (edition + "-equipment.json"))
    width, height, smooth = MODES[mode]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SCENARIO.world))
        if revision != contact["mapRevision"] or revision != equipment["revision"]:
            raise ValueError("Native and WebGL revisions differ")
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        renderer = page.evaluate("""() => {
          const gl=view.depot.gl, ext=gl.getExtension("WEBGL_debug_renderer_info");
          return gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER);
        }""")
        inputs, labels = stationary_cases(page, contact)
        keys = list(inputs)
        observed = {}
        for i in range(0, len(keys), 16):
            batch = keys[i:i+16]
            rows = read_query(page, [inputs[k] for k in batch])
            observed.update(zip(batch, rows, strict=True))
        gallery = {}
        if mode == "800-off":
            # Recheck the on-screen cases before capturing motion through the narrow gap.
            poses, _, _ = make_cases(page, contact, equipment)
            samples = load(dest / "samples.json")["observations"]
            for label in ("aim", "only-c7", "only-a6"):
                for seat in ("c7", "a6"):
                    for tick in (2, 3, 6, 7, 8, 39, 40):
                        key = f"c7A-a6B/{seat}/{label}/20Hz/{tick}"
                        pose = poses[key] if label == "aim" else inputs[key]
                        expected = samples[key] if label == "aim" else observed[key]
                        assert read_query(page, [pose])[0] == expected, key
                        filename = f"{seat}-{label}-{tick}.png"
                        original(page, pose).save(dest / filename)
                        gallery[key] = filename
    write(dest / "held.json", dict(revision=revision, labels=labels, observations=observed,
                                    renderer=renderer, gallery=gallery))
    print(edition, mode, len(observed), "held poses", flush=True)


def record_holds(url, work, edition):
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(controls, url, work, edition, m) for m in MODES]
        for job in jobs:
            job.result()


def pixel_checks(url, work, edition):
    """Compare the two first-pixel events with actual feet at the same gait and camera."""
    dest = work / edition / "800-off"
    contact = load(work / f"{edition}-contact.json")
    equipment = load(work / f"{edition}-equipment.json")
    width, height, smooth = MODES["800-off"]
    output = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SCENARIO.world))
        assert revision == equipment["revision"] == contact["mapRevision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        both, _, _ = make_cases(page, contact, equipment)
        held, _ = stationary_cases(page, contact)
        active = load(dest / "samples.json")["observations"]
        control = load(dest / "held.json")["observations"]
        for label, cases, expected, ticks in (("aim", both, active, (2, 3, 4)),
                                              ("only-a6", held, control, (44, 45, 46))):
            for t in ticks:
                key = f"c7A-a6B/c7/{label}/20Hz/{t}"
                pose = cases[key]
                native = both[f"c7A-a6B/c7/aim/native/{t}"]["actors"][0]
                precise = {**pose, "actors": [native]}
                target = pose["actors"][0]
                location = {**pose, "actors": [{**target, "x": native["x"], "z": native["z"]}]}
                heading = {**pose, "actors": [{**target, "yaw": native["yaw"]}]}
                live, actual, feet, turn = read_query(page, [pose, precise, location, heading])
                assert live == expected[key]
                if label == "only-a6":
                    original(page, pose).save(dest / f"c7-only-a6-{t}.png")
                colour = page.evaluate("""q => {
                  const r=stepSample(q), deltas=new Map(r.rgb.map(p=>[Math.floor(p/256),p%256]));
                  return r.v.map(p=>{const i=Math.floor(p/256);
                    return {x:i%800,y:Math.floor(i/800),alpha:p%256,delta:deltas.get(i)||0};});
                }""", pose)
                assert len(colour) == live["body"] and sum(p["delta"] > 0 for p in colour) == live["onBody"]
                output[key] = dict(pixels=colour, nativeColourCount=actual["onBody"],
                                   nativeFeetOnly=feet["onBody"], nativeYawOnly=turn["onBody"],
                                   presentedYaw=target["yaw"], nativeYaw=native["yaw"],
                                   presentedXZ=[pose["actors"][0][v] for v in ("x", "z")],
                                   nativeXZ=[native[v] for v in ("x", "z")])
    write(dest / "pixels.json", output)


def contrast_controls(url, work, mode):
    """Mask only the new case details and rerender the two measured edge samples."""
    dest = work / "after" / mode
    contact = load(work / "after-contact.json")
    equipment = load(work / "after-equipment.json")
    width, height, smooth = MODES[mode]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        assert page.evaluate(OPEN.replace("gyumri", SCENARIO.world)) == equipment["revision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        poses, _, _ = make_cases(page, contact, equipment)
        keys = [f"gondola/west/SS/{t}" for t in (39, 41)]
        rows = [poses[k] for k in keys]
        with_art = read_query(page, rows)
        count = page.evaluate("""() => {
            const s=view.scene, id='frontline-screen-1';
            const site=s.meshes.find(m=>m.id===id);
            const kept=site.faces.filter(f=>!f.material.startsWith('hb'));
            const meshes=s.meshes.map(m=>m.id===id?{...m,faces:kept}:m);
            view.depot.setScene({...s,meshes},'kestrel-cableway');
            return site.faces.length-kept.length;
        }""")
        masked = read_query(page, rows)
        page.evaluate("()=>view.depot.setScene(view.scene,'kestrel-cableway')")
        assert count and read_query(page, rows) == with_art
        before = load(work / "before" / mode / "samples.json")["observations"]
        after = load(dest / "samples.json")["observations"]
        assert [after[k] for k in keys] == with_art
        assert [before[k] for k in keys] == masked
        write(dest / "contrast.json", dict(maskedFaces=count, matchesEarlier=True, restored=True,
              sums={k:[b["onBodyDelta"], a["onBodyDelta"]]
                    for k, b, a in zip(keys, masked, with_art, strict=True)}))


def archived(out, name, rows):
    data = gzip.compress(json.dumps(rows, separators=(",", ":")).encode(), mtime=0)
    (out / name).write_bytes(data)
    return dict(file=name, sha256=hashlib.sha256(data).hexdigest())


def compare_builds(work):
    art, assignments = {}, {}
    revisions = {}
    for e in ("before", "after"):
        art[e] = load(work / f"{e}-equipment.json")
        assignments[e] = load(work / f"{e}-contact.json")
        revisions[e] = dict(revision=art[e]["revision"], serverSha256=art[e]["serverSha256"])
        assert art[e]["revision"] == assignments[e]["mapRevision"]
        assert art[e]["world"] == SCENARIO.world and assignments[e]["tickRate"] == 60
        assert len(art[e]["routes"]) == 24
    for fixture, fields in ((art, ("routes", "sites")), (assignments, ("focusScreen", "assignments"))):
        if any(fixture["before"][k] != fixture["after"][k] for k in fields):
            raise RuntimeError("Evidence cannot be paired because the native inputs differ")
    inputs = dict(routes=art["before"]["routes"], sites=art["before"]["sites"],
                  focusScreen=assignments["before"]["focusScreen"],
                  assignments=assignments["before"]["assignments"])
    return revisions, inputs


def view_pair(out, work, mode, key, name, sample, keep_before):
    images = []
    files = {}
    for edition in ("before", "after"):
        path = work / edition / mode / name
        with Image.open(path) as img:
            images.append(img.convert("RGB"))
        assert images[-1].size == MODES[mode][:2]
        if keep_before or edition == "after":
            target = "photos/" + edition + "-" + name
            shutil.copyfile(path, out / target)
            files[edition] = target
    mask = ImageChops.difference(*images)
    pixels = sum(mask.convert("L", (1, 1, 1, 0)).histogram()[1:])
    state = sample["after"]
    return dict(mode=mode, key=key, files=files, changed=pixels, changedBounds=mask.getbbox(),
                actorBox=state["box"], onBody=state["onBody"], unobstructed=state["unobstructed"],
                body=state["body"])


def seal(work):
    revisions, inputs = compare_builds(work)
    out = work / "sealed"
    (out / "photos").mkdir(exist_ok=True, parents=True)
    totals, records, onset_times, renderers = {}, {}, {}, {}
    changes, risks, photos = [], [], []
    for mode in MODES:
        totals[mode], records[mode], onset_times[mode] = {}, {}, {}
        for family in ("samples", "held"):
            results = {e: load(work / e / mode / f"{family}.json") for e in revisions}
            assert all(results[e]["revision"] == revisions[e]["revision"] for e in revisions)
            before, after = results["before"], results["after"]
            if family == "held":
                renderers[mode] = {e: results[e]["renderer"] for e in results}
            assert before["labels"] == after["labels"]
            assert before["observations"].keys() == after["observations"].keys() == after["labels"].keys()
            for key, label in after["labels"].items():
                old, new = before["observations"][key], after["observations"][key]
                assert key not in records[mode] and old.keys() == new.keys()
                records[mode][key] = dict(**label, before=old, after=new)
                group = totals[mode].setdefault(label["site"], dict(
                    samples=0, outside=0, clear=0, covered=0, partial=0))
                group["samples"] += 1
                if not new["unobstructed"]:
                    group["outside"] += 1
                elif not new["body"]:
                    group["covered"] += 1
                elif new["body"] == new["unobstructed"]:
                    group["clear"] += 1
                else:
                    group["partial"] += 1
                fields = [k for k in new if new[k] != old[k]]
                if fields:
                    changes.append(dict(mode=mode, key=key, fields=fields,
                                        before=old["onBody"], after=new["onBody"]))
                if (old["bodyHash"] != new["bodyHash"] or old["unobstructed"] != new["unobstructed"]
                        or bool(old["onBody"]) != bool(new["onBody"])):
                    risks.append([mode, key])
            if family == "held" and mode == "800-off":
                assert before["gallery"] == after["gallery"] and len(after["gallery"]) == 42
                for key, name in after["gallery"].items():
                    # Keep all seven ticks per camera in the viewer, plus the paired evidence
                    # for the first coloured pixel and both ends of the native sight window.
                    retain = "/aim/" in key and int(key.split("/")[-1]) in (3, 7, 40)
                    photos.append(view_pair(out, work, mode, key, name, records[mode][key], retain))
            if family == "samples" and mode == "360-on":
                for key, shot in after["gallery"].items():
                    if "/SS/" not in key:
                        continue
                    assert before["gallery"][key] == shot
                    photos.append(view_pair(out, work, mode, key, shot["file"], records[mode][key], True))
        assert len(records[mode]) == 2236
        groups = {k.rsplit("/", 1)[0] for k, v in records[mode].items() if v["site"] in ("race", "held")}
        for group in sorted(groups):
            rows = [records[mode][f"{group}/{t}"] for t in range(61)]
            onset_times[mode][group] = dict(
                nativeSight=onset([r["sight"] for r in rows]),
                before=onset([r["before"]["onBody"] for r in rows]),
                after=onset([r["after"]["onBody"] for r in rows]))
    pixel_runs = {e: load(work / e / "800-off" / "pixels.json") for e in revisions}
    assert pixel_runs["before"] == pixel_runs["after"]
    for t in (44, 45, 46):
        key = f"c7A-a6B/c7/only-a6/20Hz/{t}"
        photos.append(view_pair(out, work, "800-off", key, f"c7-only-a6-{t}.png",
                                records["800-off"][key], t == 45))
    assert len(photos) == 51
    report = dict(world=SCENARIO.world, builds=revisions, renderers=renderers, nativeMatched=True,
                  nativeWalks=len(inputs["routes"]), pairedComparisons=sum(map(len, records.values())),
                  caseControls={m: load(work / "after" / m / "contrast.json") for m in MODES},
                  pixelControls=pixel_runs["after"], totals=totals, firstSight=onset_times, photos=photos, changes=changes, alphaOrLostPlayer=risks,
                  inputs=archived(out, "poses.json.gz", inputs), samples=archived(out, "samples.json.gz", records),
                  methods=[
                      "Native Wayfinder walks cover both faces of the gondola radio, AI lens and cases. Each of the four observer and rival stance pairs uses authoritative feet sampled every 25 cm. The rival gait comes from the published 20 Hz interpolator.",
                      "KestrelArrivals supplies 61 frames each for both C7/A6 mark assignments. Each observer faces the rival or follows the path. Compare native and 20 Hz remote positions at identical gait. Controls hold one contestant in the spawn pose while the other follows the same moving path. Each held observation faces the native rival position, with on-time 20 Hz remote presentation.",
                      "Depth-tested body alpha omits shadows. Natural colour is the changed RGB on this body when hiding only the actor, retaining its boot shadow. Offscreen cases have no body even with scene depth removed. A visible hand or sleeve need not clear the native torso ray.",
                      "The west radio camera looks past the rival to the rescue cases. The case controls mask just the new faces on frontline-screen-1, check the earlier frame measurements and restore the artwork. Sums are the total peak RGB changes across body pixels on the earlier and final builds.",
                      "Two C7 close-ups isolate the difference between native and 20 Hz remote presentation at 800 pixels. The same gait is used at the native position and yaw, then with just the native feet or just the native yaw. Pixel coordinates use the top left as the origin. Delta is the largest absolute RGB channel change.",
                      "The 800 px series shows C7 to A and A6 to B. The 360 px photos show standing rival edges on both sides of each fixture. Each frame uses the same before and after camera. The gallery retains all final frames and selected earlier controls."
                  ])
    write(out / "highbeam-sight.json", report)
    print(report["pairedComparisons"], "pairs,", len(changes), "changes,", len(risks), "mask or visibility changes")
    if risks:
        raise RuntimeError(f"Changed player silhouette or loss of body colour: {risks[:6]}")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    for name in ("before_url", "after_url"):
        args.add_argument(name)
    for name in ("before_publication", "after_publication", "contacts", "work"):
        args.add_argument(name, type=Path)
    args.add_argument("--stage", choices=["all", "before", "after", "seal"], default="all")
    options = args.parse_args()
    work = options.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for e in ("before", "after"):
        if options.stage in ("all", e):
            url = getattr(options, f"{e}_url")
            record(url, getattr(options, f"{e}_publication"), options.contacts, work, e)
            record_holds(url, work, e)
            pixel_checks(url, work, e)
            if e == "after":
                with ThreadPoolExecutor(3) as pool:
                    jobs = [pool.submit(contrast_controls, url, work, m) for m in MODES]
                    for job in jobs:
                        job.result()
    if options.stage in ("all", "seal"):
        seal(work)


if __name__ == "__main__":
    main()
