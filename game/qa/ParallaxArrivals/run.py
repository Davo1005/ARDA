"""Compare standing deck entries with first sight at Parallax, Switchyard and Rime Ferry."""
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
    "rime": ("Rime Ferry", "bellcord/races.json", 8, ((7, 8), (7, 5), (3, 1))),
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


def rime_edges(focus, stopped):
    """Measure the plan-view clearance at the legacy channel's south-east corner."""
    marks = []
    for mode, traces in (("moving", focus), ("held", stopped)):
        for mark, frames in traces.items():
            check(all(frame[team]["grounded"] and not frame[team]["crouching"]
                      for frame in frames for team in ("cyan", "amber")), "standing channel poses")
            face, = frames[320]["cyanToAmber"]["centreHit"]["faces"]
            block = face["block"]
            check(face["index"] == 19 and block["h"] == 0.1, "legacy channel")
            south = block["z"] - block["d"] / 2
            east = block["x"] + block["w"] / 2
            for tick in (187, 320, 321, 322):
                frame = frames[tick]
                c, a = frame["cyan"], frame["amber"]
                fraction = (south - c["z"]) / (a["z"] - c["z"])
                gap = c["x"] + fraction * (a["x"] - c["x"]) - east
                height = c["torsoY"] + fraction * (a["torsoY"] - c["torsoY"])
                clear = gap > 0
                check(0 <= fraction <= 1 and height > block["h"], "channel height")
                for direction in ("cyanToAmber", "amberToCyan"):
                    ray = frame[direction]
                    check(ray["torsoSight"] == ray["pulseReaches"] == clear, "channel footprint")
                    if not clear:
                        for path in ("centreHit", "pulseHit"):
                            check(ray[path]["faces"] == [face], "different channel blocker")
                marks.append(dict(mode=mode, cyanMark=mark, tick=tick, clear=clear,
                                  clearanceMm=round(gap * 1000, 4), lineHeightM=round(height, 4)))
    return marks


def channel_effects(openings, probe, stopped):
    """Count only ticks lost to the channel, using the same native poses and clock."""
    def available(row):
        trial = row["stopped"] if stopped else row
        windows = trial["cyanToAmber"]
        check(windows == trial["amberToCyan"] and windows[0][0] == trial["first"], "channel windows")
        return {tick for lo, hi in windows for tick in range(lo, hi + 1)}

    delays, starts, extra, samples = [], set(), 0, 0
    for released, control in zip(openings["contacts"], probe["contacts"], strict=True):
        check(all(released[k] == control[k] for k in ("cyan", "amber", "cyanMark", "amberMark")),
              "channel pairing")
        official, diagnostic = available(released), available(control)
        check(0 not in official and official < diagnostic and max(diagnostic) <= released["throughTick"],
              "channel line availability")
        delays.append(min(official) - min(diagnostic))
        samples += released["throughTick"] + 1
        extra += len(diagnostic - official)
        if 0 in diagnostic:
            starts.add((released["cyan"], released["amber"], released["cyanMark"]))
    check((min(delays), max(delays), len(starts)) == (83, 322, 110), "channel effect on first contact")
    return dict(assignments=len(delays), pairedTicks=samples, blockedOnlyByChannel=extra,
                earlierByTicks=dict(min=min(delays), max=max(delays)),
                probeSpawnLines=len(starts), probeSpawnPairs=len({s[:2] for s in starts}))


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
    details = visits["district"] if world == "rime" else visits
    check(len(visits["trips"]) == 4 and len(details["bots"]) == 2, "circuits or patrols")
    if world == "rime":
        check(len(details["circuits"]) == 4 and len(details["seats"]) == 32, "district circuits and seats")
        check(len(visits["handRelease"]) == 4 and all(
            not v["wallContacts"] for v in visits["handRelease"]
        ), "hand release")
        check(all(len(v["doors"]) == 7 and not v["sightings"] and not v["hits"]
                  for v in details["seats"]), "screened starts and door returns")
        check(all(len(v["legs"]) == 38 for v in details["bots"]), "bank patrols")
        sections = ("trips", "handRelease", "district")
    elif world == "switchyard":
        check(len(visits["rails"]) == 68 and len(visits["safetyPanels"]) == 2, "rail protection")
        check(not visits["races"]["visibleStarts"] and all(
            leg["spawnContacts"] == 0 for leg in visits["races"]["legs"]
        ), "screened rail starts")
        sections = ("rails", "safetyPanels", "trips", "bots")
    else:
        check(len(visits["doorReturns"]) == 32, "door returns")
        check(len(visits["protections"]) == 2 and all(
            not any(m["lines"] + m["pulses"]) for v in visits["protections"] for m in v["matrices"]
        ), "screened starts")
        sections = ("doorReturns", "trips", "protections", "bots")
    if world == "parallax":
        stopped = {"B": parked["samples"]}
    else:
        stopped = {a["cyanMark"]: a["samples"] for a in parked["assignments"]}
        check(set(stopped) == {"A", "B"}, "both held marks")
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
    expected = {"parallax": (60, 469), "switchyard": (36, 404), "rime": (26, 134)}[world]
    check((sum(t > 0 for t in delays), max(delays)) == expected, "late sight distribution")
    fingerprints = dict(positions=digest(tracks), openings=digest(openings["contacts"]),
                        focus=digest(focus), stopped=digest(stopped if world != "parallax" else stopped["B"]),
                        visits=digest({k: visits[k] for k in sections}))
    legs = "legs" if world == "rime" else "turns"
    result = dict(release=label, mapRevision=revision, serverSha256=server, tickRate=60,
                  paths=len(tracks), samples=sum(map(len, tracks.values())),
                  arrivalFirsts=archive["summary"], beforeEntry=sum(t < 0 for t in delays),
                  atEntry=delays.count(0), afterEntry=sum(t > 0 for t in delays),
                  stoppedDelayTicks=dict(sorted(collections.Counter(effects).items())),
                  examples=examples, patrolLegs={v["team"]: len(v[legs]) for v in details["bots"]},
                  fingerprints=fingerprints)
    if world == "rime":
        probe = read(folder / (prefix + "-channel.json"))
        check(all(openings[k] == probe[k] for k in ("release", "mapRevision", "tickRate", "serverSha256")),
              "channel publication")
        result["channelProbe"] = dict(moving=channel_effects(openings, probe, False),
                                      held=channel_effects(openings, probe, True))
        fingerprints["channel"] = digest(probe["contacts"])
        result["windowEdges"] = rime_edges(focus, stopped)
        check(collections.Counter(effects) == {0: 106, 1: 16, 2: 2, 3: 4}, "held arrival distribution")
    elif world == "switchyard":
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
