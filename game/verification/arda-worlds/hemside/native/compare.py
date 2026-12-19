"""Compare native CoilFoot fixture rows and check Foldline's historical westward render windows."""
import argparse
from collections import Counter
import gzip
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def sorted_digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def native(rows):
    for row in rows:
        for models in row["nativeByModel"].values():
            yield from models.values()


def windows(series, key):
    result = []
    for value, grouped in groupby(series, key):
        ticks = [row["tick"] for row in grouped]
        result.append([ticks[0], ticks[-1], value])
    return result


def traced_face(row, blocks):
    shot = row["shots"]["duel"]
    distance = shot["firstSolidM"]
    yaw, cam = shot["yaw"], row["camera"]
    px = cam["x"] + distance * math.sin(yaw)
    pz = cam["z"] + distance * math.cos(yaw)
    indices = [i for i, b in enumerate(blocks) if abs(px - b["x"]) <= b["w"] / 2 + 1e-8
               and abs(pz - b["z"]) <= b["d"] / 2 + 1e-8]
    return {"firstMissingTick": row["tick"], "sourceXM": cam["x"], "contactXZ": [px, pz],
            "firstSolidM": distance, "targetCylinderEntryM": shot["targetEntryM"],
            "matchedFrontlinesCoverIndices": indices, "matchedGeometry": [blocks[i] for i in indices]}


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("phase", choices=("before", "after"))
parser.add_argument("publication", type=Path)
args = parser.parse_args()
out = Path(__file__).resolve().parent
repo = next(p for p in out.parents if (p / "game/qa/CoilFoot/LockerStep.csproj").is_file())
foldline = repo / "game/verification/arda-worlds/foldline"
sealed = out / "sealed"
report = {}
new_count, lost, transfers = 0, 0, 0
unique_rows = {}
repeat_commands = 0
for section, frames_name, reference_path in (
    ("primary", "coil-frames.json.gz", foldline / "after-coil-frames.json.gz"),
    ("eastPair", "east-coil-frames.json.gz", foldline / "after-east-coil-frames.json.gz"),
    ("west380", "west380.json.gz", sealed / "foldline-west380.json.gz"),
):
    current = load(sealed / (args.phase + "-" + frames_name))
    earlier = load(reference_path)
    rows = current["frames"] + current["controls"]
    reference = earlier["frames"] + earlier["controls"]
    assert len(rows) == len(reference)
    compared = {
        "fullRows": sum(a != b for a, b in zip(rows, reference)),
        **{k: sum(a[k] != b[k] for a, b in zip(rows, reference))
           for k in ("camera", "actors", "renderActors", "nativeByModel")},
    }
    shots = list(native(rows))
    assert all(s["accepted"] for s in shots)
    for row in rows:
        key = (row["pose"], row["side"], row["tick"])
        if key in unique_rows:
            assert unique_rows[key] == row
            repeat_commands += sum(1 for _ in native([row]))
        else:
            unique_rows[key] = row
    old_shots = list(native(reference))
    for a, b in zip(old_shots, shots, strict=True):
        new_count += a["recipient"] is None and b["recipient"] is not None
        lost += a["recipient"] is not None and b["recipient"] is None
        transfers += a["recipient"] is not None and b["recipient"] is not None and a["recipient"] != b["recipient"]
    entry = {"movingRows": len(current["frames"]), "stationaryRows": len(current["controls"]),
             "acceptedCommands": len(shots), "actualRecipients": dict(Counter(s["recipient"] or "miss" for s in shots)),
             "differencesFromFoldline": compared, "curveAndCommandSha256": sorted_digest(rows)}
    if args.phase == "after":
        previous = load(sealed / ("before-" + frames_name))
        entry["fullRowDifferencesFromTwinfare"] = sum(a != b for a, b in zip(
            previous["frames"] + previous["controls"], rows, strict=True))
    report[section] = entry
    if section == "primary":
        first_west = {r["pose"]: r for r in current["frames"] if r["side"] == "west" and r["tick"] == 0}
        next_west = {r["pose"]: r for r in current["frames"] if r["side"] == "west" and r["tick"] == 1}
        entry["firstWestTickRecipientChangesAmong32Poses"] = [
            [pose, model, roster] for pose, row in first_west.items() for model, roster_map in row["nativeByModel"].items()
            for roster, shot in roster_map.items()
            if shot["recipient"] != next_west[pose]["nativeByModel"][model][roster]["recipient"]]
    if section == "west380":
        frames = current["frames"]
        outcome_windows = windows(frames, lambda r: r["shots"]["duel"]["recipient"])
        for model in frames[0]["nativeByModel"]:
            for roster in frames[0]["nativeByModel"][model]:
                assert outcome_windows == windows(frames, lambda r: r["nativeByModel"][model][roster]["recipient"])
        entry["windowsAllModelsAndRosters"] = outcome_windows
        entry["firstSolid"] = traced_face(next(r for r in frames if r["shots"]["duel"]["firstSolidM"] is not None),
                                           load(args.publication / "wwwroot/assets/frontlines.json")["tokyo"]["cover"])
        entry["terminalCameraX"] = frames[-1]["camera"]["x"]

historical = load(foldline / "coil-frames.json")
dropouts = {}
for mode, samples in historical["samples"]["after"].items():
    result = {}
    for key in samples:
        if "/west/" not in key or not key.endswith("/0"):
            continue
        stem = key[:-2]
        rgb = [historical["atlas"][samples[stem + "/" + str(t)]][4] for t in range(16)]
        if any(a > 0 and b == 0 for a, b in zip(rgb, rgb[1:])):
            result[stem] = rgb
    dropouts[mode] = result

primary = load(sealed / (args.phase + "-coil-foot.json"))
output = {"release": primary["release"], "world": "Coil Market", "revision": primary["revision"],
          "serverSha256": primary["serverSha256"], "publication": primary["publication"],
          "nativeComparison": report, "newlyDamaging": new_count, "damageLost": lost, "transfers": transfers,
          "acceptedCommandsIncludingOverlaps": sum(v["acceptedCommands"] for v in report.values()),
          "duplicateCommandsFromSameRecordedPositions": repeat_commands,
          "distinctConditionsAcrossAllThreeRuns": sum(1 for _ in native(unique_rows.values())),
          "foldlineHistoricalOnBodyRgbDropoutsWest": dropouts,
          "scope": "Primary includes all 31 signed locker headings plus the +410 control, both directions and 32 static controls. The two extended runs share their first 16 ticks with primary. West CC/99 replays +380 mm through tick 45 on each of three rosters and three uniform models. For ticks 0–15 Foldline references are published, and the extended west reference is independently replayed on the Foldline package. Historical rendered counts describe Foldline's archived 360-on and 800-off modes. Native tests do not establish visibility or player recognition."}
(sealed / f"{args.phase}-comparison.json").write_bytes((json.dumps(output, indent=2) + "\n").encode())
print(output["release"], [(k, v["acceptedCommands"], v["differencesFromFoldline"]["fullRows"]) for k,v in report.items()],
      report["west380"]["firstSolid"])
assert not any(v["differencesFromFoldline"]["fullRows"] or v.get("fullRowDifferencesFromTwinfare", 0) for v in report.values())
