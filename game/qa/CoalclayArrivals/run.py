"""Run Coalclay's native races and certify them against the published archives."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "verification/arda-worlds"
BUDGET = ("distanceS", "startS", "throttleS", "steeringS", "terrainS", "collisionS")


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def verify_race(tracks, race, xyz):
    archive = read(ARCHIVE / "signalcord/coalclay-races.json")["candidate"]["sectors"][0]
    for key in ("name", "summary", "sides", "legs"):
        check(race[key] == archive[key], "Signalcord race mismatch: " + key)
    historic = read(ARCHIVE / "rail/coalclay-turns.json")
    turns = {(r["team"], r["slot"], r["mark"]): r for r in historic["trips"]}
    bends = {(r["team"], r["slot"], r["mark"]): r["bendSteps"] for r in historic["steering"]}
    fields = tracks["fields"]
    measures = []
    bend_count = 0
    for path in tracks["paths"]:
        name = path["name"]
        samples = path["samples"]
        check(len(samples) == path["arrivalTick"] + 1 == len(xyz[name]), name + " sample count")
        check([s[1:4] for s in samples] == xyz[name], name + " native coordinate mismatch")
        rows = [dict(zip(fields, s, strict=True)) for s in samples]
        steps = rows[1:]
        key = path["team"], path["slot"], path["mark"]
        old = turns[key]
        check(old["ticks"] == path["arrivalTick"] and abs(old["metres"] - path["metresToDeck"]) <= .000501,
              name + " historic arrival mismatch")
        check(sum(r["turnDeg"] >= 15 for r in steps) == old["turnsAtLeast15Degrees"]
              and abs(math.fsum(r["turnDeg"] for r in steps) - old["totalDegrees"]) <= .050001
              and sum(r["stepM"] < .02 for r in steps) == old["slowTicks"]
              and sum(r["stepM"] < .000001 for r in steps) == old["stoppedTicks"]
              and sum(r["wallEvent"] for r in steps) == old["wallContacts"], name + " historic bends")
        for b in bends.get(key, []):
            tick = b["tick"]
            step, origin = rows[tick], rows[tick - 1]
            observed = (origin["x"], origin["z"], step["forward"], step["strafe"], step["stepM"],
                        step["targetDistanceM"], math.degrees(step["yawRad"]))
            recorded = [b[k] for k in ("x", "z", "forward", "strafe", "metres", "targetMetres", "yawDegrees")]
            check(all(abs(x - y) <= .00005001 for x, y in zip(observed, recorded))
                  and step["cursor"] == b["cursor"] and step["targetCell"] == b["cell"],
                  f"{name} bend sample {tick}")
            bend_count += 1
        check(all(r["grounded"] for r in steps) and path["plans"] == 1 and not any(r["replan"] for r in steps),
              name + " ground or plan change")
        check(path["maxFlatError"] == path["maxTerrainError"] == 0 and path["maxBudgetError"] < 1e-12,
              name + " controlled replay")
        length = path["metresToDeck"]
        chord = math.hypot(steps[-1]["x"] - rows[0]["x"], steps[-1]["z"] - rows[0]["z"])
        surfaces = Counter(r["surface"] for r in steps)
        check(set(surfaces) == {"west-ramp", "deck", "ground"} and surfaces["deck"] == 1, name + " surface")
        phases = Counter(r["phase"] for r in steps)
        measures.append(dict(name=name, team=key[0], seat=key[1], mark=key[2],
                             ticks=path["arrivalTick"], seconds=path["arrivalTick"] / tracks["tickRate"],
                             metres=length, chordMetres=chord, excessOverChordMetres=length-chord,
                             firstWestRampTick=next(r["tick"] for r in steps if r["surface"] == "west-ramp"),
                             surfaceTicks=surfaces, phaseTicks=phases,
                             phaseTicksBySurface={surface: Counter(r["phase"] for r in steps if r["surface"] == surface)
                                                  for surface in surfaces},
                             turns15=old["turnsAtLeast15Degrees"],
                             slowTicks=old["slowTicks"], contacts=old["wallContacts"], stoppedTicks=old["stoppedTicks"],
                             replans=sum(r["replan"] for r in steps), targetChanges=sum(r["targetChanged"] for r in steps),
                             budget={k: math.fsum(r[k] for r in steps) for k in BUDGET}))
    check(len(xyz) == len(measures) == len(turns) == 32, "incomplete signed routes")
    return measures, bend_count


def attribution(routes, speed):
    central = {}
    for team in ("cyan", "amber"):
        ranked = sorted((r for r in routes if r["team"] == team), key=lambda r: r["ticks"])
        pair = ranked[7:9]
        mean = lambda f: math.fsum(f(r) for r in pair) / len(pair)
        central[team] = dict(names=[r["name"] for r in pair], seconds=mean(lambda r: r["seconds"]),
                             ticks=mean(lambda r: r["ticks"]), metres=mean(lambda r: r["metres"]),
                             chordMetres=mean(lambda r: r["chordMetres"]),
                             excessOverChordMetres=mean(lambda r: r["excessOverChordMetres"]),
                             firstWestRampTick=mean(lambda r: r["firstWestRampTick"]),
                             ticksFromRampToDeck=mean(lambda r: r["ticks"] - r["firstWestRampTick"]),
                             budget={k: mean(lambda r: r["budget"][k]) for k in BUDGET})
    c, a = central.values()
    difference = {key: c[key] - a[key] for key in c if key not in ("names", "budget")}
    difference["budget"] = {k: c["budget"][k] - a["budget"][k] for k in BUDGET}
    check(abs(sum(difference["budget"].values()) - difference["seconds"]) < 1e-10, "median budget identity")
    return dict(orderedBy="actual arrival tick, ranks 8 and 9 of 16 per team",
                cleanSpeedMps=speed, medianRoutes=central, cyanMinusAmber=difference)


def compare_returns(current):
    old = read(ARCHIVE / "thaw/coalclay-return.json")
    keys = ("spawns", "edgeVisits", "trips", "workshopReturns", "seats", "bots")
    for k in keys:
        check(current[k] == old[k], f"Thaw physical replay: {k}")
    first = current["trips"][0]
    return dict(archive="thaw/coalclay-return.json", equalSections={k: len(current[k]) for k in keys},
                outposts=[v["name"] for v in first["outposts"]], doors=[v["id"] for v in first["doors"]],
                rooms=[v["id"] for v in first["rooms"]], patrolLegs={v["team"]: len(v["legs"]) for v in current["bots"]})


def ranks_and_firsts(routes):
    lookup = {(r["team"], r["seat"], r["mark"]): r for r in routes}
    results = {}
    for cm, am in (("A", "B"), ("B", "A")):
        actual, distance_only = Counter(), Counter()
        flips = 0
        for cs in range(1, 9):
            for amber in range(1, 9):
                c, a = lookup["cyan", cs, cm], lookup["amber", amber, am]
                compare = lambda gap: "cyan" if gap < -1e-10 else "amber" if gap > 1e-10 else "tie"
                winner, shortest = compare(c["ticks"] - a["ticks"]), compare(c["metres"] - a["metres"])
                actual[winner] += 1
                distance_only[shortest] += 1
                flips += winner != shortest
        results[cm] = {"first": actual, "shortestMeasuredPath": distance_only, "differentResult": flips}
    return results


def seal(out, phase):
    raw = lambda suffix: out / f"{phase}-{suffix}.json"
    tracks, race, physical = [read(raw(k)) for k in ("tracks", "races", "returns")]
    routes, bend_count = verify_race(tracks, race, read(raw("xyz")))
    signed = compare_returns(physical)
    sealed = out / "sealed"
    sealed.mkdir(exist_ok=True)
    chart = sealed / f"{phase}-arrival-tracks.json.gz"
    chart.write_bytes(gzip.compress(raw("tracks").read_bytes(), compresslevel=5, mtime=0))
    write(sealed / f"{phase}-arrival-returns.json", physical)
    result = {k: tracks[k] for k in ("release", "world", "mapRevision", "serverSha256", "geometrySha256", "tickRate", "walkSpeed")}
    result.update(chart=chart.name, chartSha256=sha256(chart.read_bytes()).hexdigest(),
                  rawTracksSha256=fingerprint(tracks["paths"]), exactXyzSha256=sha256(raw("xyz").read_bytes()).hexdigest(),
                  physicalSha256=fingerprint({k: physical[k] for k in signed["equalSections"]}),
                  officialRace=race, raceByCyanMark=ranks_and_firsts(routes),
                  attribution=attribution(routes, tracks["walkSpeed"]), routes=routes, physical=signed,
                  regression=dict(allIndependentXyzSamples=sum(len(p["samples"]) for p in tracks["paths"]),
                                  railHistoricWalks=32, railHistoricBendSamples=bend_count,
                                  maxFlatXzErrorMetres=max(p["maxFlatError"] for p in tracks["paths"]),
                                  maxTerrainXzErrorMetres=max(p["maxTerrainError"] for p in tracks["paths"]),
                                  maxTickBudgetErrorSeconds=max(p["maxBudgetError"] for p in tracks["paths"])),
                  limits="Signed deck-entry walks use the same navigation mesh and inputs. Flat and no-block controls "
                         "test direct effects on movement, not routes the planner could choose on a different map. "
                         "Chord lengths are geometric lower bounds. Team time medians use their own two middle arrivals.")
    write(sealed / f"{phase}-arrivals.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("label")
    parser.add_argument("--seal-existing", action="store_true", help="reuse native output in this directory")
    args = parser.parse_args()
    out, pub = args.output.resolve(), args.publication.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not args.seal_existing:
        binary = out / (args.phase + "-bin")
        subprocess.run(["dotnet", "build", str(HERE / "Arrivals.csproj"), "-c", "Release",
                        "--artifacts-path", str(out / (args.phase + "-compiler")), "-o", str(binary),
                        f"-p:GameDir={pub}", "-v:q"], check=True)
        subprocess.run(["dotnet", str(binary / "BotNavigationChecks.dll"), str(pub), str(out / args.phase), args.label],
                       check=True)
    native = read(out / f"{args.phase}-tracks.json")
    check(native["release"] == args.label and native["serverSha256"] == sha256((pub / "PrismYard.Server.dll").read_bytes()).hexdigest()
          and native["geometrySha256"] == sha256((pub / "wwwroot/assets/frontlines.json").read_bytes()).hexdigest(),
          "publication identity")
    report = seal(out, args.phase)
    sealed = out / "sealed"
    if args.phase == "after":
        prior = read(sealed / "before-arrivals.json")
        keys = ("rawTracksSha256", "exactXyzSha256", "physicalSha256", "raceByCyanMark", "attribution", "routes")
        check(all(prior[k] == report[k] for k in keys), "published replay changed")
        write(sealed / "comparison.json",
              dict(before={k: prior[k] for k in ("release", "mapRevision", "serverSha256")},
                   after={k: report[k] for k in ("release", "mapRevision", "serverSha256")},
                   equal=keys, **report["regression"], physical=report["physical"],
                   cyanMarks=report["raceByCyanMark"], timing=report["attribution"]))
    print(f"PASS {args.label}: 128 races, 32 deck walks, {report['regression']['allIndependentXyzSamples']} positions")


if __name__ == "__main__":
    main()
