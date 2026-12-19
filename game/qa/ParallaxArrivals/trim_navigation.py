"""Run the two Frostwheel publications from the checkout root and retain the trim audit."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

QA = Path("game/qa/ParallaxArrivals")
sys.path.insert(0, str(QA.resolve()))
from run import ARCHIVES, certify, check, check_rays, digest, horizontal_gap, line_x, read


def run(*args):
    subprocess.run(list(map(str, args)), check=True)


def capture(publications, output):
    sealed = output / "sealed"
    runner = output / "runner"
    checker = "BotNavigationChecks.dll"
    run("dotnet", "build", QA.parent / "BotNavigationChecks", "-c", "Release", "--artifacts-path",
        output / "check-artifacts", "-o", runner, "-v:q")
    for phase, name, pub in publications:
        run(sys.executable, "-B", QA / "run.py", phase, pub, output, name, "--world", "frostwheel")
        run("dotnet", output / f"bin-{phase}" / checker, "--frostwheel-lane", pub,
            sealed / "lane" / f"{phase}.json", "fixed")
        shutil.copyfile(pub / "PrismYard.Server.dll", runner / "PrismYard.Server.dll")
        rooms = "before-frostwheel-rooms.json" if phase == "before" else "frostwheel-rooms.json"
        run("dotnet", runner / checker, "--frostwheel-encounters", pub, sealed / rooms)
    world = read(sealed / "after-frostwheel-returns.json")["world"]
    run("dotnet", runner / checker, "--moving-sight", world, publications[0][2], publications[1][2],
        sealed / "sight.json")


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def room_summary(report, pub, revision, server):
    web = pub / "wwwroot"
    check(report["serverSha256"] == server and report["rendererSha256"] == file_hash(web / "world-renderer.js")
          and report["layoutSha256"] == file_hash(web / "assets/frontlines.json"), "room publication")
    rows = report["observations"]
    check(len(rows) == 4 and {(v["mode"], v["sample"]) for v in rows}
          == {(m, n) for m in ("classic", "gun-game") for n in (1, 2)}, "room set")
    for row in rows:
        check(row["MapRevision"] == revision and row["elapsedSeconds"] >= 90 and row["snapshots"] > 0
              and len(row["activity"]) == row["deviceUsers"] == 3 and row["botToBotImpacts"] > 0
              and all(p["observedMetres"] > 0 for p in row["activity"]), "bot activity")
    return [dict(mode=v["mode"], sample=v["sample"], seconds=v["elapsedSeconds"], states=v["snapshots"],
                 active=v["deviceUsers"], botImpacts=v["botToBotImpacts"],
                 hostImpacts=v["botToStationaryHostImpacts"],
                 shortestObservedMetres=min(p["observedMetres"] for p in v["activity"])) for v in rows]


def portal(contact, web):
    world = contact["world"]
    market = read(web / "assets/maps" / f"{world}.json")
    walls = market["blocks"]
    door = next(d for d in market["doors"] if d["id"] == "market-court")
    jamb = door["z"] - door["width"] / 2
    pair = next(v for v in contact["assignments"] if v["cyanMark"] == "B"
                and v["samples"][0]["cyan"]["seat"] == 7 and v["samples"][0]["amber"]["seat"] == 2)
    check(pair["cyanWindows"][0] == pair["amberWindows"][0] == [342, 381], "first east opening")
    rows = []
    for t in range(339, 382):
        frame = pair["samples"][t]
        gaps = [round(1000 * horizontal_gap(frame, walls[k], "east"), 4) for k in (27, 29)]
        check_rays(frame, t >= 342)
        check((min(gaps) > 0) == (t >= 342), "market corner")
        rows.append([t, *gaps, round(line_x(frame, jamb), 6)])
    return dict(cyan=7, amber=2, cyanMark="B", amberMark="A", first=342, last=381, jambZ=jamb,
                fields=["tick", "gap27Mm", "gap29Mm", "xAtSouthJambMetres"], rows=rows)


def summarize(publications, output):
    sealed = output / "sealed"
    archive = ARCHIVES / "spokeline"
    reference = read(archive / "after-frostwheel.json")
    control = read(archive / "lane/after.json")["trials"]
    reports = []
    for phase, label, pub in publications:
        # Validate raw traces even when this run only summarizes existing captures.
        certify(pub, sealed, phase, label, "frostwheel")
        state = read(sealed / f"{phase}-frostwheel.json")
        check(state["fingerprints"] == reference["fingerprints"], "archived routes, intervals and samples")
        revision, server = state["mapRevision"], state["serverSha256"]
        if phase == "before":
            check(revision == reference["mapRevision"], "Spokeline revision")
        lane = read(sealed / "lane" / f"{phase}.json")
        check(lane["serverSha256"] == server and lane["mapRevision"] == revision
              and lane["expectation"] == "fixed" and lane["blocked"] == lane["rescued"] == 0
              and len(lane["trials"]) == lane["controls"] == 16 and lane["trials"] == control, "lane exits")
        for trial in lane["trials"]:
            for key in ("approach", "exit", "southbound", "northbound"):
                leg = trial[key]
                check(leg["arrived"] and leg["plans"] == 1 and leg["emptyPlans"] == leg["anchorRetries"] == 0,
                      "unassisted bot legs")
        seats = read(sealed / f"{phase}-frostwheel-seats.json")
        visits = read(sealed / f"{phase}-frostwheel-returns.json")
        map_path = pub / "wwwroot/assets/maps" / (visits["world"] + ".json")
        check(file_hash(map_path) == visits["mapSha256"], "map file")
        check(all(m["opposingSeatsPerStart"] == len(m["lines"]) == len(m["pulses"]) == 8
                  and not any(m["lines"] + m["pulses"]) for stance in seats["protections"]
                  for m in stance["matrices"]), "screened starts")
        rooms = "before-frostwheel-rooms.json" if phase == "before" else "frostwheel-rooms.json"
        hall = pub / "wwwroot/assets/worlds" / visits["world"] / "market-hall.js"
        reports.append(dict(release=label, revision=revision, serverSha256=server, mapSha256=visits["mapSha256"],
                            marketHallSha256=file_hash(hall),
                            rooms=room_summary(read(sealed / rooms), pub, revision, server)))
        contact = read(sealed / f"{phase}-frostwheel-contact.json")
        proof = portal(contact, pub / "wwwroot")
        if phase == "before":
            baseline = proof
        check(proof == baseline, "south jamb measurements")
    check(reports[0]["mapSha256"] == reports[1]["mapSha256"], "unchanged map solids")
    check(reports[0]["marketHallSha256"] != reports[1]["marketHallSha256"], "new market trim")
    sight = read(sealed / "sight.json")
    check(sight["key"] == visits["world"] and sight["priorRevision"] == reports[0]["revision"] and sight["revision"] == reports[1]["revision"]
          and sight["serverSha256"] == reports[1]["serverSha256"] and sight["samples"] == 92160
          and not any(sight[k] for k in ("screened", "exposed", "positionChanges", "relocatedSamples")),
          "moving visibility")
    trips = visits["trips"]
    starts = seats["doorReturns"]
    summary = dict(
        world="Frostwheel", tickRate=60, builds=reports,
        method="Both builds match the archived native traces. Doorway gaps are horizontal distances at the "
               "two limiting wall edges. A clear torso ray and centred pulse can precede rendered visibility. "
               "Two 90-second rooms per mode on each build sample bot activity. Room counts vary between runs.",
        traces=state["fingerprints"], tracks=state["paths"], positions=state["samples"],
        assignments=len(read(sealed / "after-frostwheel-openings.json")["contacts"]),
        split=state["splitWindows"], changedWhenHeld=len(state["changedWhenHeld"]),
        eastLane=dict(exits=lane["controls"], blocked=lane["blocked"], retries=lane["rescued"],
                      singlePlanLegs=4 * len(control), trialsSha256=digest(control),
                      exitTicks=[t["exit"]["lastTick"] for t in control]),
        circuits=dict(trips=len(trips), routes=sum(len(t["routes"]) for t in trips),
                      crossings=sum(len(t["crossings"]) for t in trips), patrolLegs=state["patrolLegs"],
                      eastLaneWalks=len(seats["eastLane"]), poses=len(starts),
                      protectedPairs=sum(len(m["lines"]) * m["opposingSeatsPerStart"]
                                         for s in seats["protections"] for m in s["matrices"]),
                      doors=sum(len(s["doors"]) for s in starts),
                      shelters=sum(len(s["shelterReturns"]) for s in starts),
                      maxReturnErrorMetres=max(v["returnError"] for s in starts
                                              for section in ("doors", "shelterReturns") for v in s[section])),
        movingSight={k: sight[k] for k in ("samples", "unchangedVisible", "screened", "exposed",
                                           "positionChanges", "relocatedSamples")},
        seatWindows={f"C{v['cyan']}/A{v['amber']} {v['cyanMark']}{v['amberMark']}": v["windows"]
                     for v in state["windowEdges"] if "post" in v},
        portal=proof)
    path = sealed / "trim-navigation.json"
    path.write_bytes((json.dumps(summary, indent=2) + "\n").encode())
    print("PASS", path, summary["eastLane"]["exits"], "exits per publication")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spokeline", type=Path)
    parser.add_argument("archlight", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--summarize", action="store_true", help="Reuse existing captures.")
    args = parser.parse_args()
    builds = [("before", "Spokeline", args.spokeline), ("after", "Archlight", args.archlight)]
    if not args.summarize:
        capture(builds, args.output)
    summarize(builds, args.output)
