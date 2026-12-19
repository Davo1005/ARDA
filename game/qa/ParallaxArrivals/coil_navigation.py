"""Replay both Coil Market publications and summarize the courier route from the checkout root."""
import argparse
from collections import Counter
import gzip
import json
import math
from pathlib import Path
import shutil

from coil_seed import margins
from run import ARCHIVES, archived_trials, check, digest, horizontal_edge, read
from trim_navigation import QA, file_hash, room_summary, run
from water_navigation import intersects

REFERENCE = ARCHIVES / "tidemark"
TEAMS = ("cyan", "amber")


def capture(builds, output):
    sealed = output / "sealed"
    runner = output / "runner"
    name = "BotNavigationChecks.dll"
    run("dotnet", "build", QA.parent / "BotNavigationChecks", "-c", "Release",
        "--artifacts-path", output / "check-artifacts", "-o", runner, "-v:q")
    for phase, label, pub in builds:
        binary = output / ("bin-" + phase)
        run("dotnet", "build", QA / "Parallax.csproj", "-c", "Release", "--artifacts-path",
            output / ("compiler-" + phase), "-o", binary, f"-p:GameDir={pub.resolve()}", "-v:q")
        run("dotnet", binary / name, pub, sealed / phase, label, "coil")
        run("dotnet", binary / name, "--coil-walk", pub, sealed / f"{phase}-coil-walk.json")
        run("dotnet", binary / name, "--coil-couriers", pub, sealed / f"{phase}-coil", label)
        shutil.copyfile(pub / "PrismYard.Server.dll", runner / "PrismYard.Server.dll")
        rooms = "before-coil-rooms.json" if phase == "before" else "coil-rooms.json"
        run("dotnet", runner / name, "--coil-encounters", pub, sealed / rooms)
    key = read(sealed / "after-coil-returns.json")["world"]
    run("dotnet", runner / name, "--moving-sight", key, builds[0][2], builds[1][2], sealed / "sight.json")


def sweep(rows, tracks, blocks, first_cover, held):
    """Clip every post-contact torso segment to all added cover, including the thin locker feet."""
    boxes = {}
    for i, b in enumerate(blocks[first_cover:], first_cover):
        boxes[i] = [(0, b["x"] - b["w"] / 2, b["x"] + b["w"] / 2),
                    (2, b["z"] - b["d"] / 2, b["z"] + b["d"] / 2), (4, 0, b["h"])]
    counts = Counter()
    windows = Counter()
    for row in rows:
        c = tracks[f"c{row['cyan']}-{row['cyanMark']}"]
        a = tracks[f"a{row['amber']}-{row['amberMark']}"]
        trial = row["stopped"] if held else row
        check(trial["cyanToAmber"] == trial["amberToCyan"], "both directions")
        windows[len(trial["cyanToAmber"])] += 1
        for tick in range(trial["first"], row["throughTick"] + 1):
            ct = min(tick, row["cyanDeckTick"]) if held else tick
            at = min(tick, row["amberDeckTick"]) if held else tick
            hits = [str(i) for i, box in boxes.items() if intersects(c[ct], a[at], box)]
            clear = any(lo <= tick <= hi for lo, hi in trial["cyanToAmber"])
            check(clear == (not hits), f"cover at C{row['cyan']}/A{row['amber']} tick {tick}")
            counts["+".join(hits) or "clear"] += 1
    return dict(samples=sum(counts.values()), byCover=dict(sorted(counts.items())), windows=dict(sorted(windows.items())))


def trace(pair, moving, held, blocks):
    samples = []
    for lo, hi, index, side in ((35, 39, 107, "west"), (118, 121, 109, "east"), (234, 237, 109, "west"),
                                (245, 248, 109, "west"), (254, 262, 109, "west"), (301, 306, 109, "west"),
                                (337, 342, 109, "west"), (369, 373, 109, "west")):
        for tick in range(lo, hi + 1):
            gaps = [horizontal_edge(trial[tick], blocks[index], index, side)["clearanceMm"]
                    for trial in (moving, held)]
            samples.append([tick, index, side, *gaps])
    check(moving[36:38] == held[36:38], "locker contact before first arrival")
    c, a = [moving[36][side]["pulseHit"] for side in ("cyanToAmber", "amberToCyan")]
    check([f["index"] for f in a["faces"]] == [107, 112] and blocks[112]["h"] < a["y"] < blocks[107]["h"],
          "locker foot below pulse")
    cx, ax = ([p[k] for k in "xyz"] for p in (c, a))
    corner = dict(tick=36, block=107, cyanEntryXYZ=cx, amberEntryXYZ=ax, footTopMetres=blocks[112]["h"],
                  throughBlockMm=round(1000 * math.dist(cx, ax), 4))
    return dict(cyanDeckTick=pair["cyanDeckTick"], amberDeckTick=pair["amberDeckTick"],
                moving=pair["windows"], held=pair["heldWindows"], samples=samples, lockerCorner=corner)


def approaches(seats, paths, bots, visits, doors):
    starts = {(team, i, stance) for team in TEAMS for i in range(1, 9) for stance in (False, True)}
    trips = seats["doorReturns"]
    check(len(trips) == len(paths) == len(starts)
          and {(r["team"], r["slot"], r["crouch"]) for r in trips} == starts
          and {(r["team"], r["seat"], r["crouch"]) for r in paths} == starts, "every seat and stance")
    guards = seats["protections"]
    check(len(guards) == 2 and {s["crouch"] for s in guards} == {False, True}
          and all({m["team"] for m in s["matrices"]} == set(TEAMS) for s in guards)
          and all(m["opposingSeatsPerStart"] == len(m["lines"]) == len(m["pulses"]) == 8
                  and not any(m["lines"] + m["pulses"]) for s in guards for m in s["matrices"]), "protected starts")
    ids = [d["id"] for d in doors]
    check(all([d["id"] for d in r["doors"]] == ids and len(r["shelterReturns"]) == 3 for r in trips), "door returns")
    check(len(bots) == 16 and {(r["team"], r["slot"]) for r in bots} == {(t, i) for t, i, _ in starts},
          "courier starts")
    order = ["Sealed letter", "Courier lockers", "Dispatch gate", "Parcel hold", "Sorting gantry"]
    order += order[-2::-1] + ["Start"]
    for bot in bots:
        legs = bot["legs"]
        check([v["name"] for v in legs] == order and legs[0]["origin"] == legs[-1]["goal"] == bot["spawn"]
              and all(s["end"] == t["origin"] for s, t in zip(legs, legs[1:]))
              and all(v["plans"] == 1 and v["error"] <= .81 for v in legs), "continuous bot delivery")
    stops = []
    check(all(len(path["sequence"]) == 10 for path in paths), "story sequence")
    for group in zip(*(path["sequence"] for path in paths), strict=True):
        test = group[0]
        check(all(all(t[k] == test[k] for k in ("at", "index", "label", "yaw"))
                  and t["firstHit"] > 1 and abs(t["step"] - 1) <= .003
                  and math.dist([t["at"][k] for k in "xz"], [t["reached"][k] for k in "xz"]) <= .002
                  for t in group), "reachable story stop")
        stops.append(dict(name=test["label"], at=test["at"], yaw=test["yaw"],
                          firstHitMetres=[round(fn(t["firstHit"] for t in group), 4) for fn in (min, max)]))
    errors = [x["returnError"] for trip in trips for x in trip["doors"] + trip["shelterReturns"]]
    errors.extend(path["returnError"] for path in paths)
    check(max(errors) <= .003, "back to start")
    tours = visits["trips"]
    check({(t["team"], t["crouch"]) for t in tours} == {(t, s) for t, _, s in starts}, "four circuits")
    return dict(stops=stops, poseChecks=len(paths)*len(stops), protectedPairs=len(starts)*8,
                doorways=ids, doorReturns=len(trips)*len(ids), shelterReturns=len(trips)*3,
                maxReturnErrorMetres=round(max(errors), 6), replans=sum(len(t["replans"]) for t in paths + trips),
                routes=sum(len(t["routes"]) for t in tours), rooms=sum(len(t["rooms"]) for t in tours),
                coverVisits=sum(len(t["visits"]) for t in tours), crossings=sum(len(t["crossings"]) for t in tours),
                sightChecks=sum(len(t["sight"]) for t in tours), views=sum(len(t["views"]) for t in tours),
                patrols={t["team"]: len(t["turns"]) for t in visits["bots"]},
                courierCircuits=len(bots), onePlanLegs=len(bots)*len(order), order=order,
                maximumBotReturnMetres=round(max(t["legs"][-1]["error"] for t in bots), 4))


def publication(sealed, phase, label, pub):
    def fetch(name):
        return read(sealed / f"{phase}-coil-{name}.json")

    server = file_hash(pub / "PrismYard.Server.dll")
    assets = pub / "wwwroot/assets"
    visits, seats, walk, couriers = (fetch(k) for k in ("returns", "seats", "walk", "couriers"))
    revision = visits["revision"]
    openings, moving, held = (fetch(k) for k in ("openings", "contact", "parked"))
    replay = json.loads(gzip.decompress((sealed / f"{phase}-coil-tracks.json.gz").read_bytes()))
    check(all(p["mapRevision"] == revision for p in (openings, moving, held, replay, seats, walk, couriers)),
          "published revision")
    check(all(p["serverSha256"] == server for p in (openings, visits, replay, seats, walk, couriers)), "server")
    check(all(p["release"] == label and p["tickRate"] == 60 for p in (openings, moving, held, replay, seats)),
          "publication and clock")
    key = visits["world"]
    map_file = assets / "maps" / f"{key}.json"
    map_data = read(map_file)
    check(file_hash(map_file) == visits["mapSha256"], "map hash")
    original = read(REFERENCE / "coil-return.json")
    check(visits == dict(original, revision=revision, serverSha256=server), "Tidemark routes and cover")
    archive = next(m for m in read(REFERENCE / "dispatch-races.json")["candidate"]["sectors"]
                   if m["name"] == "Coil Market")
    check(openings["race"] == dict(archive, mapRevision=revision), "Tidemark races")
    seed = read(REFERENCE / "coil-seed.json")
    blocks = map_data["blocks"] + read(assets / "frontlines.json")[key]["cover"]
    rows = openings["contacts"]
    matrix = {(v["cyan"], v["amber"], v["cyanMark"]): v for v in rows}
    check(len(matrix) == len(rows) == 128, "all seat pairs")
    focus = {}
    for pair, frames, stopped in archived_trials(seed, openings, replay, moving, held):
        row = matrix[pair["cyan"], pair["amber"], pair["cyanMark"]]
        check(margins(frames, row, blocks) == pair["corner"]
              and margins(stopped, row, blocks, True) == pair["heldCorner"], "archived corners")
        if pair["cyan"] == pair["amber"] == 2:
            focus[pair["cyanMark"] + pair["amberMark"]] = trace(pair, frames, stopped, blocks)
    changed = [f"C{c}/A{a} {m}{v['amberMark']}" for (c, a, m), v in matrix.items()
               if v["cyanToAmber"] != v["stopped"]["cyanToAmber"]]
    split = sum(len(row["cyanToAmber"]) > 1 for row in rows)
    check(split == 79 and len(changed) == 14 and set(focus) == {"AB", "BA"}, "window totals")
    tracks = replay["tracks"]
    check(focus["AB"]["lockerCorner"] == focus["BA"]["lockerCorner"], "same locker with swapped marks")
    check(replay["fields"] == ["x", "y", "z", "yawRad", "torsoY"], "coordinates")
    policy = {name: sweep(rows, tracks, blocks, len(map_data["blocks"]), frozen)
              for name, frozen in (("moving", False), ("held", True))}
    checks = approaches(seats, walk["paths"], couriers["results"], visits, map_data["doors"])
    scene = assets / "worlds" / key
    files = {name: file_hash(scene / name) for name in ("scene.js", "postmark.js", "waxwing.js")
             if (scene / name).is_file()}
    rooms = "before-coil-rooms.json" if phase == "before" else "coil-rooms.json"
    build = dict(release=label, revision=revision, serverSha256=server, mapSha256=visits["mapSha256"],
                 files=files, rooms=room_summary(read(sealed / rooms), pub, revision, server))
    proofs = dict(seed["fingerprints"], seats=digest(seats["doorReturns"]), protections=digest(seats["protections"]),
                  couriers=digest(couriers["results"]), story=digest(walk["paths"]))
    return build, dict(traces=proofs, tracks=len(tracks), positions=sum(map(len, tracks.values())),
                       assignments=len(matrix), split=split, changedWhenHeld=changed, sweep=policy,
                       circuits=checks, focus=focus)


def summarize(builds, output):
    sealed = output / "sealed"
    (old, before), (new, after) = [publication(sealed, *build) for build in builds]
    check(before == after, "native traces, seat coverage and plans")
    check(old["revision"] != new["revision"] and "waxwing.js" in new["files"], "Waxwing publication")
    sight = read(sealed / "sight.json")
    check(sight == dict(read(REFERENCE / "coil-sight.json"), priorRevision=old["revision"],
                        revision=new["revision"], serverSha256=new["serverSha256"]), "moving sight")
    report = dict(world="Coil Market", tickRate=60, builds=[old, new],
                  method="Clip each 3D torso segment from first sight to second deck entry against all added cover. "
                         "The byCover counts group simultaneous blockers. In held trials the first entrant stops "
                         "on the first deck step. Each build also runs two Classic and two Gun Game rooms for "
                         "90 seconds. Room counts may vary.",
                  focusPair="C2/A2", sampleFields=["tick", "block", "side", "movingClearanceMm", "heldClearanceMm"],
                  sampleNote="Positive X clearance opens sight in both directions. At tick 36 the reverse ray "
                             "also lists the edge of foot 112, whose 0.94 m top falls below the 1.21 m pulse.",
                  movingSight={k: sight[k] for k in ("samples", "unchangedVisible", "screened", "exposed",
                                                     "positionChanges", "relocatedSamples")}, **after)
    path = sealed / "waxwing-navigation.json"
    path.write_bytes((json.dumps(report, indent=2) + "\n").encode())
    print("PASS", path, after["split"], "split assignments,", len(after["changedWhenHeld"]), "held changes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--summarize", action="store_true", help="Reuse existing captures.")
    args = parser.parse_args()
    builds = [("before", "Fender", args.before), ("after", "Waxwing", args.after)]
    if not args.summarize:
        capture(builds, args.output)
    summarize(builds, args.output)
