"""Recheck both sides of the Tideglass exhibits with the published rigs and collision.

Run TideglassArrivals/run.py before and after first. Its sealed directory supplies
the two native contact files. Each --stage can also run while the other server is down.
"""
import argparse
import gzip
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from flaskline_check import (
    MODES, capture_race, frame_input, load, native, open_page, original, prepare_race,
    read_query, write,
)


def walk_inputs(work, edition):
    for family in ("edge", "wheel"):
        data = load(work / f"{edition}-{family}.json")
        for row in data["routes"]:
            label = f"{row['lane']}/{row['dir']}/{row['posture']}"
            yield label, row["frames"]


def walk_capture(url, work, edition, mode):
    report = load(work / f"{edition}-edge.json")
    dest = work / edition
    dest.mkdir(exist_ok=True)
    baseline = (load(work / "before" / f"{mode}-walk.json")["observations"]
                if edition == "after" and mode == "800-off" else None)
    frames = {}
    pictures = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = open_page(browser, url, mode, report["revision"])
        renderer = page.evaluate("""() => {
            const gl=view.depot.gl, ext=gl.getExtension('WEBGL_debug_renderer_info');
            return gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER);
        }""")
        for label, group in walk_inputs(work, edition):
            poses = [frame_input(f) for f in group]
            rows = []
            for i in range(0, len(poses), 15):
                rows.extend(read_query(page, poses[i:i+15]))
            for f, r in zip(group, rows, strict=True):
                frames[f"{label}/{f['tick']}"] = r
                if not r["unobstructed"]:
                    raise RuntimeError(f"Offscreen control on aimed walk {label}")
            if mode == "800-off" and label.endswith("/out/SS"):
                lane = label.split("/")[0]
                if lane.startswith("quay"):
                    index = min(range(len(group)), key=lambda i: abs(
                        poses[i]["camera"]["x"] - poses[i]["actors"][0]["x"]))
                else:
                    # Use the same exposure transition in both builds, even on a regression.
                    ref = rows if edition == "before" else [
                        baseline[f"{label}/{f['tick']}"] for f in group
                    ]
                    index = min(range(len(ref)), key=lambda i: abs(
                        ref[i]["body"] / ref[i]["unobstructed"] - .5))
                pic = dest / f"{lane}.png"
                original(page, poses[index]).save(pic)
                key = f"{label}/{group[index]['tick']}"
                pictures[key] = pic.name
    write(dest / f"{mode}-walk.json", dict(
        revision=report["revision"], renderer=renderer, observations=frames, pictures=pictures))
    print("walk", edition, mode, len(frames), flush=True)


WHEEL_ROUTE = "wheel-east/out/SS"
WHEEL_TICKS = (8, 11, 14, 17)


def capture_sequence(url, work, edition):
    """Recheck the east wheel transition and photograph the same poses."""
    dest = work / edition
    report = load(dest / "800-off-walk.json")
    route = dict(walk_inputs(work, edition))[WHEEL_ROUTE]
    poses = [frame_input(f) for f in route if f["tick"] in WHEEL_TICKS]
    expected = [report["observations"][f"{WHEEL_ROUTE}/{t}"] for t in WHEEL_TICKS]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = open_page(browser, url, "800-off", report["revision"])
        assert read_query(page, poses) == expected
        for tick, pose in zip(WHEEL_TICKS, poses, strict=True):
            filename = report["pictures"].get(f"{WHEEL_ROUTE}/{tick}", f"wheel-{tick}.png")
            original(page, pose).save(dest / filename)


def capture(url, publication, contacts, work, edition):
    work.mkdir(exist_ok=True, parents=True)
    native(publication, work, edition)
    subprocess.run(["dotnet", str(work / f"{edition}-bin/BotNavigationChecks.dll"),
                    str(publication.resolve()), str(work / f"{edition}-wheel.json"), "--wheel"],
                   check=True)
    prepare_race(contacts / f"{edition}-tideglass-contact.json", work, edition)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(fn, url, work, edition, mode)
                for fn in (walk_capture, capture_race) for mode in MODES]
        for job in jobs:
            job.result()
    capture_sequence(url, work, edition)


def archive(path, payload):
    data = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
    compressed = gzip.compress(data, mtime=0)
    path.write_bytes(compressed)
    return dict(file=path.name, sha256=hashlib.sha256(compressed).hexdigest())


def visibility_counts(rows):
    total = len(rows)
    outside = sum(not row["unobstructed"] for row in rows)
    clear = sum(row["body"] == row["unobstructed"] > 0 for row in rows)
    covered = sum(not row["body"] and bool(row["unobstructed"]) for row in rows)
    return dict(samples=total, outside=outside, clear=clear, covered=covered,
                partial=total - outside - clear - covered)


def photos(work, out, runs, keys):
    folder = out / "photos"
    folder.mkdir(exist_ok=True)
    pictures = {}
    files_by_key = runs["before"]["pictures"].copy()
    assert len(files_by_key) == 8 and files_by_key == runs["after"]["pictures"]
    sequence = [f"{WHEEL_ROUTE}/{tick}" for tick in WHEEL_TICKS]
    for key, tick in zip(sequence, WHEEL_TICKS):
        files_by_key.setdefault(key, f"wheel-{tick}.png")
    for key, filename in files_by_key.items():
        assert key in keys
        files = {}
        images = []
        pose = keys[key]
        for edition in ("before", "after"):
            with Image.open(work / edition / filename) as img:
                image = img.convert("RGB")
            assert image.size == (800, 450)
            images.append(image)
            name = f"photos/{edition}-{filename}"
            image.save(out / name, compress_level=6)
            files[edition] = name
        mask = ImageChops.difference(*images)
        changed = mask.convert("L", (1, 1, 1, 0)).histogram()
        obs = runs["after"]["observations"][key]
        pictures[key] = dict(
            key=key, files=files, changed=sum(changed[1:]), bounds=mask.getbbox(),
            body=obs["body"], unobstructed=obs["unobstructed"], onBody=obs["onBody"],
            nativePulse=pose["pulseReaches"], box=obs["box"])
    return list(pictures.values()), [pictures[key] for key in sequence]


def seal(work):
    out = work / "sealed"
    out.mkdir(exist_ok=True)
    builds = {}
    inputs = {}
    for edition in ("before", "after"):
        data = [load(work / f"{edition}-{name}.json") for name in ("edge", "wheel")]
        assert len({(d["revision"], d["serverSha256"]) for d in data}) == 1
        assert all(len(d["routes"]) == 32 and d["rateHz"] == 60 for d in data)
        assert all(not r["wallContacts"] and all(f["grounded"] for f in r["frames"])
                   for d in data for r in d["routes"])
        builds[edition] = dict(revision=data[0]["revision"], serverSha256=data[0]["serverSha256"])
        race = load(work / f"{edition}-race.json")
        assert race["revision"] == builds[edition]["revision"]
        inputs[edition] = dict(walks=[r for d in data for r in d["routes"]], race=race["rounds"],
                               lanes=[lane for d in data for lane in d["lanes"]], surfaces=data[0]["surfaces"])
    if inputs["before"] != inputs["after"]:
        raise RuntimeError("Native paths, gate approaches or opening inputs changed between builds")
    poses = {f"{label}/{f['tick']}": f for label, fs in walk_inputs(work, "before") for f in fs}
    counts = {}
    gallery = []
    totals = 0
    differences = []
    lost = []
    controls = {}
    records = {}
    for mode in MODES:
        records[mode] = {}
        counts[mode] = {}
        for group in ("race", "walk"):
            runs = {e: load(work / e / f"{mode}-{group}.json") for e in builds}
            assert all(v["revision"] == builds[e]["revision"] for e, v in runs.items())
            ref, new = (runs[e]["observations"] for e in builds)
            if group == "race":
                assert len(ref) == 976 and runs["before"]["frames"] == runs["after"]["frames"]
            else:
                assert poses.keys() == ref.keys()
                controls[mode] = {e: r["renderer"] for e, r in runs.items()}
                if mode == "800-off":
                    gallery, sequence = photos(work, out, runs, poses)
            assert ref.keys() == new.keys()
            totals += len(ref)
            by_lane = {}
            for key, old in ref.items():
                row = new[key]
                by_lane.setdefault(key.split("/")[0], []).append(row)
                assert row.keys() == old.keys()
                changed = [k for k in row if row[k] != old[k]]
                if changed:
                    differences.append(dict(mode=mode, key=key, fields=changed,
                                            before=old["onBody"], after=row["onBody"]))
                if (old["bodyHash"] != row["bodyHash"] or old["unobstructed"] != row["unobstructed"]
                        or (old["onBody"] and not row["onBody"])):
                    lost.append([mode, key])
            counts[mode][group] = {k: visibility_counts(v) for k, v in by_lane.items()}
            records[mode][group] = dict(before=ref, after=new)
    report = dict(
        world="tideglass-works", builds=builds, nativeWalks=64, samplesPerMode=dict(walk=len(poses), race=976),
        pairedComparisons=totals, counts=counts, renderers=controls, nativeMatched=True,
        changes=differences, alphaOrLostPlayer=lost, photos=gallery, wheelSequence=sequence,
        samples=archive(out / "samples.json.gz", records), inputs=archive(out / "poses.json.gz", inputs["before"]),
        method=[
            "Wayfinder traverses both sides of the flasks, gripper and sluice wheel, then the quay with each gate leaf in the background. The gate itself is outside the playable boundary. Both teams swap roles in the return direction. Four standing and crouched combinations use the published 60 Hz movement controller sampled at 25 cm intervals and at the last stride. A fixed opponent faces the middle of each walk.",
            "The two Fitter C2 and A6 opening assignments use ticks 0 through 60. Each observer faces the rival and then follows the movement yaw in separate trials, with native or 20 Hz client-interpolated rival positions at the same gait. This uses simulated on-time local snapshots.",
            "Compare the depth-tested WebGL body alpha against a clear-depth control. Measure natural colour by suppressing only the rival body while retaining its shadow. Body hashes include screen positions and opacity. Offscreen controls have no body inside the viewport even after clearing depth.",
            "Photos select the nearest half-exposure sample from the earlier standing outward walk, or the closest alignment with a gate leaf on the quay. Both builds use exactly the same pose. The east wheel sequence follows ticks 8, 11, 14 and 17 of the same standing walk. The native torso ray can be blocked when limbs are still visible."
        ])
    write(out / "ferryman-sight.json", report)
    print("Paired:", totals, "changes:", len(differences), "alpha or lost:", len(lost))
    if lost:
        raise RuntimeError(f"Inspect changed actor masks or lost body colour at {lost[:5]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("before_pub", type=Path)
    parser.add_argument("after_pub", type=Path)
    parser.add_argument("contacts", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    for edition in ("before", "after"):
        if args.stage in ("all", edition):
            capture(getattr(args, edition + "_url"), getattr(args, edition + "_pub"),
                    args.contacts, work, edition)
    if args.stage in ("all", "seal"):
        seal(work)


if __name__ == "__main__":
    main()
