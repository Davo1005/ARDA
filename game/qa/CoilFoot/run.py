"""Replay original Coil Market locker rows using the signed ARDA controller and publications."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

# Keep all generated files in the chosen output directory even when this source is checked in.
sys.dont_write_bytecode = True
from signed_cases import recorded


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def package_manifest(publication):
    files = sorted((p.relative_to(publication).as_posix(), sha(p.read_bytes()))
                   for p in publication.rglob("*") if p.is_file())
    return {"files": len(files),
            "sha256": sha("".join(f"{name}\t{value}\n" for name, value in files).encode())}


def count_by(rows, key):
    return dict(Counter(key(row) for row in rows))


def collect(rows):
    totals = defaultdict(Counter)
    for row in rows:
        for model, variants in row["nativeByModel"].items():
            for fixture, shot in variants.items():
                require(shot["accepted"], "Unaccepted command")
                if shot["recipient"] == row["aim"]:
                    require(shot["damage"] == 50 and shot["direct"] and shot["firstSolidM"] is None,
                            "Damage to aimed rival crossed a solid or did not match the standard hit")
                    outcome = "intended"
                elif shot["recipient"] is not None:
                    outcome = "other:" + shot["recipient"]
                elif not shot["withinCylinder"]:
                    outcome = "missOutsideCylinder"
                else:
                    require(shot["firstSolidM"] is not None and not shot["direct"], "Unexplained centreline miss")
                    require(shot["firstSolidM"] <= shot["targetEntryM"], "Occluder beyond the target")
                    outcome = "missAtSolid"
                totals[(row["side"], row["group"], model, fixture)][outcome] += 1
    return {"/".join(k): dict(v) for k, v in sorted(totals.items())}


def inspect(data, last_tick):
    rows, controls = data["frames"], data["controls"]
    groups = defaultdict(list)
    for frame in rows:
        groups[frame["pose"], frame["side"]].append(frame)
    require(len(groups) == 64, "Need both sides for 31 locker rows and the smoothed control")
    require(count_by(controls, lambda r: r["group"]) == {"a1": 28, "a2": 4}, "Wrong signed control groups")
    for (pose, side), series in groups.items():
        require([r["tick"] for r in series] == list(range(last_tick + 1)), f"Missing ticks in {pose}/{side}")
        for row in series:
            cam = row["camera"]
            require(cam["id"] == "a8" and cam["yaw"] == row["shots"]["occupied"]["yaw"], "Camera/shot mismatch")
            require(cam["grounded"] and cam["wallContactSequence"] == 0 and abs(cam["z"] - 24) < 1e-9,
                    "Shooter left its clear aisle")
            require(len(row["actors"]) == len(row["renderActors"]) == 16, "Incomplete rendering roster")
        require(all(shot["recipient"] == "c8" for variants in series[0]["nativeByModel"].values()
                    for shot in variants.values()), "Historical start hit lost")
    for r in controls:
        require(all(shot["recipient"] == r["aim"] for variants in r["nativeByModel"].values()
                    for shot in variants.values()), "A1 or A2 positive control lost")
    panels = [row for row in rows if row["pose"] == "a8>c8/SC/102" and row["tick"] == 0]
    require(len(panels) == 2 and all(r["shots"]["duel"]["recipient"] == "c8" and r["sweep"] == "chord"
                and abs(r["offsetMm"] - 410) < 1e-8 for r in panels), "Missing signed smooth +410 pose")
    return groups


def inspect_east_pair(data):
    require(len(data["frames"]) == 128 and not data["controls"], "Unexpected matched eastern sample size")
    groups = defaultdict(list)
    for row in data["frames"]:
        require(row["side"] == "east" and row["pose"] in ("a8>c8/SS/16", "a8>c8/CS/16"),
                "Unexpected pose in eastern continuation")
        require(row["camera"]["grounded"] and row["camera"]["wallContactSequence"] == 0,
                "Motion contacted a wall")
        groups[row["pose"], row["side"]].append(row)
    for (pose, _), series in groups.items():
        expected = 82 if "/CS/" in pose else 46
        require([r["tick"] for r in series] == list(range(expected)), "Missing eastern tick")
        require(abs(series[-1]["camera"]["x"] - 3.9) < 1e-9, "Sources did not reach matched world X")
    return groups


def terminal_obstruction(series, cover):
    row = series[-1]
    camera, shot = row["camera"], row["shots"]["duel"]
    distance, yaw = shot["firstSolidM"], shot["yaw"]
    require(distance is not None and not shot["direct"] and shot["recipient"] is None,
            "Expected the terminal native shot to stop at cover")
    x = camera["x"] + distance * math.sin(yaw)
    z = camera["z"] + distance * math.cos(yaw)
    matches = [i for i, block in enumerate(cover)
               if abs(x - block["x"]) <= block["w"] / 2 + 1e-8 and
               abs(z - (block["z"] + block["d"] / 2)) < 1e-8]
    require(len(matches) == 1, "Terminal contact did not match exactly one cover face")
    index = matches[0]
    return {"tick": row["tick"], "sourceX": round(camera["x"], 9),
            "firstSolidM": distance, "contactX": x, "contactZ": z,
            "targetCylinderEntryM": shot["targetEntryM"], "actualRecipient": shot["recipient"],
            "frontlinesCoverArrayIndex": index, "cover": cover[index]}


def seal(label, publication, phase, output, suffix, last_tick):
    path = output / f"{phase}{suffix}-frames.json"
    info = read(path)
    require(info["serverSha256"] == sha((publication / "PrismYard.Server.dll").read_bytes()), "Wrong server")
    rows, controls = info["frames"], info["controls"]
    groups = inspect_east_pair(info) if suffix == "-east" else inspect(info, last_tick)
    blocked = collect(rows)
    stationary = collect(controls)
    directory = output / "sealed"
    directory.mkdir(exist_ok=True)
    bundle = f"{phase}{suffix}-coil-frames.json.gz"
    blob = path.read_bytes()
    (directory / bundle).write_bytes(gzip.compress(blob, mtime=0))
    report = {
        "release": label, "mapKey": info["world"], "revision": info["revision"], "serverSha256": info["serverSha256"],
        "publication": package_manifest(publication), "bundle": bundle, "uncompressedSha256": sha(blob),
        "renderFrames": len(rows), "signedLockerPoses": 2 if suffix == "-east" else 31, "additionalSmoothedControl": None if suffix == "-east" else "a8>c8/SC/102",
        "stationaryControls": count_by(controls, lambda r: r["sh"] + ">" + r["aim"]),
        "acceptedMovingShots": sum(sum(v.values()) for v in blocked.values()),
        "acceptedControlShots": sum(sum(v.values()) for v in stationary.values()),
        "movingOutcomesBySideGroupModelRoster": blocked,
        "stationaryOutcomesByControlModelRoster": stationary,
        "wayfinderLastTickBySideAndPosture": {
            f"{side}/{series[0]['posture']}": {"tick": series[-1]["tick"], "x": round(series[-1]["camera"]["x"], 9)}
            for (_, side), series in groups.items()},
        "tickRateHz": 60, "firstTick": 0, "lastTick": max(r["tick"] for r in rows), "renderClock": info["delivery"],
        "method": "Each room registers all original seats before each independently accepted pulse. The shooter faces the signed aim at the stationary target and holds normal world-X input. Three uniform rosters repeat each native test. For A8 and A2 use the full room, duel and omit-only-A1. For A1 as shooter use the full room and duel. Render actors in these files are Wayfinders.",
        "scope": "A solid check tests the specific heading up to its first target-cylinder intersection using the real actor heights. A different ray may show a limb even when the tested heading is blocked. First natural colour, body-only pixels, true mesh-depth leakage and foot shadows are measured by a separate rendering fixture. The +450 mm cases are true cylinder tangencies, and floating-point changes during movement may legitimately miss the cylinder.",
    }
    if suffix == "-east":
        cover = read(publication / "wwwroot/assets/frontlines.json")[info["world"]]["cover"]
        report["eastTerminalSignedRay"] = {
            series[-1]["posture"]: terminal_obstruction(series, cover) for series in groups.values()}
    if phase == "after":
        base = read(output / f"before{suffix}-frames.json")
        require(len(base["frames"]) == len(rows) and len(base["controls"]) == len(controls), "Inconsistent coverage")
        changed, transferred, new, removed = 0, 0, 0, 0
        for a, b in zip(base["frames"] + base["controls"], rows + controls):
            for model, variants in a["nativeByModel"].items():
                for fixture, source in variants.items():
                    target = b["nativeByModel"][model][fixture]
                    changed += source != target
                    new += source["recipient"] is None and target["recipient"] is not None
                    removed += source["recipient"] is not None and target["recipient"] is None
                    transferred += source["recipient"] is not None and target["recipient"] is not None and source["recipient"] != target["recipient"]
        report["baseline"] = {"release": base["release"], "revision": base["revision"], "serverSha256": base["serverSha256"]}
        report["changes"] = {
            "fullFrameRows": sum(a != b for a,b in zip(base["frames"], rows)),
            "fullStationaryRows": sum(a != b for a,b in zip(base["controls"], controls)),
            "actualShotOrNativeTrace": changed, "newlyDamaging": new, "damageRemoved": removed, "recipientTransferred": transferred,
        }
    (directory / f"{phase}{suffix}-coil-foot.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
    require(not any(report.get("changes", {}).values()), "Edition differs; inspect receipt")
    print(label, info["revision"], len(rows), "frames;", report["acceptedMovingShots"] + report["acceptedControlShots"], "native shots")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("label")
    parser.add_argument("--through-tick", type=int, choices=(15, 45), default=15)
    parser.add_argument("--east-pair", action="store_true", help="Match standing and crouched +432 mm departures at world X=3.9")
    parser.add_argument("--repo", type=Path)
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    repo = args.repo.resolve() if args.repo else next((p for p in source.parents if (p / "game/verification/arda-worlds/sightglass/corner.json").is_file()), None)
    require(repo is not None, "Set --repo to the ARDA checkout")
    publication, out = args.publication.resolve(), args.output.resolve()
    require(out != publication and publication not in out.parents, "Output must be separate from the publication")
    suffix = "-east" if args.east_pair else "" if args.through_tick == 15 else "-long"
    phase = args.phase
    if phase == "after":
        require((out / f"before{suffix}-frames.json").is_file(), "Run matching before phase first")
    out.mkdir(exist_ok=True, parents=True)
    cases = out / "cases.json"
    cases.write_text(json.dumps(recorded(repo)), encoding="utf8")
    binary = out / f"{phase}{suffix}-bin"
    subprocess.run(["dotnet", "build", source / "LockerStep.csproj", "-c", "Release", "--artifacts-path",
                    out / f"{phase}{suffix}-compiler", "-o", binary, f"-p:GameDir={publication}", "-v:q"], check=True)
    raw = out / f"{phase}{suffix}-raw.json"
    subprocess.run(["dotnet", binary / "BotNavigationChecks.dll", publication, cases, raw, args.label, str(args.through_tick), "east-pair" if args.east_pair else "full"], check=True)
    subprocess.run(["node", source / "render-poses.mjs", publication, raw, out / f"{phase}{suffix}-frames.json"], check=True)
    seal(args.label, publication, phase, out, suffix, args.through_tick)


if __name__ == "__main__":
    main()
