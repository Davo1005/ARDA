"""Compare Parallax cover and first contact on two published servers.

Use the sealed ParallaxArrivals directory for the two signed contact files.
The --stage switches allow captures to run separately on each live server.
"""
import argparse
import math
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

from highbeam_visibility import archived, view_pair
from lampline_check import (
    GAIT, KESTREL, MODES, OPEN, SAMPLE, actor, load, native, onset, original,
    probe_path, query, read_query, write,
)


SCENARIO = replace(KESTREL, world="observatory", release="sunletter", contact_name="parallax",
                   amber_id="a4", equipment_description="the listening dish, AI array and mirror crates")


def equipment_cases(page, equipment):
    questions, labels = {}, {}
    for route in equipment["routes"]:
        frames = route["samples"]
        presented = page.evaluate(GAIT, [dict(tick=r["tick"], actor=r["actor"]) for r in frames])
        direction = "back" if route.get("returning") else "out"
        path = "/".join([route["site"], route["face"], route["posture"], direction])
        for r, sample in zip(frames, presented, strict=True):
            if r["measure"]:
                key = f"{path}/{r['tick']}"
                questions[key] = query(r["camera"], {**sample, **r["actor"]}, r["tick"])
                labels[key] = dict(tick=r["tick"], site=route["site"], pulse=r["pulse"])
    assert len(questions) == 1464
    return questions, labels


def open_view(browser, url, mode, revision):
    width, height, smooth = MODES[mode]
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(url.rstrip("/") + "/health")
    if page.evaluate(OPEN.replace("gyumri", SCENARIO.world)) != revision:
        raise ValueError("Native and WebGL revisions differ")
    page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
    return page


def measure(page, questions):
    results = {}
    keys = list(questions)
    for i in range(0, len(keys), 16):
        batch = keys[i:i+16]
        values = read_query(page, [questions[k] for k in batch])
        results.update(zip(batch, values, strict=True))
    return results


def equipment_photos(page, dest, questions, rows):
    gallery = {}
    paths = sorted({k.rsplit("/", 1)[0] for k in questions if k.endswith("/out/0")
                    and k.split("/")[2] in ("SS", "CC")})
    assert len(paths) == 12
    for path in paths:
        candidates = [k for k in questions if k.startswith(path + "/") and rows[k]["unobstructed"]]
        key = min(candidates, key=lambda k: abs(rows[k]["body"] / rows[k]["unobstructed"] - .5))
        name = key.replace("/", "-") + ".png"
        original(page, questions[key]).save(dest / name)
        gallery[key] = name
    return gallery


def equipment_pass(url, work, edition, mode):
    dest = work / edition / mode
    dest.mkdir(exist_ok=True, parents=True)
    equipment = load(work / f"{edition}-equipment.json")
    revision = equipment["revision"]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = open_view(browser, url, mode, revision)
        renderer = page.evaluate("""() => {
          const gl=view.depot.gl, ext=gl.getExtension("WEBGL_debug_renderer_info");
          return gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER);
        }""")
        questions, labels = equipment_cases(page, equipment)
        rows = measure(page, questions)
        gallery = {}
        if mode == "360-on":
            baseline = rows if edition == "before" else load(
                work / "before" / mode / "sites.json")["observations"]
            gallery = equipment_photos(page, dest, questions, baseline)
    write(dest / "sites.json", dict(revision=revision, renderer=renderer, observations=rows,
                                    labels=labels, gallery=gallery))
    print(edition, mode, len(rows), "equipment samples", flush=True)


def all_modes(fn, url, work, edition):
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(fn, url, work, edition, m) for m in MODES]
        for job in jobs:
            job.result()


def race_cases(page, contact, start=560):
    questions, labels = {}, {}
    for assignment in contact["assignments"]:
        prefix = "c7" + assignment["cyanMark"] + "-a4" + assignment["amberMark"]
        seq = assignment["samples"]
        assert [f["tick"] for f in seq] == list(range(len(seq)))
        for side, other, ray in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            raw_targets = [actor(f[other]) for f in seq]
            remote = page.evaluate(GAIT, [dict(tick=t, actor=a) for t, a in enumerate(raw_targets)])
            for t, (f, target, presented) in enumerate(zip(seq, raw_targets, remote, strict=True)):
                camera = actor(f[side])
                assert {camera["id"], target["id"]} == {"c7", "a4"}
                assert camera["modelId"] == target["modelId"] == "fitter"
                direction = math.atan2(target["x"] - camera["x"], target["z"] - camera["z"])
                assert abs(math.remainder(direction - f[ray]["aimYaw"], 2 * math.pi)) < 1e-10
                exact = {**presented, **{k: target[k] for k in ("x", "y", "z", "yaw")}}
                # The centred camera follows the native torso ray. Keep following its
                # bearing when the client has not yet seen the latest remote position.
                for framing, yaw, body in (("aim", direction, presented), ("travel", camera["yaw"], presented),
                                           ("native", direction, exact)):
                    if framing != "aim" and t < start:
                        continue
                    key = f"{prefix}/{camera['id']}/{framing}/{t}"
                    questions[key] = query({**camera, "yaw": yaw}, body, t)
                    labels[key] = dict(tick=t, site=framing, sight=f[ray]["torsoSight"], pulse=f[ray]["pulseReaches"])
    assert len(questions) == 3620 + 8 * (560 - start)
    return questions, labels


def race_photos(page, dest, questions, rows):
    gallery = {}
    for seat in ("c7", "a4"):
        for framing in ("aim", "travel"):
            prefix = f"c7B-a4A/{seat}/{framing}/"
            ticks = sorted(int(k.split("/")[-1]) for k in questions if k.startswith(prefix))
            first = next((t for t in ticks if rows[prefix + str(t)]["onBody"]), None)
            selected = set(range(591, 598))
            if first is not None:
                selected.update((max(first - 1, ticks[0]), first))
            for tick in sorted(selected):
                key = prefix + str(tick)
                name = f"{seat}-{framing}-{tick}.png"
                original(page, questions[key]).save(dest / name)
                gallery[key] = name
    return gallery


def race_pass(url, work, edition, mode):
    dest = work / edition / mode
    dest.mkdir(exist_ok=True, parents=True)
    contact = load(work / f"{edition}-contact.json")
    revision = contact["mapRevision"]
    assert revision == load(work / f"{edition}-equipment.json")["revision"]
    assert contact["world"] == SCENARIO.world and contact["tickRate"] == 60
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = open_view(browser, url, mode, revision)
        questions, labels = race_cases(page, contact)
        rows = measure(page, questions)
        gallery = {}
        if mode == "800-off":
            baseline = rows if edition == "before" else load(
                work / "before" / mode / "race.json")["observations"]
            gallery = race_photos(page, dest, questions, baseline)
    write(dest / "race.json", dict(revision=revision, observations=rows, labels=labels, gallery=gallery))
    print(edition, mode, len(rows), "opening samples", flush=True)


def parked_pass(url, work, edition, mode):
    dest = work / edition / mode
    dest.mkdir(exist_ok=True, parents=True)
    control = load(work / f"{edition}-parked.json")
    revision = control["mapRevision"]
    assert revision == load(work / f"{edition}-equipment.json")["revision"]
    assert (control["cyanMark"], control["amberMark"]) == ("B", "A")
    frames = control["samples"]
    assert [f["tick"] for f in frames] == list(range(664))
    for frame in frames[126:]:
        assert all(frame["amber"][k] == frames[125]["amber"][k] for k in ("x", "y", "z", "yaw"))
        frame["amber"]["isMoving"] = False
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = open_view(browser, url, mode, revision)
        questions, labels = {}, {}
        for side, other, ray in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            targets = [actor(f[other]) for f in frames]
            remote = page.evaluate(GAIT, [dict(tick=t, actor=a) for t, a in enumerate(targets)])
            for t in range(560, len(frames)):
                frame = frames[t]
                cam = {**actor(frame[side]), "yaw": frame[ray]["aimYaw"]}
                actual = {**remote[t], **{k: targets[t][k] for k in ("x", "y", "z", "yaw")}}
                for presentation, body in (("parked", remote[t]), ("parked-native", actual)):
                    k = f"c7B-a4A/{cam['id']}/{presentation}/{t}"
                    questions[k] = query(cam, body, t)
                    labels[k] = dict(tick=t, site=presentation, sight=frame[ray]["torsoSight"],
                                     pulse=frame[ray]["pulseReaches"])
        assert len(questions) == 416
        rows = measure(page, questions)
        gallery = {}
        if mode == "800-off":
            for seat in ("c7", "a4"):
                for t in range(591, 598):
                    key = f"c7B-a4A/{seat}/parked/{t}"
                    name = f"{seat}-parked-{t}.png"
                    original(page, questions[key]).save(dest / name)
                    gallery[key] = name
    write(dest / "parked.json", dict(revision=revision, observations=rows, labels=labels, gallery=gallery))
    print(edition, mode, len(rows), "held position samples", flush=True)


def edge_pass(url, work, edition, mode):
    """Check the early edge of the service house before the deck crossing."""
    dest = work / edition / mode
    contact = load(work / f"{edition}-contact.json")
    revision = contact["mapRevision"]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = open_view(browser, url, mode, revision)
        inputs, labels = race_cases(page, contact, start=525)
        questions = {k: q for k, q in inputs.items() if labels[k]["site"] != "aim" and labels[k]["tick"] < 560}
        assert len(questions) == 280
        observed = measure(page, questions)
    write(dest / "edge.json", dict(revision=revision, observations=observed,
                                   labels={k: labels[k] for k in questions}, gallery={}))
    print(edition, mode, len(observed), "early edge controls", flush=True)


def contrast_proof(url, work, mode):
    """Isolate colour differences by removing only new faces behind the rival."""
    dest = work / "after" / mode
    before = load(work / "before" / mode / "sites.json")["observations"]
    after = load(dest / "sites.json")["observations"]
    changed = [k for k in before if before[k] != after[k]]
    if not changed:
        write(dest / "background.json", dict(changes=[]))
        return
    equipment = load(work / "after-equipment.json")
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = open_view(browser, url, mode, equipment["revision"])
        queries, _ = equipment_cases(page, equipment)
        batch = [queries[k] for k in changed]
        current = [after[k] for k in changed]
        assert read_query(page, batch) == current
        masks = {}
        for mesh in ("frontline-screen-2", "frontline-foundry", "frontline-salvage", "parallax-alignment"):
            count = page.evaluate("""id => {
                const scene = view.scene, site = scene.meshes.find(m=>m.id===id);
                const kept = site.faces.filter(f=>!f.material.startsWith("sl"));
                view.depot.setScene({...scene,meshes:scene.meshes.map(m=>m.id===id?{...m,faces:kept}:m)},
                                    'observatory');
                return site.faces.length-kept.length;
            }""", mesh)
            assert count
            control = read_query(page, batch)
            masks[mesh] = dict(faces=count,
                matchesEarlier=[k for k, row in zip(changed, control, strict=True) if row == before[k]],
                matchesCurrent=[k for k, row in zip(changed, control, strict=True) if row == after[k]])
        page.evaluate("()=>view.depot.setScene(view.scene,'observatory')")
        assert read_query(page, batch) == current
    write(dest / "background.json", dict(changes=changed, masked=masks, restored=True))
    print(mode, {k: len(v["matchesEarlier"]) for k, v in masks.items()}, flush=True)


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
                              assignments=races["assignments"], parked=parked["samples"])
    if poses["before"] != poses["after"]:
        raise ValueError("Native positions or signed sightlines changed between publications")
    return builds, poses["after"]


def windows(rows):
    result = {}
    groups = {}
    for key, row in rows.items():
        if "sight" in row:
            groups.setdefault(key.rsplit("/", 1)[0], []).append(row)
    for group, values in sorted(groups.items()):
        seq = sorted(values, key=lambda v: v["tick"])
        start = seq[0]["tick"]
        assert [r["tick"] for r in seq] == list(range(start, seq[-1]["tick"] + 1))

        def intervals(series):
            return [[a + start, b + start] for a, b in onset(series)["windows"]]

        result[group] = dict(ticks=[start, seq[-1]["tick"]],
                             sight=intervals([r["sight"] for r in seq]),
                             pulse=intervals([r["pulse"] for r in seq]),
                             before=intervals([r["before"]["onBody"] for r in seq]),
                             after=intervals([r["after"]["onBody"] for r in seq]))
    return result


def seal(work):
    out = work / "sealed"
    (out / "photos").mkdir(exist_ok=True, parents=True)
    builds, inputs = matched_inputs(work)
    totals, renderers, records, first_sight = {}, {}, {}, {}
    changes, risks, photos = [], [], []
    for mode in MODES:
        totals[mode], records[mode] = {}, {}
        for family in ("sites", "race", "parked", "edge"):
            runs = {e: load(work / e / mode / f"{family}.json") for e in builds}
            assert all(d["revision"] == builds[e]["revision"] for e, d in runs.items())
            before, after = runs["before"], runs["after"]
            if family == "sites":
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
                retain = family == "sites" or row["tick"] in (539, 541, 594, 597)
                photos.append(view_pair(out, work, mode, key, name, row, retain))
        assert len(records[mode]) == 5780
        first_sight[mode] = windows(records[mode])
    report = dict(world=SCENARIO.world, builds=builds, renderers=renderers, nativeMatched=True,
                  nativeWalks=len(inputs["routes"]), pairedComparisons=sum(map(len, records.values())),
                  background={m: load(work / "after" / m / "background.json") for m in MODES},
                  totals=totals, windows=first_sight, photos=photos, changes=changes, alphaOrLostPlayer=risks,
                  inputs=archived(out, "poses.json.gz", inputs), samples=archived(out, "samples.json.gz", records),
                  methods=[
                      "The Wayfinder crosses both faces of the listening dish, AI array and crates. All four stance pairs walk both directions with native feet sampled every 25 cm and gait sampled from 20 Hz snapshots. The camera keeps the rival centred. The photos select standing and crouching examples nearest half-exposure in the earlier build.",
                      "C7 and A4 use both native signed approaches through the second deck entry. Aim faces the rival at the native torso bearing, displaying the remote player through the published 20 Hz interpolator. From tick 525, travel uses movement yaw instead, and native uses actual remote feet and yaw at the same gait with centred aim.",
                      "The parked control holds A4 at the first deck entry position and yaw from tick 125, clearing its moving flag on later ticks. Both cameras aim at the rival's native position. Ticks 560 through 663 compare the presented remote player with native position and yaw. Timing windows use inclusive 60 Hz ticks within each measured range.",
                      "Background controls hide just the new surfaces on one fixture per pass and then restore them. MatchesEarlier lists the observations that reproduce the earlier colour and body measurements exactly.",
                      "A clear-depth control separates offscreen cases from covered bodies. Depth-tested actor alpha excludes boot shadows. On-body colour counts changed RGB when suppressing the actor but preserving the boot shadow. The server torso ray, the rendered body and the human ability to recognise that body are distinct tests. No physical handset or network latency was measured."
                  ])
    write(out / "sunletter-sight.json", report)
    print(report["pairedComparisons"], "paired observations,", len(changes), "changes,", len(risks), "risks")
    if risks:
        raise RuntimeError(f"Changed body mask or lost colour: {risks[:8]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before_url", "after_url"):
        parser.add_argument(name)
    for name in ("before_publication", "after_publication", "contacts", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage not in ("all", edition):
            continue
        native(getattr(args, edition + "_publication"), work, edition, SCENARIO)
        for kind in ("contact", "parked"):
            shutil.copyfile(args.contacts / f"{edition}-parallax-{kind}.json", work / f"{edition}-{kind}.json")
        for fn in (equipment_pass, race_pass, parked_pass, edge_pass):
            all_modes(fn, getattr(args, edition + "_url"), work, edition)
        if edition == "after":
            with ThreadPoolExecutor(3) as pool:
                jobs = [pool.submit(contrast_proof, args.after_url, work, m) for m in MODES]
                for job in jobs:
                    job.result()
    if args.stage in ("all", "seal"):
        seal(work)


if __name__ == "__main__":
    main()
