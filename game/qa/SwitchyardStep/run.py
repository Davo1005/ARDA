"""Produce and compare native Switchyard motion, recipients, and route receipts."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
import subprocess

def load(path):
    return json.loads(path.read_bytes())

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())

def require(test, message):
    if not test:
        raise ValueError(message)

def package_info(publication):
    items = sorted((p.relative_to(publication).as_posix(), digest(p.read_bytes()))
                   for p in publication.rglob("*") if p.is_file())
    return {
        "files": len(items),
        "manifestSha256": digest("".join(f"{name}\t{value}\n" for name, value in items).encode()),
    }

def shot_windows(rows):
    return [[part[0]["tick"], part[-1]["tick"], victim]
            for victim, window in groupby(rows, lambda r: r["shot"]["recipient"])
            if (part := list(window))]

def inspect_frames(data):
    frames, controls = data["frames"], data["controls"]
    require(len(frames) == 384, "Incomplete eastward frame coverage")
    primary = defaultdict(list)
    extra = defaultdict(list)
    for row in frames:
        direction = f"{row['sh']}>{row['aim']}"
        primary[(direction, row["posture"], row["offsetMm"])].append(row)
        require(row["camera"]["id"] == row["sh"] and row["camera"]["yaw"] == row["shot"]["yaw"],
                "Local camera differs from the shot")
        require(row["camera"]["wallContactSequence"] == 0 and row["camera"]["grounded"],
                "Preview left its clear ground lane")
    for row in controls:
        direction = f"{row['sh']}>{row['aim']}"
        extra[(direction, row["posture"], row["action"], row["offsetMm"])].append(row)
    for row in [*frames, *controls]:
        shot = row["shot"]
        require(shot["accepted"] and shot["sequenceAfter"] == shot["sequenceBefore"] + 1, "Rejected pulse")
        require((shot["recipient"], shot["damage"]) in ((None, 0), (row["aim"], 50)), "Unexpected recipient or damage")

    primary_rows = []
    for (direction, posture, offset), series in sorted(primary.items()):
        require([f["tick"] for f in series] == list(range(16)), "Missing primary tick")
        start_hit = series[0]["shot"]["recipient"]
        require(start_hit == (None if abs(offset) == 360 else series[0]["aim"]), "Starting edge control changed")
        primary_rows.append({
            "direction": direction, "posture": posture, "offsetMm": offset,
            "tickZeroToFifteen": shot_windows(series),
            "startX": series[0]["camera"]["x"], "lastX": round(series[-1]["camera"]["x"], 9),
        })
    control_rows = []
    for (direction, posture, action, offset), series in sorted(extra.items()):
        last = series[-1]
        row = {
            "direction": direction, "posture": posture, "action": action, "offsetMm": offset,
            "windows": shot_windows(series), "lastTick": last["tick"], "lastX": round(last["x"], 9),
        }
        if action == "return":
            require(abs(last["x"] - 7) < 1e-8 and last["walkSpeedMps"] < 1e-8, "Unsettled return")
        if action == "east-continue":
            require(last["wallContactSequence"] > 0 or last["nearestSeatM"] < .9, "Missing first contact")
            row["firstContact"] = "wall" if last["wallContactSequence"] else "occupied seat"
            row["nearestSeatAtContactM"] = round(last["nearestSeatM"], 6)
        control_rows.append(row)
    return {
        "previewShots": len(frames), "controlShots": len(controls),
        "allRecipients": dict(Counter(r["shot"]["recipient"] or "miss" for r in [*frames, *controls])),
        "windowsKey": "[inclusive first tick, inclusive last tick, actual damaged seat or null]",
        "primary": primary_rows, "controls": control_rows,
    }

def navigation_summary(tracks, returns):
    require(len(tracks) == 32 and len(returns["rails"]) == 68, "Incomplete navigation")
    reverse_walks = []
    for trip in returns["trips"]:
        route = next(r for r in trip["routes"] if r["reverse"] and "both outer rails" in r["name"])
        reverse_walks.append({"team": trip["team"], "crouched": trip["crouch"],
                              "ticks": route["ticks"], "metres": route["metres"]})
    legs = [{"team": bot["team"], "turns": len(bot["turns"]), "southeastToInterlock": bot["turns"][9]}
            for bot in returns["bots"]]
    require(len(legs) == 2 and all(b["southeastToInterlock"]["ticks"] == 494 for b in legs),
            "Signed southeast patrol changed")
    return {
        "completeDeckTracks": len(tracks), "allTickSamples": sum(map(len, tracks.values())),
        "trackSha256": fingerprint(tracks), "seventhSeatTrackSha256": {
            name: fingerprint(trace) for name, trace in tracks.items() if name.startswith(("a7-", "c7-"))},
        "railReturns": len(returns["rails"]), "railSha256": fingerprint(returns["rails"]),
        "signedTrips": len(returns["trips"]), "signedTripsSha256": fingerprint(returns["trips"]),
        "reverseWalks": reverse_walks, "patrols": legs, "patrolSha256": fingerprint(returns["bots"]),
        "openingRaces": 128, "racesSha256": fingerprint(returns["races"]),
    }

def compare_records(left, right):
    require(len(left) == len(right), "Sample coverage differs between releases")
    return sum(a != b for a, b in zip(left, right))

def seal(phase, publication, out):
    path = out / f"{phase}-frames.json"
    data, tracks, returns = load(path), load(out / f"{phase}-tracks.json"), load(out / f"{phase}-return.json")
    require(data["revision"] == returns["revision"], "Navigation and pulses used different maps")
    require(data["serverSha256"] == returns["serverSha256"] == digest((publication / "PrismYard.Server.dll").read_bytes()),
            "Loaded server does not match the publication")
    sealed = out / "sealed"
    sealed.mkdir(exist_ok=True)
    bundle = f"{phase}-switchyard-frames.json.gz"
    contents = path.read_bytes()
    (sealed / bundle).write_bytes(gzip.compress(contents, mtime=0))
    report = {
        "release": data["release"], "world": "Switchyard", "mapKey": "depot", "mapRevision": data["revision"],
        "serverSha256": data["serverSha256"], "publication": package_info(publication),
        "framesFile": bundle, "uncompressedSha256": digest(contents), "clock": data["clock"],
        "method": "Original occupied fifth seats. The shooter strafes east with normal released movement at 60 Hz. Each independent pulse recomputes aim to the stationary target. C5 uses positive offsets and A5 negative; 360 mm uses asin(offset/range), 378/432 use atan2(offset,range). Postures are shooter then aimed rival. Tick zero is the stationary start.",
        "scope": "First 16 ticks include full actor rosters. Native-only controls compare centre and inner aims, west departures, a physically braked return and continued east travel through first contact. The 32 deck paths and signed routes are independent of these room shots. This receipt cannot establish first rendered pixels or human recognition.",
        "damage": inspect_frames(data), "navigation": navigation_summary(tracks, returns),
    }
    if phase == "after":
        prior = load(out / "before-frames.json")
        base_tracks, base_routes = load(out / "before-tracks.json"), load(out / "before-return.json")
        require(tracks.keys() == base_tracks.keys(), "Deck track set changed")
        frames = data["frames"]
        diff = {
            "nativeAndRenderPreviewRows": compare_records(prior["frames"], frames),
            "compactControls": compare_records(prior["controls"], data["controls"]),
            "occupiedRecipientsOrDamage": sum((a["shot"]["recipient"], a["shot"]["damage"]) != (b["shot"]["recipient"], b["shot"]["damage"])
                                              for a,b in zip(prior["frames"] + prior["controls"], frames + data["controls"])),
            "completeDeckTracks": sum(base_tracks[k] != v for k, v in tracks.items()),
        }
        for key in ("rails", "trips", "bots"):
            diff[key] = compare_records(base_routes[key], returns[key])
        diff["raceRecordsDiffer"] = int(base_routes["races"] != returns["races"])
        report["baseline"] = {"release": prior["release"], "mapRevision": prior["revision"], "serverSha256": prior["serverSha256"]}
        report["differences"] = diff
    dest = sealed / f"{phase}-switchyard-step.json"
    dest.write_bytes((json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode())
    print(data["release"], data["revision"], len(data["frames"]), "preview and", len(data["controls"]), "control shots.")
    require(not any(report.get("differences", {}).values()), "The release differs from its baseline. See the report.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("release")
    parser.add_argument("--repo", type=Path, help="ARDA checkout containing game/qa/BotNavigationChecks")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    repo = args.repo.resolve() if args.repo else next(
        (p for p in (source, *source.parents) if (p / "game/qa/BotNavigationChecks/OpeningRaces.cs").is_file()), None)
    require(repo is not None, "Supply --repo when running outside the ARDA checkout")
    out, pub = args.output.resolve(), args.publication.resolve()
    require(out != pub and pub not in out.parents, "Output must be outside the publication")
    if args.phase == "after":
        require((out / "before-frames.json").is_file(), "Run before first, with the same output directory")
    out.mkdir(parents=True, exist_ok=True)
    phase = args.phase
    binary, raw = out / f"{phase}-bin", out / f"{phase}-raw.json"
    subprocess.run(["dotnet", "build", source / "Step.csproj", "-c", "Release", "--artifacts-path",
                    out / f"{phase}-compiler", "-o", binary, f"-p:GameDir={pub}",
                    f"-p:QaDir={repo / 'game/qa/BotNavigationChecks'}", "-v:q"], check=True)
    subprocess.run(["dotnet", binary / "BotNavigationChecks.dll", pub, raw, args.release,
                    out / f"{phase}-return.json", out / f"{phase}-tracks.json"], cwd=repo, check=True)
    subprocess.run(["node", source / "frame-clock.mjs", pub, raw, out / f"{phase}-frames.json"], check=True)
    seal(phase, pub, out)

if __name__ == "__main__":
    main()
