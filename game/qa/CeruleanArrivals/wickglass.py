"""Verify native Cerulean Lift replay, post geometry and the guide on two published builds."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "ParallaxArrivals"))
from trim_navigation import check, file_hash, read, room_summary, run


def capture(builds, output):
    runner = output / "runner"
    sealed = output / "sealed"
    checker = "BotNavigationChecks.dll"
    old, new = [pub for _, _, pub in builds]
    run("dotnet", "build", HERE.parent / "BotNavigationChecks", "-c", "Release",
        "--artifacts-path", output / "check-artifacts", "-o", runner, "-v:q")
    run("node", HERE / "guide.mjs", new / "wwwroot", output / "story.json")
    for phase, label, pub in builds:
        run(sys.executable, "-B", HERE / "run.py", phase, pub, output, label)
        guide = output / f"guide-{phase}"
        run("dotnet", "build", HERE / "Cerulean.csproj", "-c", "Release",
            "--artifacts-path", output / f"story-{phase}", "-o", guide,
            f"-p:GameDir={pub.resolve()}", "-p:WickglassWalk=true", "-v:q")
        run("dotnet", guide / checker, pub, output / "story.json", sealed / f"{phase}-cerulean-story.json",
            sealed / f"{phase}-cerulean-openings.json", output / f"{phase}-torso.json")
        shutil.copyfile(pub / "PrismYard.Server.dll", runner / "PrismYard.Server.dll")
        rooms = "before-cerulean-rooms.json" if phase == "before" else "cerulean-rooms.json"
        run("dotnet", runner / checker, "--cerulean-encounters", pub, sealed / rooms)
    run("dotnet", runner / checker, "--moving-sight", "lisbon", old, new, sealed / "sight.json")
    run("dotnet", runner / checker, "--cerulean-room-damage", old, new, sealed / "damage.json")


def receipt(data):
    return hashlib.sha256(json.dumps(data, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def guide_checks(output, phase, server, revision):
    views = read(output / "story.json")
    walk = read(output / "sealed" / f"{phase}-cerulean-story.json")
    starts = {(team, seat, crouch) for team in ("cyan", "amber") for seat in range(1, 9) for crouch in (False, True)}
    trips = walk["trips"]
    check(walk["guideSha256"] == file_hash(output / "story.json") and
          walk["serverSha256"] == server and walk["mapRevision"] == revision, "guide publication")
    check(len(trips) == 32 and {(t["team"], t["seat"], t["crouch"]) for t in trips} == starts, "guide starts")
    replay = {}
    for view, steps in zip(views, zip(*(t["steps"] for t in trips), strict=True), strict=True):
        name = view["name"]
        for step in steps:
            check(step["name"] == name and step["yaw"] == view["yaw"] and
                  all(abs(step["at"][k] - view[k]) < .002 for k in ("x", "z")) and
                  abs(step["step"] - .2) < .003, "guide movement")
        hits = [s[k] for s in steps for k in ("eye", "torso")]
        check(all(d is not None and .2 < d <= 16 for d in hits), "guide clear step and sight")
        replay[name] = dict(x=view["x"], z=view["z"], yaw=view["yaw"], detailHeight=view["detailHeight"],
                            levelHitRangeM=[round(min(hits), 5), round(max(hits), 5)])
    error = max(t["error"] for t in trips)
    check(len(replay) == 5 and error <= .002, "guide stops and returns")
    return dict(views=replay, paths=len(trips), steps=len(views)*len(trips), returnErrorMaxM=error,
                guideSha256=walk["guideSha256"], pathsSha256=receipt(trips))


def lamp_checks(output, pub, phase):
    data = json.loads(subprocess.check_output(["node", HERE / "lantern.mjs", pub, output, phase]))
    stats = data["total"]
    check(stats["segments"] == 118043 and stats["clear"] == 94668 and stats["clearHits"] == 0,
          "unobstructed openings")
    check(stats["lanternCrossings"] == 2376 and stats["lampMesh"] == 577, "retained lamp")
    check(stats["combined"] == 577 and data["parkedChecks"] == 122, "shaft and direct parked A3")
    stats["outerContacts"] = stats["lanternCrossings"] - stats["combined"]
    check((data["marker"] is not None) == (phase == "after"), "published marker")
    data["missedPairs"] = len(data["runs"])
    data["missedIntervalsSha256"] = receipt(data["runs"])
    data["runs"] = {k: v for k, v in data["runs"].items() if k.startswith(("C8/A3 ", "C8/A6 ", "C8/A8 "))}
    return data


def intercepts(sealed):
    feed = read(sealed / "after-cerulean-contact.json")
    parked = read(sealed / "after-cerulean-interception.json")
    traces = []
    for case in parked["cases"]:
        rival = next(row for row in feed["assignments"]
                     if row["cyanMark"] == case["cyanMark"] and row["pair"] == "c8-a6")
        result = []
        for t in (27, 28, 29, 35, 36, 37, 38, 39):
            frame = rival["samples"][t]
            direct = case["samples"][t]["aimedAtParkedA3"]
            actors = {item["body"]: item for item in frame["cyanAimBodies"]}
            lead = actors["a3"]["centreAlongM"] - actors["a6"]["centreAlongM"]
            gaps = [round(frame[k]*1000, 4) for k in ("clearanceM", "postWestM", "postEastM")]
            result.append([t, *gaps, direct["pulseReaches"], round(lead*1000, 4),
                           frame["occupied"]["cyanRecipient"], frame["omittedSeats"]["a3"]["cyanRecipient"],
                           frame["occupied"]["amberRecipient"]])
        traces.append(result)
    check(len(traces) == 2 and traces[0] == traces[1], "reciprocal recipient controls")
    return dict(fields=["tick", "wallEastMm", "postWestMm", "postEastMm", "directParkedA3", "a3MinusA6AlongMm",
                        "cyanToA6", "cyanToA6WithoutA3", "amberToC8"], bothMarks=traces[0])


def summarize(builds, output):
    sealed = output / "sealed"
    reports = []
    damage = read(sealed / "damage.json")
    check(damage["comparison"]["passed"] and not damage["comparison"]["newlyDamagingSamples"]
          and len(damage["aims"]) == 109, "occupied spawn damage")
    run("node", HERE / "guide.mjs", builds[1][2] / "wwwroot", output / "checked-story.json")
    check(file_hash(output / "checked-story.json") == file_hash(output / "story.json"), "current guide")
    for phase, label, pub in builds:
        run(sys.executable, "-B", HERE / "run.py", phase, pub, output, label, "--seal-existing")
        trials = read(sealed / f"{phase}-cerulean.json")
        visits = read(sealed / f"{phase}-cerulean-returns.json")
        server, revision = trials["serverSha256"], trials["mapRevision"]
        rooms = "before-cerulean-rooms.json" if phase == "before" else "cerulean-rooms.json"
        bot = room_summary(read(sealed / rooms), pub, revision, server)
        static = damage[phase].copy()
        check(static.pop("serverSha256") == server and static.pop("mapRevision") == revision, "damage publication")
        check(static["acceptedShots"] == 137776, "all static shot controls")
        if phase == "before":
            baseline = static
        check(static == baseline, "same static shot recipients")
        reports.append(dict(release=label, revision=revision, serverSha256=server, mapSha256=visits["mapSha256"],
                            rooms=bot, lamp=lamp_checks(output, pub, phase), replay=trials["equalities"],
                            guide=guide_checks(output, phase, server, revision),
                            torsoSha256=file_hash(output / f"{phase}-torso.json")))
    old, new = reports
    check(all(old[k] == new[k] for k in ("guide", "replay", "mapSha256", "torsoSha256")), "identical replays")
    for key in ("retainedGeometry", "missedIntervalsSha256", "probes"):
        check(old["lamp"][key] == new["lamp"][key], key + " unchanged")
    sight = read(sealed / "sight.json")
    check(sight["key"] == "lisbon" and sight["priorRevision"] == old["revision"] and
          sight["revision"] == new["revision"] and sight["serverSha256"] == new["serverSha256"] and
          not any(sight[k] for k in ("screened", "exposed", "positionChanges", "relocatedSamples")), "moving sight")
    trips = visits["trips"]
    def count(name):
        return sum(len(t[name]) for t in trips)

    room_shots = trials["exposure"]["roomShots"]
    check(sum(v["accepted"] for v in room_shots.values()) == 7808 and
          room_shots["occupied"]["interception"] == 8, "moving shot controls")
    summary = dict(
        world="Cerulean Lift", builds=reports, tickRate=60, assignments=trials["exposure"]["trials"],
        arrivalFirsts=trials["arrivalFirsts"], positions=trials["samples"],
        deckEntries=trials["split"]["winnersByControl"]["native"], patrols=trials["patrolLegs"],
        guideMethod="All 16 starts walk each story state in list order twice, once per stance. Each advances "
                    "0.2 m at the specified yaw and returns to spawn after the tour. Eye and torso hits are level.",
        lampMethod="One standing torso segment per tick and assignment until the second player arrives. "
                   "The geometric check considers the original lamp and the new marker. Crossing the lamp box "
                   "includes rays also blocked by other geometry. Mesh contacts count segments once per mesh. "
                   "Outer contacts remain outside the visible shaft. The cue communicates its footprint. "
                   "MarkerAny counts all marker crossings including the mural. ClearHits tests both models. "
                   "The geometry digest covers the remaining static meshes, excluding animated tour overlays. "
                   "The log retains missing intervals for C8 against A3, A6 and A8. Probes record the first "
                   "mark. Parked A3 probes use the direct torso line, separate from shots aimed at A6.",
        probeFields=["pair", "target", "tick", "entryExitXYZ", "lampFace", "markerFace"],
        intercepts=intercepts(sealed), movingShots=room_shots,
        staticSpawnShots=static["acceptedShots"], staticSpawnRecipients=static["fixtures"],
        staticComparison=damage["comparison"], movingSight={k: sight[k] for k in
            ("samples", "unchangedVisible", "screened", "exposed", "positionChanges", "relocatedSamples")},
        circuits=dict(teamStanceCombinations=len(trips), routes=count("routes"), rooms=count("rooms"), visits=count("visits"),
                      rampAndLevelCrossings=count("crossings"), sight=count("sight"),
                      maxReturnError=max(t["spawnError"] for t in trips)))
    result = sealed / "wickglass-navigation.json"
    result.write_bytes((json.dumps(summary, indent=2, ensure_ascii=False) + "\n").encode())
    print("PASS", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--summarize", action="store_true", help="Check completed captures without replaying rooms.")
    args = parser.parse_args()
    editions = [("before", "Gullwing", args.before), ("after", "Wickglass", args.after)]
    if not args.summarize:
        capture(editions, args.output)
    summarize(editions, args.output)
