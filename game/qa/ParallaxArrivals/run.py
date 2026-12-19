"""Compare standing deck entries with first sight at Parallax or Switchyard."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ARCHIVES = HERE.parents[1] / "verification/arda-worlds"
WORLDS = {
    "parallax": ("Parallax", "highbeam/dispatch-races.json", 4, ((7, 4), (8, 4), (8, 5))),
    "switchyard": ("Switchyard", "sunletter/relay-races.json", 2, ((7, 2), (8, 2), (2, 5))),
}


def read(path):
    return json.loads(path.read_bytes())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check(ok, context):
    if not ok:
        raise ValueError("Arrival replay failed: " + context)


def check_frames(frames, row, tracks, stopped):
    windows = row["stopped"] if stopped else row
    check(len(frames) == row["throughTick"] + 1, "focus duration")
    for tick, frame in enumerate(frames):
        check(frame["tick"] == tick, "sample sequence")
        for team in ("cyan", "amber"):
            name = team[0] + str(row[team]) + "-" + row[team + "Mark"]
            step = min(row[team + "DeckTick"], tick) if stopped else tick
            pose = frame[team]
            check([pose[key] for key in ("x", "y", "z", "yaw", "torsoY")] == tracks[name][step],
                  f"{name} pose at tick {tick}")
        for direction in ("cyanToAmber", "amberToCyan"):
            ray = frame[direction]
            exposed = any(lo <= tick <= hi for lo, hi in windows[direction])
            check(exposed == (ray["torsoSight"] and ray["pulseReaches"]),
                  f"{direction} at tick {tick}")


def switchyard_edges(frames, cover):
    """Measure the three boundaries crossed by the early sight window and its return."""
    panel = cover[7]
    barrier = cover[2]
    marks = []
    for tick in (120, 121, 173, 174, 510, 511, 513, 514, 515):
        frame = frames[tick]
        c, a = frame["cyan"], frame["amber"]
        dx = a["x"] - c["x"]
        dz = a["z"] - c["z"]
        if tick in (173, 174):
            edge = "cabinet top at east face"
            east = panel["x"] + panel["w"] / 2
            fraction = (east - c["x"]) / dx
            clearance = c["torsoY"] + fraction * (a["torsoY"] - c["torsoY"]) - panel["h"]
            z = c["z"] + fraction * dz
            check(abs(z - panel["z"]) <= panel["d"] / 2, "centre line outside cabinet face")
        else:
            block = barrier if tick < 173 else panel
            edge = "barrier west edge" if tick < 173 else "cabinet west edge"
            south = block["z"] - block["d"] / 2
            fraction = (south - c["z"]) / dz
            clearance = block["x"] - block["w"] / 2 - (c["x"] + fraction * dx)
        clear = frame["cyanToAmber"]["torsoSight"]
        check(0 <= fraction <= 1 and clear == (clearance > 0), f"wrong contact boundary at {tick}")
        marks.append(dict(tick=tick, edge=edge, clear=clear, clearanceMm=round(clearance * 1000, 4)))
    return marks


def certify(pub, folder, phase, label, world):
    title, archive_name, amber_focus, cases = WORLDS[world]
    prefix = phase + "-" + world
    openings = read(folder / (prefix + "-openings.json"))
    visits = read(folder / (prefix + "-returns.json"))
    contact = read(folder / (prefix + "-contact.json"))
    parked = read(folder / (prefix + "-parked.json"))
    replay = json.loads(gzip.decompress((folder / (prefix + "-tracks.json.gz")).read_bytes()))
    server = hashlib.sha256((pub / "PrismYard.Server.dll").read_bytes()).hexdigest()
    revision = visits["revision"]
    for packet in (openings, contact, parked, replay):
        check((packet["release"], packet["mapRevision"], packet["tickRate"]) == (label, revision, 60),
              "mixed publication or clock")
    check(all(x["serverSha256"] == server for x in (openings, visits, replay)), "server assembly")
    archive = next(v for v in read(ARCHIVES / archive_name)["candidate"]["sectors"] if v["name"] == title)
    check(all(openings["race"][key] == archive[key] for key in ("name", "summary", "legs", "sides")),
          "standing historical openings")
    tracks = replay["tracks"]
    check(len(tracks) == 32, "32 full movement tracks")
    check(len(visits["trips"]) == 4 and len(visits["bots"]) == 2, "circuits or patrols")
    if world == "switchyard":
        check(len(visits["rails"]) == 68 and len(visits["safetyPanels"]) == 2, "rail protection")
        check(not visits["races"]["visibleStarts"] and all(
            leg["spawnContacts"] == 0 for leg in visits["races"]["legs"]
        ), "screened rail starts")
        sections = ("rails", "safetyPanels", "trips", "bots")
        stopped = {a["cyanMark"]: a["samples"] for a in parked["assignments"]}
        check(set(stopped) == {"A", "B"}, "both held marks")
    else:
        check(len(visits["doorReturns"]) == 32, "door returns")
        check(len(visits["protections"]) == 2 and all(
            not any(m["lines"] + m["pulses"]) for v in visits["protections"] for m in v["matrices"]
        ), "screened starts")
        sections = ("doorReturns", "trips", "protections", "bots")
        stopped = {"B": parked["samples"]}
    check(len(contact["assignments"]) == 2, "both focus assignments")
    focus = {a["cyanMark"]: a["samples"] for a in contact["assignments"]}
    check(set(focus) == {"A", "B"}, "focus marks")
    delays = []
    effects = []
    keys = set()
    examples = []
    for row in openings["contacts"]:
        cyan, amber = row["cyan"], row["amber"]
        mark = row["cyanMark"]
        other = "B" if mark == "A" else "A"
        check(row["amberMark"] == other, "opposing marks")
        keys.add((cyan, amber, mark))
        matrix = next(leg for leg in archive["legs"] if leg["cyanMark"] == mark)
        first = row["first"]
        check(first == matrix["contactTicksByStartingSeat"][cyan - 1][amber - 1], "signed sight")
        for side, n, letter in ((0, cyan, mark), (1, amber, other)):
            seat = archive["sides"][side]["seats"][n - 1]
            check(row[("cyan", "amber")[side] + "DeckTick"] == seat["mark" + letter + "DeckTicks"],
                  "signed entry")
        leader, finish = sorted((row["cyanDeckTick"], row["amberDeckTick"]))
        check(row["throughTick"] == finish, "stop at second arrival")
        for key in ("c" + str(cyan) + "-" + mark, "a" + str(amber) + "-" + other):
            check(len(tracks[key]) > finish, "post-entry sample missing")
        for trial in (row, row["stopped"]):
            entries = trial["cyanToAmber"]
            check(entries and entries[0][0] == trial["first"] and entries == trial["amberToCyan"],
                  "reciprocal window")
            last = -2
            for lo, hi in entries:
                check(last + 1 < lo <= hi <= finish, "window endpoint")
                last = hi
        if (cyan, amber) == (7, amber_focus):
            check_frames(focus[mark], row, tracks, False)
            if mark in stopped:
                check_frames(stopped[mark], row, tracks, True)
        delta = first - leader
        shift = row["stopped"]["first"] - first
        delays.append(delta)
        effects.append(shift)
        if (cyan, amber) in cases:
            examples.append(dict(cyan=cyan, amber=amber, cyanMark=mark, firstEntry=leader,
                                 firstSight=first, stoppedSight=first + shift, delayTicks=delta))
    check(len(keys) == len(delays) == 128, "128 unique pairings")
    expected = (36, 404) if world == "switchyard" else (60, 469)
    check((sum(t > 0 for t in delays), max(delays)) == expected, "late sight distribution")
    fingerprints = dict(positions=digest(tracks), openings=digest(openings["contacts"]),
                        focus=digest(focus), stopped=digest(stopped if world == "switchyard" else stopped["B"]),
                        visits=digest({k: visits[k] for k in sections}))
    result = dict(release=label, mapRevision=revision, serverSha256=server, tickRate=60,
                  paths=len(tracks), samples=sum(map(len, tracks.values())),
                  arrivalFirsts=archive["summary"], beforeEntry=sum(t < 0 for t in delays),
                  atEntry=delays.count(0), afterEntry=sum(t > 0 for t in delays),
                  stoppedDelayTicks=dict(sorted(collections.Counter(effects).items())),
                  examples=examples, patrolLegs={v["team"]: len(v["turns"]) for v in visits["bots"]},
                  fingerprints=fingerprints)
    if world == "switchyard":
        cover = read(pub / "wwwroot/assets/frontlines.json")["depot"]["cover"]
        result["windowEdges"] = switchyard_edges(focus["B"], cover)
        check(max(effects) == 394 and effects.count(0) == 106, "held arrival distribution")
    (folder / (prefix + ".json")).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if phase == "after":
        before = read(folder / ("before-" + world + ".json"))
        check(before["fingerprints"] == fingerprints, "changed native traces, exposure, rays or routes")
        report = dict(publications=[{k: r[k] for k in ("release", "mapRevision", "serverSha256")}
                                    for r in (before, result)],
                      **{k: v for k, v in result.items() if k not in ("release", "mapRevision", "serverSha256")})
        (folder / "comparison.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("PASS", label, result["samples"], "samples, 128 pairs, two controls, four circuits")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("name")
    parser.add_argument("--world", choices=WORLDS, default="parallax")
    parser.add_argument("--seal-existing", action="store_true")
    args = parser.parse_args()
    pub, out = args.publication.resolve(), args.output.resolve()
    folder = out / "sealed"
    folder.mkdir(exist_ok=True, parents=True)
    if not args.seal_existing:
        binary = out / ("bin-" + args.phase)
        subprocess.run(["dotnet", "build", str(HERE / "Parallax.csproj"), "-c", "Release",
                        "--artifacts-path", str(out / ("compiler-" + args.phase)), "-o", str(binary),
                        f"-p:GameDir={pub}", "-v:q"], check=True)
        subprocess.run(["dotnet", str(binary / "BotNavigationChecks.dll"), str(pub),
                        str(folder / args.phase), args.name, args.world], check=True)
    certify(pub, folder, args.phase, args.name, args.world)


if __name__ == "__main__":
    main()
