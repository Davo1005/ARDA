"""Compare standing deck entries with first sight at Parallax."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "verification/arda-worlds/highbeam/dispatch-races.json"


def read(path):
    return json.loads(path.read_bytes())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check(ok, context):
    if not ok:
        raise ValueError("Parallax replay failed: " + context)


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


def certify(pub, folder, phase, label):
    prefix = phase + "-parallax"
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
    archive = next(v for v in read(ARCHIVE)["candidate"]["sectors"] if v["name"] == "Parallax")
    check(all(openings["race"][key] == archive[key] for key in ("name", "summary", "legs", "sides")),
          "standing historical openings")
    tracks = replay["tracks"]
    check(len(tracks) == 32, "32 full movement tracks")
    check(len(visits["doorReturns"]) == 32 and len(visits["trips"]) == 4 and len(visits["bots"]) == 2,
          "doors, circuits, or patrols")
    check(len(visits["protections"]) == 2 and all(
        not any(m["lines"] + m["pulses"]) for v in visits["protections"] for m in v["matrices"]
    ), "screened starts")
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
        if (cyan, amber) == (7, 4):
            check_frames(focus[mark], row, tracks, False)
            if mark == "B":
                check_frames(parked["samples"], row, tracks, True)
        delta = first - leader
        shift = row["stopped"]["first"] - first
        delays.append(delta)
        effects.append(shift)
        if (cyan, amber) in ((7, 4), (8, 4), (8, 5)):
            examples.append(dict(cyan=cyan, amber=amber, cyanMark=mark, firstEntry=leader,
                                 firstSight=first, stoppedSight=first + shift, delayTicks=delta))
    check(len(keys) == len(delays) == 128, "128 unique pairings")
    check(sum(t > 0 for t in delays) == 60 and max(delays) == 469, "late sight distribution")
    fingerprints = dict(positions=digest(tracks), openings=digest(openings["contacts"]),
                        focus=digest(focus), stopped=digest(parked["samples"]),
                        visits=digest({k: visits[k] for k in ("doorReturns", "trips", "protections", "bots")}))
    result = dict(release=label, mapRevision=revision, serverSha256=server, tickRate=60,
                  paths=len(tracks), samples=sum(map(len, tracks.values())),
                  arrivalFirsts=archive["summary"], beforeEntry=sum(t < 0 for t in delays),
                  atEntry=delays.count(0), afterEntry=sum(t > 0 for t in delays),
                  stoppedDelayTicks=dict(sorted(collections.Counter(effects).items())),
                  examples=examples, patrolLegs={v["team"]: len(v["turns"]) for v in visits["bots"]},
                  fingerprints=fingerprints)
    (folder / (prefix + ".json")).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if phase == "after":
        before = read(folder / "before-parallax.json")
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
                        str(folder / args.phase), args.name], check=True)
    certify(pub, folder, args.phase, args.name)


if __name__ == "__main__":
    main()
