"""Record Salt Archive corner measurements from two full native arrival runs."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from run import ARCHIVES, archived_trials, check, digest, horizontal_edge, read


def load(output, phase, reference):
    stem = output / "salt-data" / (phase + "-salt")
    tracks = json.loads(gzip.decompress(Path(f"{stem}-tracks.json.gz").read_bytes()))
    openings, contact, parked, visits = [read(Path(f"{stem}-{name}.json"))
                                         for name in ("openings", "contact", "parked", "returns")]
    for record in (tracks, openings, contact, parked):
        check((record["release"], record["mapRevision"], record["tickRate"])
              == (reference["release"], visits["revision"], 60), "Salt publication or clock")
    check(all(v["serverSha256"] == reference["serverSha256"] for v in (tracks, openings, visits)),
          "Salt native assembly")
    check(len(tracks["tracks"]) == 32 and len(openings["contacts"]) == 128, "Salt trace counts")
    return openings, tracks, contact, parked, visits


def route(frames, row):
    ticks = set(range(0, len(frames), 60)) | {row["cyanDeckTick"], row["amberDeckTick"]}
    for start, end in row["cyanToAmber"]:
        ticks.update(t for t in (start - 1, start, start + 1, end, end + 1) if 0 <= t < len(frames))
    return [[t] + [round(frames[t][side][axis], 3) for side in ("cyan", "amber") for axis in "xyz"]
            for t in sorted(ticks)]


def margins(frames, row, blocks, stopped=False):
    windows = (row["stopped"] if stopped else row)["cyanToAmber"]
    if row["cyan"] == 4:
        edges = [(19, "east"), (14, "west"), (18, "east")]
    elif row["amber"] == 2:
        edges = [(20, "east"), (14, "west"), (18, "east")]
    elif row["cyan"] == 5 and row["cyanMark"] == "A":
        edges = [(14, "east"), (18, "west"), (18, "east")]
    else:
        edges = [(15 if row["cyan"] == 6 else 18, "east")]
    times = [windows[0][0]]
    if len(edges) == 3:
        times.extend((windows[0][1] + 1, windows[1][0]))
    measured = [horizontal_edge(frames[t], blocks[i], i, side)
                for (i, side), tick in zip(edges, times, strict=True) for t in (tick - 1, tick)]
    if (row["cyan"], row["amber"]) == (5, 2):
        # Just before this opening, distinct objects stop the rays from opposite ends.
        measured[2:2] = [horizontal_edge(frames[t], blocks[19], 19, "east", "amberToCyan")
                         for t in (times[0] - 1, times[0])]
    return measured


def write(output, publication):
    sealed = output / "sealed"
    before, after = read(sealed / "comparison.json")["publications"]
    old = load(output, "before", before)
    new = load(output, "after", after)
    openings, replay, moving, held, visits = old
    sight = read(sealed / "salt-sight.json")
    check(new[-1] == read(sealed / "salt-return.json"), "Salt return comparison")
    check(sight["key"] == "salt-archive" and sight["samples"] == 92160
          and sight["revision"] == new[-1]["revision"] == sight["priorRevision"] == visits["revision"]
          and sight["serverSha256"] == after["serverSha256"]
          and not any(sight[k] for k in ("screened", "exposed", "positionChanges", "relocatedSamples")),
          "Salt sight comparison")
    assets = publication / "wwwroot/assets"
    map_path = assets / "maps/salt-archive.json"
    check(hashlib.sha256(map_path.read_bytes()).hexdigest() == new[-1]["mapSha256"]
          and hashlib.sha256((publication / "PrismYard.Server.dll").read_bytes()).hexdigest()
          == after["serverSha256"], "Salt publication files")
    blocks = read(map_path)["blocks"] + read(assets / "frontlines.json")["salt-archive"]["cover"]
    archive = read(ARCHIVES / "wildleaf/first-arrivals.json")["worlds"]["Salt Archive"]["matrix"]
    rows = {(v["cyan"], v["amber"], v["cyanMark"]): v for v in openings["contacts"]}
    split = []
    for c in range(1, 9):
        for a in range(1, 9):
            for mark in "AB":
                row = rows[c, a, mark]
                check(row["first"] == archive[mark][c - 1][a - 1], "Salt first sight")
                for trial in (row, row["stopped"]):
                    check(trial["cyanToAmber"] == trial["amberToCyan"], "Salt reciprocal intervals")
            split.append((abs(rows[c, a, "A"]["first"] - rows[c, a, "B"]["first"]), c, a))
    check(max(split) == (177, 5, 3), "Salt largest timing shift")
    fingerprints = dict(tracks=digest(replay["tracks"]), contacts=digest(openings["contacts"]),
                        movingDetail=digest(moving["assignments"]), heldDetail=digest(held["assignments"]))
    pairs = []
    for test in moving["assignments"]:
        frames = test["samples"]
        start = frames[0]
        row = rows[start["cyan"]["seat"], start["amber"]["seat"], test["cyanMark"]]
        pair = {key: row[key] for key in ("cyan", "amber", "cyanMark", "amberMark", "cyanDeckTick", "amberDeckTick")}
        pair.update(windows=row["cyanToAmber"], heldWindows=row["stopped"]["cyanToAmber"],
                    route=route(frames, row), corner=margins(frames, row, blocks))
        pairs.append(pair)
    check({(p["cyan"], p["amber"], p["cyanMark"]) for p in pairs} ==
          {(c, a, mark) for c, a in ((5, 3), (5, 2), (7, 3), (4, 2), (6, 3)) for mark in "AB"},
          "Salt example pairs and marks")
    summary = dict(assignments=len(rows), largestFirstSightSwapTicks=max(split)[0],
                   moreThanOneWindow=sum(len(row["cyanToAmber"]) > 1 for row in rows.values()),
                   oneTickOpening=sum(row["first"] == row["cyanToAmber"][0][1] for row in rows.values()),
                   changedWhenHeld=sum(row["cyanToAmber"] != row["stopped"]["cyanToAmber"] for row in rows.values()),
                   firstSightAfterFirstArrival=sum(row["first"] > min(row["cyanDeckTick"], row["amberDeckTick"])
                                                   for row in rows.values()))
    data = dict(world="Salt Archive", tickRate=60, summary=summary,
                publications=[dict(release=v["release"], serverSha256=v["serverSha256"],
                                   saltRevision=visits["revision"]) for v in (before, after)],
                method="Both runners move until second deck entry. In held trials the first entrant stops on "
                       "the first deck step. Sight requires a clear torso line and a centred pulse in both directions. "
                       "Intervals include both endpoints. These probes do not measure rendered silhouettes.",
                routeFields=["tick", "cyanX", "cyanY", "cyanZ", "amberX", "amberY", "amberZ"],
                routeUnits="Foot positions in metres at one-second intervals, entries and sight transitions.",
                blocks={i: blocks[i] for i in (14, 15, 18, 19, 20)},
                cornerUnits="Horizontal millimetres, measured at the limiting north or south face. A positive "
                            "gap clears the specified side. The two trials use their own transition times.",
                fingerprints=fingerprints, pairs=pairs)
    for phase in (old, new):
        for pair, frames, frozen in archived_trials(data, *phase[:4]):
            row = rows[pair["cyan"], pair["amber"], pair["cyanMark"]]
            stopped = margins(frozen, row, blocks, stopped=True)
            if phase is old:
                pair["heldCorner"] = stopped
            check(margins(frames, row, blocks) == pair["corner"] and pair["heldCorner"] == stopped,
                  "Salt signed margins")
    (sealed / "salt-seed.json").write_bytes((json.dumps(data, indent=2) + "\n").encode())
    print("PASS Salt Archive", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
