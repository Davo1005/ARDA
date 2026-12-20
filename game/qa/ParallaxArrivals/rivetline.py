"""Validate the original Opal corner shots on both production assemblies."""
import gzip
import json
import math
from pathlib import Path

from run import check, digest, read
from trim_navigation import file_hash

REFERENCE = Path("game/verification/arda-worlds/kitewire/native/opal-edges.json")
COUNTS = {"23": 40, "25": 16, "26": 2, "27": 69, "28": 2, "30": 6}


def verify_edges(folder, phase, server, revision):
    feed = read(folder / f"{phase}-opal-edges.json")
    check(feed["mapRevision"] == revision and feed["serverSha256"] == server and
          feed["referenceSha256"] == file_hash(REFERENCE), "corner replay revision")
    paths = json.loads(gzip.decompress((folder / f"{phase}-opal-tracks.json.gz").read_bytes()))["tracks"]
    frames = {}
    for case in feed["assignments"]:
        first = case["samples"][0]
        c, a = [first[k]["seat"] for k in ("cyan", "amber")]
        name = f"C{c}/A{a} " + case["cyanMark"] + case["amberMark"]
        frames[name] = case["samples"]
        for tick, row in enumerate(case["samples"]):
            for team in ("cyan", "amber"):
                actor = row[team]
                path = paths[actor["id"] + "-" + case[team + "Mark"]]
                check(tick == row["tick"] and path[tick] == [actor[k] for k in ("x", "y", "z", "yaw", "torsoY")],
                      "signed edge positions")
    check(len(frames) == 70, "35 seat pairs on both marks")
    shots = {(s["name"], s["tick"]): s for s in feed["shots"]}
    reference = read(REFERENCE)["moving"]
    probes = {(key, t+dt) for key, t, _ in reference for dt in (-1, 0, 1)}
    check(probes == set(shots) and len(probes) == len(feed["shots"]), "each stop and both neighbors")
    for name, tick, ((block, start, end),) in reference:
        check(shots[name, tick]["blocker"] == block, "signed volume")
        frame = frames[name][tick]
        for side, point in (("cyanToAmber", start), ("amberToCyan", end)):
            hit = frame[side]["pulseHit"]
            check(hit and any(face["index"] == block for face in hit["faces"]) and
                  math.dist(point, [hit[k] for k in "xyz"]) < 1e-7, "native pulse entry")
    changed = []
    for (pair, tick), row in shots.items():
        frame = frames[pair][tick]
        for direction, target, key in (("cyanToAmber", "amber", "cyanRecipient"),
                                       ("amberToCyan", "cyan", "amberRecipient")):
            expected = frame[target]["id"] if frame[direction]["pulseReaches"] else None
            check(row["duel"][key] == expected, "edge duel")
            if row["occupied"][key] != expected:
                changed.append([pair, tick, direction, expected, row["occupied"][key]])
        check(row["duel"]["acceptedShots"] == row["occupied"]["acceptedShots"] == 2, "shot acceptance")
    guide = read(folder / f"{phase}-opal-story.json")
    bridge = [r for r in guide["shots"] if r["c"] == 6 and r["a"] == 7]
    check(len(bridge) == 6 and all(
        (r["occupied"]["cyanRecipient"], r["occupied"]["amberRecipient"]) ==
        (("a7", "c6") if r["tick"] == 389 else (None, None)) for r in bridge), "opening between 388 and 390")
    return dict(referenceSha256=feed["referenceSha256"], replaySha256=digest(feed["assignments"]),
                shotSha256=digest(feed["shots"]), traces=len(frames), accepted=len(shots)*4, controlFrames=len(shots),
                changedFromDuelFields=["marks", "tick", "direction", "duel", "occupied"], changedFromDuel=changed)


def coverage(before, after, destination):
    base = read(REFERENCE)
    check(before["posts"] == after["posts"] and before["station"] == after["station"], "post and station marks")
    survey = after["survey"]
    result = dict(
        fields=["pair with marks", "tick", "cover", "collision entry XYZ", "collision exit XYZ",
                "first light contact from Cyan", "first light contact from Amber"],
        contactFields=["projectedQuad", "insetMm", "x", "y", "z"],
        method="Each signed torso segment has no opaque surface on either build. Intersect both sides "
               "of the translucent survey quads inside its original cover. XYZ is in metres. "
               "Each offset runs along the segment from that team's physical entry point "
               "to its first light contact. These intersections do not establish screen visibility.")
    for name in ("moving", "held"):
        rows = before[name].pop("outer")
        check(rows == base[name] == after[name].pop("outer"), name + " unchanged static gaps")
        samples = survey[name].pop("samples")
        check(len(samples) == len(rows) == sum(COUNTS.values()), "original sample count")
        result[name] = []
        for origin, sample in zip(rows, samples, strict=True):
            pair, t, ((block, entry, exit),) = origin
            check(sample[:3] == [pair, t, block] and all(sample[3:]), "both directions meet the projected light")
            result[name].append([pair, t, block, entry, exit, *sample[3:]])
        for index, count in COUNTS.items():
            stats = survey[name]["counts"][index]
            check(stats["projected"] == stats["tested"] == count and stats["painted"] == 0, "matched block " + index)
    destination.write_bytes((json.dumps(result, separators=(",", ":")) + "\n").encode())
