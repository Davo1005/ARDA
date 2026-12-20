"""Rivetline sight checks at every known trim gap, plus the previous alternate recipients.

Run ParallaxArrivals --world opal (including the recipient and edge pose ledgers)
before capturing both builds. Use the live game’s 20 Hz presentation, at 60 Hz aim.
"""
import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from highbeam_visibility import archived
from bellcord_visibility import view_pair
from kitewire_gallery import WORLD, bench_checks, recipients, stops
from lampline_check import GAIT, OPEN, SAMPLE, actor, load, original, probe_path, query, write
from rivetline_views import isolate_trim
from wildleaf_visibility import VIEWS, measure


GAPS = Path(__file__).resolve().parents[1] / "verification/arda-worlds/kitewire/native/opal-edges.json"


def edge_ticks():
    # The recorded empty corners from the last build define the regression population.
    rows = load(GAPS)["moving"]
    assert len(rows) == 135
    pairs = {}
    for pair, t, blocks in rows:
        selected = pairs.setdefault(pair, {})
        for i in (t - 1, t, t + 1):
            selected.setdefault(i, None)
        assert len(blocks) == 1
        selected[t] = blocks[0][0]
    for mark in ("AB", "BA"):
        # Confirm that the #26, clear, #30 sequence remains unchanged.
        pairs["C6/A7 " + mark][390] = None
    assert sum(map(len, pairs.values())) == 301
    return pairs


def cameras(page, nav, edition, rev):
    poses, labels = {}, {}
    selected = edge_ticks()
    ledger = load(nav / f"{edition}-opal-edges.json")
    assert ledger["mapRevision"] == rev and ledger["tickRate"] == 60
    assert ledger["referenceSha256"] == hashlib.sha256(GAPS.read_bytes()).hexdigest()
    for entry in ledger["assignments"]:
        frames = entry["samples"]
        c, a = (frames[0][side]["id"] for side in ("cyan", "amber"))
        marks = entry["cyanMark"] + entry["amberMark"]
        pair = f"{c}/{a} {marks}".upper()
        if pair not in selected:
            continue
        ticks = selected.pop(pair)
        frames = frames[:max(ticks) + 1]
        assert [f["tick"] for f in frames] == list(range(max(ticks) + 1))
        for side, other, ray in (("cyan", "amber", "cyanToAmber"), ("amber", "cyan", "amberToCyan")):
            models = page.evaluate(GAIT, [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)])
            for t, block in sorted(ticks.items()):
                f = frames[t]
                line = f[ray]
                hit = [h["index"] for h in (line["pulseHit"] or {}).get("faces", [])]
                if block is not None:
                    assert block in hit and not line["pulseReaches"], (pair, t, block, hit)
                if (c, a) == ("c6", "a7") and 388 <= t <= 390:
                    assert hit == {388: [26], 389: [], 390: [30]}[t]
                    assert line["pulseReaches"] == (t == 389)
                camera = dict(actor(f[side]), yaw=line["aimYaw"])
                key = f"{c}-{a}-{marks.lower()}/{camera['id']}/{t}"
                poses[key] = query(camera, models[t], t)
                labels[key] = dict(pair=pair, seat=camera["id"], tick=t, gap=block, faces=hit,
                                   pulse=line["pulseReaches"], sight=line["torsoSight"])
    assert not selected and len(poses) == 602
    alternate, photos, _ = recipients(page, nav, edition, rev)
    poses.update({"recipient/" + k: q for k, q in alternate.items()})
    station = stops(page)[0]["station-2x"]
    poses.update({"bench/" + k: q for k, q in bench_checks(page, photos, station).items()})
    assert len(poses) == 812
    return dict(revision=rev, poses=poses, labels=labels)


def open_game(browser, url):
    page = browser.new_page(viewport={"width": 640, "height": 360})
    page.goto(url.rstrip("/") + "/health")
    rev = page.evaluate(OPEN.replace("gyumri", WORLD))
    return page, rev


def init(page, mode):
    width, height, smooth = VIEWS[mode]
    page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
    page.evaluate("s=>{window.readBody=(0,eval)(s)}", SAMPLE)


def picture(label):
    c, t = label["pair"].split()[0], label["tick"]
    return t in {
        "C6/A1": (547, 548, 549, 550), "C1/A1": (364, 365, 366),
        "C6/A7": (5, 6, 25, 26, 388, 389, 390),
        "C8/A8": (8, 9), "C6/A8": (177, 180), "C8/A1": (46,),
    }.get(c, ())


def record(url, work, edition, mode, data):
    dest = work / edition / mode
    dest.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, rev = open_game(browser, url)
        assert data["revision"] == rev
        init(page, mode)
        poses = data["poses"]
        rows = measure(page, poses)
        print(edition, mode, len(rows), "sampled", flush=True)
        if edition == "after":
            prior = load(work / "before" / mode / "frames.json")
            changes = {k: (poses[k], prior[k], v) for k, v in rows.items() if prior[k] != v}
            print(mode, "alpha", [k for k, (_, a, b) in changes.items() if a["bodyHash"] != b["bodyHash"]][:20],
                  flush=True)
            isolate_trim(page, changes, dest)
        write(dest / "frames.json", rows)
        if mode == "640-off":
            for key, label in data["labels"].items():
                if picture(label):
                    original(page, poses[key]).save(dest / (key.replace("/", "-") + ".png"))


def capture(url, nav, work, edition):
    work.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, rev = open_game(browser, url)
        data = cameras(page, nav, edition, rev)
    write(work / (edition + ".json"), data)
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode, data) for mode in VIEWS]
        for job in jobs:
            job.result()


def seal(work, nav):
    out = work.parent / "sealed"
    (out / "photos").mkdir(exist_ok=True, parents=True)
    before, after = (load(work / (edition + ".json")) for edition in ("before", "after"))
    builds = dict(before=before.pop("revision"), after=after.pop("revision"))
    assert before == after
    for edition, revision in builds.items():
        ledger = load(nav / f"{edition}-opal-edges.json")
        assert ledger["mapRevision"] == revision and ledger["tickRate"] == 60
        assert ledger["referenceSha256"] == hashlib.sha256(GAPS.read_bytes()).hexdigest()
    results, controls, photos = {}, {}, []
    for mode in VIEWS:
        a, b = (load(work / edition / mode / "frames.json") for edition in builds)
        assert a.keys() == b.keys() == before["poses"].keys()
        rows = results[mode] = {}
        for key in a:
            rows[key] = dict(before=a[key], after=b[key], **before["labels"].get(key, {}))
        controls[mode] = load(work / "after" / mode / "controls.json")
        assert not controls[mode]["failures"]
        assert controls[mode]["changes"] == sum(a[k] != b[k] for k in a)
    risks = [[mode, key] for mode, rows in results.items() for key, case in rows.items()
             if case["before"]["bodyHash"] != case["after"]["bodyHash"]
             or case["before"]["unobstructed"] != case["after"]["unobstructed"]
             or bool(case["before"]["onBody"]) != bool(case["after"]["onBody"])]
    for key, label in before["labels"].items():
        if not picture(label):
            continue
        pair, t = label["pair"], label["tick"]
        if not ((pair == "C6/A7 AB" and t in (6, 25, 388, 389, 390))
                or (pair, t) in {("C1/A1 AB", 365), ("C6/A1 AB", 548), ("C6/A1 BA", 549),
                                 ("C8/A8 AB", 8), ("C6/A8 AB", 177), ("C8/A1 AB", 46)}
                or any(bad == key for _, bad in risks)):
            continue
        name = key.replace("/", "-") + ".png"
        photos.append(view_pair(out, work, "640-off", key, name, results["640-off"][key], True))
    report = dict(world=WORLD, builds=builds, posesMatched=True, knownGaps=135, pairedTicks=301,
                  comparisons=sum(map(len, results.values())), alternateRecipients=414, stagedBench=216,
                  camerasAtEdges=602, alphaOrLostPlayer=risks, controls=controls, photos=photos,
                  referenceSha256=hashlib.sha256(GAPS.read_bytes()).hexdigest(),
                  poses=archived(out, "edge-poses.json.gz", before),
                  samples=archived(out, "edge-samples.json.gz", results),
                  methods=[
                      "Both cameras on each of the 135 moving torso rays from the Kitewire edge ledger, "
                      "including one tick before and after each gap, with C6/A7 tick 390 added on both marks. "
                      "Native 60 Hz aim and 20 Hz remote presentation from spawn.",
                      "Repeat the Kitewire alternate target and signal bench controls. The latter use "
                      "standing and crouching poses at the edge of the walkable strip along the wall.",
                      "Solid actor alpha excludes effects and boot shadows. RGB contribution uses the normal "
                      "game view with the same shadows and translucent effects. Reproduce every change by "
                      "suppressing only the new trim and survey lights, then reinstating both."])
    write(out / "rivetline-edges.json", report)
    print(report["comparisons"], "edge and alternate comparisons", len(risks), "risks")
    if risks:
        raise ValueError(f"Changed actor mask or colour presence: {risks[:8]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("nav", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--stage", choices=("all", "before", "after", "seal"), default="all")
    args = parser.parse_args()
    for build in ("before", "after"):
        if args.stage in ("all", build):
            capture(getattr(args, build), args.nav, args.work / "edge", build)
    if args.stage in ("all", "seal"):
        seal(args.work / "edge", args.nav)
