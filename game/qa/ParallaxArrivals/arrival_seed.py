"""Validate both native runs before publishing reference corner measurements."""
import gzip
import hashlib
import json
from pathlib import Path

from run import ARCHIVES, archived_trials, check, digest, read, surface_edge


def load(output, phase, reference, slug):
    stem = output / f"{slug}-data" / f"{phase}-{slug}"
    tracks = json.loads(gzip.decompress(Path(f"{stem}-tracks.json.gz").read_bytes()))
    openings, contact, parked, visits = [read(Path(f"{stem}-{name}.json"))
                                         for name in ("openings", "contact", "parked", "returns")]
    for record in (tracks, openings, contact, parked):
        check((record["release"], record["mapRevision"], record["tickRate"])
              == (reference["release"], visits["revision"], 60), f"{slug} publication or clock")
    check(all(v["serverSha256"] == reference["serverSha256"] for v in (tracks, openings, visits)),
          f"{slug} native assembly")
    check(len(tracks["tracks"]) == 32 and len(openings["contacts"]) == 128, f"{slug} trace counts")
    return openings, tracks, contact, parked, visits


def route(frames, row):
    ticks = set(range(0, len(frames), 60)) | {row["cyanDeckTick"], row["amberDeckTick"]}
    for start, end in row["cyanToAmber"]:
        ticks.update(t for t in (start - 1, start, start + 1, end, end + 1) if 0 <= t < len(frames))
    return [[t] + [round(frames[t][side][axis], 3) for side in ("cyan", "amber") for axis in "xyz"]
            for t in sorted(ticks)]


def write_seed(output, publication, *, slug, key, title, archive_folder, examples, expected_split, margins,
               include_crossing=False):
    sealed = output / "sealed"
    before, after = read(sealed / "comparison.json")["publications"]
    old = load(output, "before", before, slug)
    new = load(output, "after", after, slug)
    openings, replay, moving, held, visits = old
    sight = read(sealed / f"{slug}-sight.json")
    check(new[-1] == read(sealed / f"{slug}-return.json"), f"{slug} return comparison")
    check(sight["key"] == key and sight["samples"] == 92160
          and sight["revision"] == new[-1]["revision"] == sight["priorRevision"] == visits["revision"]
          and sight["serverSha256"] == after["serverSha256"]
          and not any(sight[k] for k in ("screened", "exposed", "positionChanges", "relocatedSamples")),
          f"{slug} sight comparison")
    assets = publication / "wwwroot/assets"
    map_path = assets / "maps" / f"{key}.json"
    layout = assets / "frontlines.json"
    for field, path in (("mapSha256", map_path), ("layoutSha256", layout)):
        if field in new[-1]:
            check(hashlib.sha256(path.read_bytes()).hexdigest() == new[-1][field], f"{slug} {field}")
    check(hashlib.sha256((publication / "PrismYard.Server.dll").read_bytes()).hexdigest()
          == after["serverSha256"], f"{slug} publication files")
    blocks = read(map_path)["blocks"] + read(layout)[key]["cover"]
    archive = read(ARCHIVES / archive_folder / "first-arrivals.json")["worlds"][title]["matrix"]
    rows = {(v["cyan"], v["amber"], v["cyanMark"]): v for v in openings["contacts"]}
    split = []
    for c in range(1, 9):
        for a in range(1, 9):
            for mark in "AB":
                row = rows[c, a, mark]
                check(row["first"] == archive[mark][c - 1][a - 1], f"{slug} first sight")
                for trial in (row, row["stopped"]):
                    check(trial["cyanToAmber"] == trial["amberToCyan"], f"{slug} reciprocal intervals")
            split.append((abs(rows[c, a, "A"]["first"] - rows[c, a, "B"]["first"]), c, a))
    check(max(split) == expected_split, f"{slug} largest timing shift")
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
          {(c, a, mark) for c, a in examples for mark in "AB"},
          f"{slug} example pairs and marks")
    summary = dict(assignments=len(rows), largestFirstSightSwapTicks=max(split)[0],
                   moreThanOneWindow=sum(len(row["cyanToAmber"]) > 1 for row in rows.values()),
                   oneTickOpening=sum(row["first"] == row["cyanToAmber"][0][1] for row in rows.values()),
                   changedWhenHeld=sum(row["cyanToAmber"] != row["stopped"]["cyanToAmber"] for row in rows.values()),
                   firstSightAfterFirstArrival=sum(row["first"] > min(row["cyanDeckTick"], row["amberDeckTick"])
                                                   for row in rows.values()))
    indices = sorted({edge["block"] for pair in pairs for edge in pair["corner"]})
    data = dict(world=title, tickRate=60, summary=summary,
                publications=[{"release": v["release"], "serverSha256": v["serverSha256"],
                               slug + "Revision": visits["revision"]} for v in (before, after)],
                method="Both runners move until second deck entry. In held trials the first entrant stops on "
                       "the first deck step. Sight requires a clear torso line and a centred pulse in both directions. "
                       "Intervals include both endpoints. These probes do not measure rendered silhouettes.",
                routeFields=["tick", "cyanX", "cyanY", "cyanZ", "amberX", "amberY", "amberZ"],
                routeUnits="Foot positions in metres at one-second intervals, entries and sight transitions.",
                blocks={i: blocks[i] for i in indices},
                cornerUnits="Horizontal millimetres, measured at the limiting north or south face. A positive "
                            "gap clears the specified side. The two trials use their own transition times.",
                fingerprints=fingerprints, pairs=pairs)
    if include_crossing:
        surfaces = read(layout)[key]["walkSurfaces"]
        check(len(surfaces) == 3 and replay["deck"] in surfaces, f"{slug} deck and ramps")
        data.update(surfaces=surfaces, crossingUnits="Vertical millimetres between the torso ray and the top "
                    "of the crossing. A positive gap clears the deck and ramps.")
    for phase in (old, new):
        for pair, frames, frozen in archived_trials(data, *phase[:4]):
            row = rows[pair["cyan"], pair["amber"], pair["cyanMark"]]
            stopped = margins(frozen, row, blocks, stopped=True)
            if phase is old:
                pair["heldCorner"] = stopped
            check(margins(frames, row, blocks) == pair["corner"] and pair["heldCorner"] == stopped,
                  f"{slug} signed margins")
            if include_crossing:
                for field, trial, windows in (("crossing", frames, pair["windows"]),
                                              ("heldCrossing", frozen, pair["heldWindows"])):
                    ticks = [t for (_, end), (start, _) in zip(windows, windows[1:])
                             for t in (end, end + 1, start - 1, start)]
                    edges = [surface_edge(trial[t], surfaces) for t in ticks]
                    if phase is old:
                        pair[field] = edges
                    check(pair[field] == edges, f"{slug} crossing edges")
    (sealed / f"{slug}-seed.json").write_bytes((json.dumps(data, indent=2) + "\n").encode())
    print("PASS", title, summary)
