"""Verify Opal Viaduct story walks, actual room shots and finite torso lines."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from run import certify, check, digest, read
from trim_navigation import QA, file_hash, room_summary, run
from rivetline import REFERENCE, coverage, verify_edges


def capture(builds, output, rivetline=False):
    sealed = output / "sealed"
    runner = output / "runner"
    checker = "BotNavigationChecks.dll"
    run("dotnet", "build", QA.parent / "BotNavigationChecks", "-c", "Release", "--artifacts-path",
        output / "check-artifacts", "-o", runner, "-v:q")
    old, new = [pub for _, _, pub in builds]
    run("node", QA / "KitewireGuide.mjs", new / "wwwroot", output / "story.json")
    for phase, label, pub in builds:
        run(sys.executable, "-B", QA / "run.py", phase, pub, output, label, "--world", "opal")
        run("dotnet", output / f"bin-{phase}" / checker, "--opal-guide", pub,
            output / "story.json", sealed / f"{phase}-opal-story.json")
        if rivetline:
            run("dotnet", output / f"bin-{phase}" / checker, "--opal-edges", pub, REFERENCE,
                sealed / f"{phase}-opal-edges.json")
        shutil.copyfile(pub / "PrismYard.Server.dll", runner / "PrismYard.Server.dll")
        name = "before-opal-rooms.json" if phase == "before" else "opal-rooms.json"
        run("dotnet", runner / checker, "--opal-encounters", pub, sealed / name)
    run("dotnet", runner / checker, "--moving-sight", "opal-viaduct", old, new, sealed / "sight.json")


def distribute(sealed, phase):
    story = read(sealed / f"{phase}-opal-story.json")
    races = read(sealed / f"{phase}-opal-contact.json")
    pairs = []
    for row in races["assignments"]:
        first = row["samples"][0]
        c, a = first["cyan"]["seat"], first["amber"]["seat"]
        if c != 8 or a not in (3, 8):
            continue
        key = "a1" if a == 8 else "c3"
        by_tick = {s["tick"]: s for s in story["shots"] if
                   (s["c"], s["a"], s["cyanMark"]) == (c, a, row["cyanMark"])}
        poses = [s["occupied"]["otherRecipientPoses"][key] for s in by_tick.values()
                 if key in s["occupied"]["otherRecipientPoses"]]
        check(poses and all(p == poses[0] for p in poses), "same stationary bystander")
        frames = []
        for f in row["samples"][:(102 if a == 8 else 116)]:
            shot = by_tick.get(f["tick"])
            frames.append(dict(tick=f["tick"], cyan=f["cyan"], amber=f["amber"], bystander=poses[0],
                               occupied=shot["occupied"] if shot else None))
        pairs.append(dict(cyanMark=row["cyanMark"], amberMark=row["amberMark"], samples=frames))
    result = dict(mapRevision=story["mapRevision"], serverSha256=story["serverSha256"], assignments=pairs)
    (sealed / f"{phase}-opal-recipients.json").write_bytes(json.dumps(result, separators=(",", ":")).encode())


def room_shots(sealed, phase, rows):
    trials = read(sealed / f"{phase}-opal-contact.json")["assignments"]
    signed = {(s["samples"][0]["cyan"]["seat"], s["samples"][0]["amber"]["seat"], s["cyanMark"]):
              s["samples"] for s in trials}
    records = {}
    for row in rows:
        c, a, mark, t = [row[k] for k in ("c", "a", "cyanMark", "tick")]
        frame = signed[c, a, mark][t]
        for name in ("cyan", "amber"):
            pose = frame[name]
            replica = row["poses"][pose["id"]]
            check(all(v == replica[k] for k, v in pose.items() if k != "spawnSequence"), "room movement")
        duel, full, control = [row[k] for k in ("duel", "occupied", "control")]
        check(control == duel and control["acceptedShots"] == full["acceptedShots"] == 2, "single removal")
        pair = f"C{c}/A{a}"
        aim = [f"a{a}" if frame["cyanToAmber"]["pulseReaches"] else None,
               f"c{c}" if frame["amberToCyan"]["pulseReaches"] else None]
        check(aim == [duel["cyanRecipient"], duel["amberRecipient"]], "duel recipient")
        live = aim.copy()
        if a == 8 and 4 <= t <= 21:
            live[0] = "a1"
        if a == 3 and t == 112:
            live[1] = "c3"
        check(live == [full["cyanRecipient"], full["amberRecipient"]], "occupied recipients")
        check(row["omitted"] == ("c3" if a == 3 else "a1"), "omission")
        records.setdefault(mark, {}).setdefault(pair, []).append([t, *aim, *live])
    check(len(rows) == 138 and records["A"] == records["B"], "both assignments")
    distribute(sealed, phase)
    return dict(acceptedShots=6*len(rows), identicalOnBothMarks=records["A"],
                fields=["tick", "duelCyanShot", "duelAmberShot", "fullCyanShot", "fullAmberShot"],
                method="Every listed shot is repeated on the other mark and after one bystander removal. "
                       "Removing C3 on C8/A3 and A1 elsewhere restores all duel results.", sha256=digest(rows))


def story(output, phase, server, revision):
    data = read(output / "sealed" / f"{phase}-opal-story.json")
    check(data["serverSha256"] == server and data["mapRevision"] == revision and
          data["guideSha256"] == file_hash(output / "story.json"), "story publication")
    views = read(output / "story.json")
    trips = data["trips"]
    starts = {(team, seat, crouch) for team in ("cyan", "amber") for seat in range(1, 9) for crouch in (False, True)}
    check(len(trips) == 32 and {(t["team"], t["seat"], t["crouch"]) for t in trips} == starts, "guide starts")
    measured = {}
    for view, steps in zip(views, zip(*(t["steps"] for t in trips), strict=True), strict=True):
        name = view["name"]
        for step in steps:
            check(step["name"] == name and step["yaw"] == view["yaw"] and abs(step["floor"]) < .002 and
                  all(abs(step["at"][k] - view[k]) < .002 for k in ("x", "z")) and
                  abs(step["step"] - .2) < .003, "grounded step")
        hits = [step[k] for step in steps for k in ("eye", "torso")]
        target = {-0.125: 2.386, .9: 2.35, -.85: 4.95, -3.35: 2.45, 14.45: None}[view["x"]]
        check(all(h is None if target is None else abs(h-target) < .003 for h in hits), "level view")
        measured[name] = dict(**view, expectedHitM=target)
    check(len(measured) == 5 and max(p["error"] for p in trips) <= .002, "station visits and returns")
    return dict(views=list(measured.values()), paths=len(trips), steps=len(views)*len(trips),
                returnErrorMaxM=max(t["error"] for t in trips), sha256=digest(trips),
                method="Replay all story states including repeats, with a 0.2 m step each. The last view "
                       "looks upward. Its level eye and torso probes clear 20 m."), room_shots(
                           output / "sealed", phase, data["shots"])


def static_segments(output, phase, pub, rivetline=False, prismline=False):
    projected = prismline or (rivetline and phase == "after")
    command = ["node", QA / "kitewire_segments.mjs", pub, output / "sealed" / f"{phase}-opal"]
    if projected:
        command.extend(["--rivetline", REFERENCE])
    data = json.loads(subprocess.check_output(command))
    check(bool(data["station"]) == (phase == "after" or rivetline or prismline), "station display")
    if data["station"]:
        check(data["station"]["decoration"], "station is decoration")
    for name in ("moving", "held"):
        table = data[name]
        check(table["segments"] == 141594 and table["clear"] == 86116 and table["staticStops"] == 55478,
              name + " native windows")
        check(not table["reportedStaticOnClear"] and not table["issues"], name + " static triangles")
        if projected:
            audit = table["rivetline"]
            check(audit["stopsWithLightOnly"] == 135 and not any(audit[k] for k in (
                "clearPainted", "clearProjected", "stopsWithNeither")), name + " projected survey")
            check(len(audit["controls"]) == 6 and all(
                (r["clear"], r["staticMeshes"], r["projected"]) == {
                    388: (False, [], [26]), 389: (True, [], []), 390: (False, ["frontline-screen-5"], [30])
                }[r["t"]] for r in audit["controls"]), name + " one-tick opening")
        check(table["emptyStops"] == 135 and table["byBlock"] ==
              {"23": 40, "25": 16, "26": 2, "27": 69, "28": 2, "30": 6}, name + " unchanged corners")
    return data


def summarize(builds, output, rivetline=False, prismline=False):
    sealed = output / "sealed"
    run("node", QA / "KitewireGuide.mjs", builds[1][2] / "wwwroot", output / "current.json")
    check(file_hash(output / "current.json") == file_hash(output / "story.json"), "published guide")
    reports = []
    for phase, label, pub in builds:
        certify(pub, sealed, phase, label, "opal")
        state = read(sealed / f"{phase}-opal.json")
        visits = read(sealed / f"{phase}-opal-returns.json")
        server, revision = state["serverSha256"], state["mapRevision"]
        rooms = "before-opal-rooms.json" if phase == "before" else "opal-rooms.json"
        observations = room_summary(read(sealed / rooms), pub, revision, server)
        routes, shots = story(output, phase, server, revision)
        geometry = static_segments(output, phase, pub, rivetline, prismline)
        if rivetline:
            geometry["edgeShots"] = verify_edges(sealed, phase, server, revision)
        reports.append(dict(release=label, revision=revision, serverSha256=server,
                            layoutSha256=visits["layoutSha256"], rooms=observations, geometry=geometry))
        if phase == "before":
            guide, recipients, controls = routes, shots, state["fingerprints"]
        check(guide == routes and recipients == shots and controls == state["fingerprints"],
              "movement, actual recipients and approach routes")
    before, after = reports
    check(before["layoutSha256"] == after["layoutSha256"], "map unchanged")
    allocations = zip(before["geometry"]["posts"], after["geometry"]["posts"], strict=True)
    for old, new in allocations:
        check(old["index"] == new["index"] and all(abs(old[k] - new[k]) < 1e-9 for k in ("westX", "eastX")),
              "retained post bounds")
    if rivetline:
        old_edges = sealed / "rivetline-edges.json"
        if prismline:
            old_edges = output / "signed-edges.json"
            check(before["geometry"] == after["geometry"], "both static and projected sweeps unchanged")
        check(before["geometry"]["edgeShots"] == after["geometry"]["edgeShots"], "identical room probes")
        coverage(before["geometry"], after["geometry"], old_edges)
    else:
        residuals = dict(
            fields=["pair and marks", "tick", "block crossings"],
            method="Entries and exits of the original collision boxes in XYZ along the Cyan line, in metres. "
                   "A row has no intersection with a transformed static scene triangle despite a blocked torso "
                   "probe. Each sample is unchanged on the new build. The surface itself remains a solid.")
        for policy in ("moving", "held"):
            old, new = (r["geometry"][policy] for r in reports)
            residuals[policy] = old.pop("outer")
            check(residuals[policy] == new.pop("outer"), "same missing surfaces")
        old_edges = sealed / "opal-edges.json"
        old_edges.write_bytes((json.dumps(residuals, separators=(",", ":")) + "\n").encode())
    sight = read(sealed / "sight.json")
    check(sight["key"] == "opal-viaduct" and sight["samples"] == 92160
          and sight["priorRevision"] == before["revision"] and sight["revision"] == after["revision"]
          and sight["serverSha256"] == after["serverSha256"] and not any(sight[k] for k in (
              "screened", "exposed", "positionChanges", "relocatedSamples")), "moving sight unchanged")
    windows = {}
    for row in state["windowEdges"]:
        if "post" not in row:
            continue
        key = f"C{row['cyan']}/A{row['amber']}"
        check(row["post"] == row["heldPost"], "post margins preserved")
        check(row["post"] == windows.setdefault(key, row["post"]), "identical marks")
    check(windows["C8/A8"][1]["clearanceMm"] == .0916 and windows["C8/A8"][1]["clear"], "tick 43")
    starts = visits["doorReturns"]
    trips = visits["trips"]
    protected = visits["protections"]
    check(len(protected) == 2 and {t["crouch"] for t in protected} == {False, True}
          and all({m["team"] for m in t["matrices"]} == {"cyan", "amber"}
                  and all(m["opposingSeatsPerStart"] == len(m["lines"]) == len(m["pulses"]) == 8
                          and not any(m["lines"] + m["pulses"]) for m in t["matrices"])
                  for t in protected), "protected starts")
    result = dict(
        world="Opal Viaduct", builds=reports, tickRate=60, deck=state["arrivalFirsts"],
        samples=state["samples"], fingerprints=controls, patrolLegs=state["patrolLegs"],
        split=state["splitWindows"], changedWhenHeld=len(state["changedWhenHeld"]),
        oneTickOpenings=state["oneTickOpenings"], oneTickWindows=state["oneTickWindows"],
        guide=guide, shots=recipients, windows=windows, missingSurfaces=old_edges.name,
        missingSurfacesSha256=file_hash(old_edges),
        method="Each build tests 128 assignments in motion and holding the first deck position. "
               "Each finite torso segment from spawn through both arrivals is intersected with both sides "
               "of every transformed static triangle. Contact counts are per segment. They do not measure pixel "
               "coverage, material contrast or the animated guide overlay. The room samples use Fitter models.",
        movement=dict(circuits=len(trips), routes=sum(len(t["routes"]) for t in trips),
                      crossings=sum(len(t["crossings"]) for t in trips), visits=sum(len(t["visits"]) for t in trips),
                      rooms=sum(len(t["rooms"]) for t in trips), sight=sum(len(t["sight"]) for t in trips),
                      doors=sum(len(v["doors"]) for v in starts), protectedPairs=256,
                      shelterReturns=sum(len(v["shelterReturns"]) for v in starts),
                      returnErrorMaxM=max(d["returnError"] for t in starts for d in t["doors"])),
        movingSight={k: sight[k] for k in ("samples", "unchangedVisible", "screened", "exposed",
                                            "positionChanges", "relocatedSamples")})
    if rivetline:
        result["projectionMethod"] = (
            "Test the static scene first. Each of the 135 original blocked segments with no opaque triangle "
            "still has none. A second index contains only published translucent survey lights. "
            "The two indices count each segment independently, including overlapping contacts. "
            "Neither the painted markers nor the light quads change the native collision volumes.")
        result["projectedContacts"] = result.pop("missingSurfaces")
        result["projectedContactsSha256"] = result.pop("missingSurfacesSha256")
    destination = sealed / ("rivetline-navigation.json" if rivetline else "kitewire-navigation.json")
    if prismline:
        from prismline import compact
        compact(result, builds)
        destination = sealed / "prismline-navigation.json"
    destination.write_bytes((json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode())
    print("PASS", destination, old_edges)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    comparisons = parser.add_mutually_exclusive_group()
    comparisons.add_argument("--prismline", action="store_true", help="Compare Rivetline and Prismline camera rays.")
    comparisons.add_argument("--rivetline", action="store_true", help="Compare Kitewire to Rivetline on the 135 corners.")
    parser.add_argument("--summarize", action="store_true", help="Recheck completed captures and geometry.")
    args = parser.parse_args()
    editions = [("before", "Wickglass", args.before), ("after", "Kitewire", args.after)]
    if args.rivetline:
        editions = [("before", "Kitewire", args.before), ("after", "Rivetline", args.after)]
    if args.prismline:
        editions = [("before", "Rivetline", args.before), ("after", "Prismline", args.after)]
    with_edges = args.rivetline or args.prismline
    if not args.summarize:
        capture(editions, args.output, with_edges)
    summarize(editions, args.output, with_edges, args.prismline)
