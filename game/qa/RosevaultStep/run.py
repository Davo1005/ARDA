"""Replay Rosevault steps against a published game and seal portable evidence."""
from collections import Counter
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import math
import subprocess


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def canonical_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def save_json(path, value):
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def manifest(publication):
    files = sorted(path for path in publication.rglob("*") if path.is_file())
    records = sorted((path.relative_to(publication).as_posix(), sha256(path.read_bytes())) for path in files)
    payload = "".join(f"{name}\t{digest}\n" for name, digest in records).encode()
    return {
        "fileCount": len(records),
        "manifestSha256": sha256(payload),
        "format": "UTF-8, every relative path in ordinal order, tab, lowercase SHA-256 of file, LF",
    }


def outcomes(shots):
    return dict(Counter(f"{shot['recipient'] or 'miss'}/{shot['damage']}" for shot in shots))


def c1(frame):
    return next(actor for actor in frame["actors"] if actor["id"] == "c1")


def measure_walk(frames, side, posture):
    series = [f for f in frames if f["side"] == side and f["posture"] == posture]
    check([f["tick"] for f in series] == list(range(31)), "Missing step frame")
    walkers = [c1(f) for f in series]
    for walker in walkers:
        check(walker["wallContactSequence"] == 0 and walker["grounded"], "Step lost its clear grounded path")
        check(not walker["crouching"] and not walker["sprinting"], "C1 stance changed")
        check((walker["yaw"], walker["z"], walker["y"]) == (0, -19, 0), "C1 turned or left the line")

    expected_end = -3.5 if side == "left" else -0.5
    check(walkers[0]["x"] == -2 and math.isclose(walkers[-1]["x"], expected_end, abs_tol=1e-9),
          "Incorrect displacement")
    for frame in series:
        check(frame["camera"]["id"] == "c5" and frame["camera"]["yaw"] == frame["shot"]["yaw"],
              "Camera and accepted shot disagree")
        check(any(a["id"] == "a3" and not a["crouching"] for a in frame["actors"]),
              "A3 was absent or crouched")

    occupied = outcomes(f["shot"] for f in series)
    check(occupied == {"a3/50": 31}, "Unexpected C5 centre recipient")
    controls = {name: outcomes(f["controls"][name] for f in series) for name in series[0]["controls"]}
    for name in ("held-c1", "omit-c1"):
        check(controls[name] == occupied, f"{name} changed recipient")
    for name in ("omit-a3", "duel"):
        check(controls[name] == {"miss/0": 31}, f"{name} transferred damage")

    nearest = min(
        math.hypot(walker["x"] - actor["x"], walker["z"] - actor["z"])
        for frame, walker in zip(series, walkers)
        for actor in frame["actors"] if actor["id"] != "c1"
    )
    reached_stop = next(index for index, walker in enumerate(walkers)
                        if math.isclose(walker["x"], expected_end, abs_tol=1e-9))
    return {
        "side": side, "posture": posture, "samples": len(series),
        "startX": walkers[0]["x"], "finalX": round(walkers[-1]["x"], 9),
        "reachedStopTick": reached_stop, "nearestOtherSeatCentreM": round(nearest, 8), "wallContacts": 0,
        "acceptedOccupied": occupied, "acceptedCounterfactuals": controls,
    }


def static_counts(controls):
    table = {}
    for row in controls:
        shooter, aim, fixture, offset = (row[key] for key in ("sh", "aim", "fixture", "offset"))
        expected = None
        if aim == "a7" and shooter in ("c1", "c5") and offset == 0 and fixture == "occupied":
            expected = "a3"
        if shooter == "a7" and aim == "c1" and offset == .054:
            expected = "c1"
        check(row["shot"]["recipient"] == expected, f"Static {shooter}>{aim} {fixture} {offset} changed")
        key = f"{fixture} {round(offset * 1000):+d} mm"
        table.setdefault(f"{shooter}>{aim}", {}).setdefault(key, []).append(row["shot"])
    return {pair: {key: outcomes(values) for key, values in sorted(groups.items())}
            for pair, groups in sorted(table.items())}


def compare(previous, current, previous_report):
    old_frames, new_frames = previous["frames"], current["frames"]
    check(len(old_frames) == len(new_frames), "Release frame counts differ")
    def native(frame):
        return {key: value for key, value in frame.items() if key != "renderActors"}
    return {
        "release": previous["release"], "revision": previous["revision"],
        "serverSha256": previous["serverSha256"], "baselinePublication": previous_report["publication"],
        "nativeFrameRowsChanged": sum(native(a) != native(b) for a, b in zip(old_frames, new_frames)),
        "remoteDisplayRowsChanged": sum(a["renderActors"] != b["renderActors"] for a, b in zip(old_frames, new_frames)),
        "staticControlsChanged": sum(a != b for a, b in zip(previous["staticControls"], current["staticControls"])),
    }


def seal(phase, publication, output, label, frame_path):
    data = read_json(frame_path)
    frames, controls = data["frames"], data["staticControls"]
    check(len(frames) == 248 and len(controls) == 160, "Incomplete roster or frame fixture")
    check(data["serverSha256"] == sha256((publication / "PrismYard.Server.dll").read_bytes()), "Server mismatch")
    walks = [measure_walk(frames, side, posture) for side in ("left", "right")
             for posture in ("SS", "SC", "CS", "CC")]
    shots = [shot for frame in frames for shot in [frame["shot"], *frame["controls"].values()]]
    shots.extend(row["shot"] for row in controls)
    check(all(s["accepted"] and s["sequenceAfter"] == s["sequenceBefore"] + 1 for s in shots), "Unaccepted pulse")

    sealed = output / "sealed"
    sealed.mkdir(exist_ok=True)
    bundle = f"{phase}-step-frames.json.gz"
    payload = frame_path.read_bytes()
    (sealed / bundle).write_bytes(gzip.compress(payload, mtime=0))
    report = {
        "release": label, "world": "Rosevault", "mapKey": "yerevan", "revision": data["revision"],
        "serverSha256": data["serverSha256"], "publication": manifest(publication),
        "framesFile": bundle, "uncompressedFramesSha256": sha256(payload),
        "nativeFrameAndControlSha256": sha256(canonical_bytes([frames, controls])),
        "input": {
            "rateHz": 60, "heldInputTicks": 18, "frames": "0 through 30 inclusive",
            "speed": "Standing full normal strafe along world X, no sprint, spawn yaw unchanged. After tick 18 retain the yaw and release the strafe; integrate braking. On reaching the stop keep observing until tick 30.",
            "roster": "All sixteen original spawn seats, all Wayfinders, default M4A4. C5 shooter and aimed A7 have specified stance. Recipient A3 remains standing. Native shots are isolated per captured tick and counterfactual, with pre-shot animation poses.",
            "timeAndGait": data["clock"],
        },
        "frames": len(frames), "acceptedShots": len(shots), "actualRecipientAndDamage": outcomes(shots),
        "series": walks, "staticControlCounts": static_counts(controls),
        "limits": "Local deterministic movement and pulse tests; RivalMotion uses ideal 20 Hz snapshots sampled at 60 Hz without network jitter. Time/colour of first rendered visibility is assessed in the companion renderer report.",
    }
    if phase == "after":
        previous = read_json(output / "before-frames.json")
        previous_report = read_json(sealed / "before-step.json")
        report["baselineComparison"] = compare(previous, data, previous_report)
    save_json(sealed / f"{phase}-step.json", report)
    print(f"{label} {data['revision']}: {len(frames)} frames, {len(shots)} accepted shots")
    if phase == "after":
        changes = report["baselineComparison"]
        print("Changed rows:", {k: n for k, n in changes.items() if k.endswith("Changed")})
        check(not any(n for k, n in changes.items() if k.endswith("Changed")), "Release comparison has differences")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("release")
    args = parser.parse_args()
    publication, output = args.publication.resolve(), args.output.resolve()
    check(output != publication and publication not in output.parents, "Output must be outside the published game")
    if args.phase == "after":
        check((output / "sealed" / "before-step.json").is_file(), "Run before with the same output directory first")
    output.mkdir(exist_ok=True, parents=True)
    source = Path(__file__).resolve().parent
    binary = output / f"{args.phase}-bin"
    subprocess.run([
        "dotnet", "build", source / "Step.csproj", "-c", "Release",
        "--artifacts-path", output / f"{args.phase}-compiler", "-o", binary,
        "-p:GameDir=" + str(publication), "-v:q",
    ], check=True)
    raw = output / f"{args.phase}-raw.json"
    frames = output / f"{args.phase}-frames.json"
    subprocess.run(["dotnet", binary / "BotNavigationChecks.dll", publication, raw, args.release], check=True)
    subprocess.run(["node", source / "frame-clock.mjs", publication, raw, frames], check=True)
    seal(args.phase, publication, output, args.release, frames)


if __name__ == "__main__":
    main()
