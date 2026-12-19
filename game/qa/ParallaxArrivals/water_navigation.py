"""Check both Spindle Quay builds, retain the water-route summary and seed Coil Market."""
import argparse
import gzip
import json
from pathlib import Path
import shutil
import sys

from coil_seed import write as seed_coil
from run import certify, check, digest, read
from trim_navigation import QA, file_hash, room_summary, run


def capture(builds, output):
    sealed = output / "sealed"
    runner = output / "runner"
    checker = "BotNavigationChecks.dll"
    run("dotnet", "build", QA.parent / "BotNavigationChecks", "-c", "Release", "--artifacts-path",
        output / "check-artifacts", "-o", runner, "-v:q")
    for phase, label, pub in builds:
        run(sys.executable, "-B", QA / "run.py", phase, pub, output, label, "--world", "spindle")
        run("dotnet", output / f"bin-{phase}" / checker, "--spindle-water", pub, sealed / f"{phase}-spindle-water.json")
        run("dotnet", output / f"bin-{phase}" / checker, pub, output / "coil-data" / phase, label, "coil")
        shutil.copyfile(pub / "PrismYard.Server.dll", runner / "PrismYard.Server.dll")
        rooms = "before-spindle-rooms.json" if phase == "before" else "spindle-rooms.json"
        run("dotnet", runner / checker, "--spindle-encounters", pub, sealed / rooms)
    before, after = (build[2] for build in builds)
    run("dotnet", runner / checker, "--coil-return", after, sealed / "coil-return.json")
    for source, target in (("after-spindle-returns.json", "sight.json"), ("coil-return.json", "coil-sight.json")):
        key = read(sealed / source)["world"]
        run("dotnet", runner / checker, "--moving-sight", key, before, after, sealed / target)


def intersects(start, end, bounds):
    """Clip a 3D torso segment to the receiver box, including all faces."""
    near, far = 0.0, 1.0
    for axis, low, high in bounds:
        delta = end[axis] - start[axis]
        if delta == 0:
            if not low <= start[axis] <= high:
                return False
            continue
        a, b = sorted(((low - start[axis]) / delta, (high - start[axis]) / delta))
        near, far = max(near, a), min(far, b)
        if near > far:
            return False
    return True


def receiver(assets, world, tape, rows):
    layout = read(assets / "frontlines.json")[world]
    blocks = read(assets / "maps" / f"{world}.json")["blocks"] + layout["cover"]
    wall = blocks[84]
    check(tape["fields"] == ["x", "y", "z", "yawRad", "torsoY"], "torso track columns")
    bounds = [(0, wall["x"] - wall["w"] / 2, wall["x"] + wall["w"] / 2),
              (2, wall["z"] - wall["d"] / 2, wall["z"] + wall["d"] / 2), (4, 0, wall["h"])]
    gaps = {}
    totals = {}
    for held in (False, True):
        tested = blocked = 0
        for row in rows:
            c, a, mark = row["cyan"], row["amber"], row["cyanMark"]
            trial = row["stopped"] if held else row
            cyan = tape["tracks"][f"c{c}-{mark}"]
            amber = tape["tracks"][f"a{a}-{row['amberMark']}"]
            windows = trial["cyanToAmber"]
            breaks = [[end + 1, start - 1] for (_, end), (start, _) in zip(windows, windows[1:])]
            if not held:
                gaps[c, a, mark] = breaks
            else:
                check(gaps[c, a, mark] == breaks, "held interruptions")
            for tick in range(trial["first"], row["throughTick"] + 1):
                left = cyan[min(tick, row["cyanDeckTick"]) if held else tick]
                right = amber[min(tick, row["amberDeckTick"]) if held else tick]
                hit = intersects(left, right, bounds)
                clear = any(lo <= tick <= hi for lo, hi in windows)
                if clear == hit:
                    raise ValueError(f"Receiver mismatch at C{c}/A{a} mark {mark} tick {tick}")
                tested += 1
                blocked += hit
        totals["held" if held else "moving"] = dict(samples=tested, blocked=blocked, clear=tested - blocked)
    check(len(gaps) == 128 and sum(bool(v) for v in gaps.values()) == 106, "split assignments")
    check(sum(map(len, gaps.values())) == 108, "interruption count")
    changes = {f"C{c}/A{a}": dict(AB=v, BA=gaps[c, a, "B"]) for (c, a, mark), v in gaps.items()
               if mark == "A" and v != gaps[c, a, "B"]}
    check(set(changes) == {"C2/A4", "C2/A7"}, "mark-specific interruptions")
    return dict(block=84, geometry=wall, totals=totals, markChanges=changes,
                interruptions=sum(map(len, gaps.values())), shortestTicks=min(
                    hi - lo + 1 for intervals in gaps.values() for lo, hi in intervals))


def carriers(sealed, phase, state):
    water = read(sealed / f"{phase}-spindle-water.json")
    check(all(water[k] == state[k] for k in ("mapRevision", "serverSha256", "tickRate")), "carrier build")
    trips = water["results"]
    check(len(trips) == 16 and {(t["team"], t["slot"]) for t in trips}
          == {(team, n) for team in ("cyan", "amber") for n in range(1, 9)}, "carrier starts")
    order = ["Water point", "Twin sails", "Harbour receiver", "Dock carrier"]
    order += order[-2::-1] + ["Start"]
    for trip in trips:
        legs = trip["legs"]
        check([x["name"] for x in legs] == order and legs[0]["origin"] == legs[-1]["goal"] == trip["spawn"]
              and all(x["end"] == y["origin"] for x, y in zip(legs, legs[1:]))
              and all(x["plans"] == 1 and x["error"] <= .81 for x in legs), "unassisted water patrol")
    return dict(circuits=len(trips), onePlanLegs=sum(len(v["legs"]) for v in trips), order=order,
                ticks=[sum(k["ticks"] for k in t["legs"]) for t in trips],
                maxReturnErrorMetres=round(max(t["legs"][-1]["error"] for t in trips), 4),
                traceSha256=digest(trips))


def summarize(builds, output):
    sealed = output / "sealed"
    reports = []
    for phase, label, pub in builds:
        certify(pub, sealed, phase, label, "spindle")
        state = read(sealed / f"{phase}-spindle.json")
        visits = read(sealed / f"{phase}-spindle-returns.json")
        rows = read(sealed / f"{phase}-spindle-openings.json")["contacts"]
        tape = json.loads(gzip.decompress((sealed / f"{phase}-spindle-tracks.json.gz").read_bytes()))
        assets = pub / "wwwroot/assets"
        key = visits["world"]
        check(file_hash(assets / "maps" / f"{key}.json") == visits["mapSha256"], "map publication")
        check(len(visits["protections"]) == 2 and {t["crouch"] for t in visits["protections"]} == {False, True}
              and all({m["team"] for m in t["matrices"]} == {"cyan", "amber"}
                      and all(m["opposingSeatsPerStart"] == len(m["lines"]) == len(m["pulses"]) == 8
                              and not any(m["lines"] + m["pulses"]) for m in t["matrices"])
                      for t in visits["protections"]), "protected seats")
        proof = receiver(assets, key, tape, rows)
        route = carriers(sealed, phase, state)
        if phase == "before":
            baseline, original_route = proof, route
        check(proof == baseline and route == original_route, "receiver and water patrol comparison")
        revision, server = state["mapRevision"], state["serverSha256"]
        rooms = "before-spindle-rooms.json" if phase == "before" else "spindle-rooms.json"
        scene = assets / "worlds" / key
        reports.append(dict(release=label, revision=revision, serverSha256=server, mapSha256=visits["mapSha256"],
                            sceneSha256=file_hash(scene / "scene.js"),
                            rooms=room_summary(read(sealed / rooms), pub, revision, server)))
        if phase == "after":
            reports[-1]["tidemarkSha256"] = file_hash(scene / "tidemark.js")
    check(reports[0]["mapSha256"] == reports[1]["mapSha256"], "Spindle solids")
    check(reports[0]["sceneSha256"] != reports[1]["sceneSha256"], "Tidemark scene")
    sight = read(sealed / "sight.json")
    check(sight["key"] == key and sight["priorRevision"] == reports[0]["revision"]
          and sight["revision"] == reports[1]["revision"] and sight["serverSha256"] == reports[1]["serverSha256"]
          and sight["samples"] == 92160 and not any(sight[k] for k in (
              "screened", "exposed", "positionChanges", "relocatedSamples")), "moving sight")
    trips, starts = visits["trips"], visits["doorReturns"]
    cover = {}
    for trip in trips:
        for shot in trip["sight"]:
            if shot["name"] in ("Across the harbour receiver", "Across the marked water sacks"):
                check(0 < shot["hitMetres"] < shot["metres"], "cover intercept")
                cover.setdefault(shot["name"], []).append(shot["hitMetres"])
    check(len(cover) == 2 and all(len(samples) == 8 for samples in cover.values()), "cover checks both ways")
    focus = {}
    for case in state["windowEdges"]:
        if "post" not in case:
            continue
        check(case["post"] == case["heldPost"], "held focus samples")
        name = f"C{case['cyan']}/A{case['amber']}"
        mark = case["cyanMark"] + case["amberMark"]
        points = [[v["tick"], v["block"], v["side"], v["clearanceMm"]] for v in case["post"]]
        if name not in focus:
            focus[name] = dict(samples=points)
        check(points == focus[name]["samples"], "mark swap margins")
        focus[name][mark] = case["windows"]
    summary = dict(
        world="Spindle Quay", tickRate=60, builds=reports,
        method="Each trial starts at first sight and ends on second deck entry. The geometric check intersects "
               "the recorded torso segment with the receiver box on every tick. Intervals include both endpoints. "
               "Each build runs two Classic and two Gun Game rooms for 90 seconds each. Bot counts can vary.",
        waterPatrols=route, traces=state["fingerprints"], tracks=state["paths"], positions=state["samples"], assignments=len(rows),
        identicalFirstSightPairs=64, split=state["splitWindows"], windowCounts=state["windowCounts"],
        changedWhenHeld=len(state["changedWhenHeld"]), receiver=proof,
        c5a7Windows={row["cyanMark"] + row["amberMark"]: row["cyanToAmber"]
                       for row in rows if row["cyan"] == 5 and row["amber"] == 7},
        circuits=dict(trips=len(trips), routes=sum(len(t["routes"]) for t in trips),
                      coverHitMetres=cover, doorways=[v["id"] for v in starts[0]["doors"]],
                      levelBypasses=sum(x["bypass"] for bot in visits["bots"] for x in bot["turns"]),
                      crossings=sum(len(t["crossings"]) for t in trips), patrolLegs=state["patrolLegs"],
                      coverVisits=sum(len(t["visits"]) for t in trips), poses=len(starts),
                      protectedPairs=sum(len(m["lines"]) * m["opposingSeatsPerStart"]
                                         for s in visits["protections"] for m in s["matrices"]),
                      doors=sum(len(s["doors"]) for s in starts),
                      maxDoorReturnErrorMetres=max(v["returnError"] for s in starts for v in s["doors"])),
        movingSight={k: sight[k] for k in ("samples", "unchangedVisible", "screened", "exposed",
                                           "positionChanges", "relocatedSamples")},
        sampleFields=["tick", "block", "side", "horizontalClearanceMm"], focus=focus)
    seed_coil(output, builds[1][2])
    path = sealed / "water-navigation.json"
    path.write_bytes((json.dumps(summary, indent=2) + "\n").encode())
    print("PASS", path, summary["split"], "split openings and", proof["interruptions"], "interruptions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archlight", type=Path)
    parser.add_argument("tidemark", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--summarize", action="store_true", help="Reuse existing captures.")
    args = parser.parse_args()
    builds = [("before", "Archlight", args.archlight), ("after", "Tidemark", args.tidemark)]
    if not args.summarize:
        capture(builds, args.output)
    summarize(builds, args.output)
