"""Check both Spindle Quay builds and either seed Coil Market or compare shutter and receiver geometry."""
import argparse
import gzip
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

from coil_seed import write as seed_coil
from run import ARCHIVES, certify, check, check_frames, digest, horizontal_edge, read
from trim_navigation import QA, file_hash, room_summary, run


def capture(builds, output, rebate=False, breakline=False, gullwing=False):
    sealed = output / "sealed"
    runner = output / "runner"
    checker = "BotNavigationChecks.dll"
    run("dotnet", "build", QA.parent / "BotNavigationChecks", "-c", "Release", "--artifacts-path",
        output / "check-artifacts", "-o", runner, "-v:q")
    if breakline:
        run("node", QA / "SpindleGuide.mjs", builds[1][2] / "wwwroot", output / "story.json",
            *(["--gullwing"] if gullwing else []))
    for phase, label, pub in builds:
        run(sys.executable, "-B", QA / "run.py", phase, pub, output, label, "--world", "spindle")
        run("dotnet", output / f"bin-{phase}" / checker, "--spindle-water", pub, sealed / f"{phase}-spindle-water.json")
        if breakline:
            test = output / f"bin-{phase}" / checker
            run("dotnet", test, "--spindle-shoulder", pub, sealed / phase, label)
            if gullwing:
                run("dotnet", test, "--spindle-doors", pub, sealed / phase, label)
            run("dotnet", test, "--spindle-story", pub, output / "story.json", sealed / f"{phase}-spindle-story.json")
        if not rebate:
            run("dotnet", output / f"bin-{phase}" / checker, pub, output / "coil-data" / phase, label, "coil")
        shutil.copyfile(pub / "PrismYard.Server.dll", runner / "PrismYard.Server.dll")
        rooms = "before-spindle-rooms.json" if phase == "before" else "spindle-rooms.json"
        run("dotnet", runner / checker, "--spindle-encounters", pub, sealed / rooms)
    before, after = (build[2] for build in builds)
    controls = [("after-spindle-returns.json", "sight.json")]
    if not rebate:
        run("dotnet", runner / checker, "--coil-return", after, sealed / "coil-return.json")
        controls.append(("coil-return.json", "coil-sight.json"))
    for source, target in controls:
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


def guard_contacts(guard, frame):
    """Intersect the horizontal shot with the released mesh cut and compare both entry points."""
    c, a = frame["cyan"], frame["amber"]
    slope = (a["x"] - c["x"]) / (a["z"] - c["z"])
    hits = []
    for face, (x, z), (u, v) in guard["edges"]:
        left = x - (c["x"] + slope * (z - c["z"]))
        right = u - (c["x"] + slope * (v - c["z"]))
        if left * right > 0 or left == right:
            continue
        t = left / (left - right)
        depth = z + t * (v - z)
        if c["z"] < depth < a["z"]:
            hits.append((depth, x + t * (u - x), face))
    check(bool(hits) != frame["cyanToAmber"]["pulseReaches"], "guard contact timing")
    if hits:
        near, far = min(hits), max(hits)
        for key, point in (("cyanToAmber", near), ("amberToCyan", far)):
            pulse = frame[key]["pulseHit"]
            check(math.dist((pulse["z"], pulse["x"]), point[:2]) < 1e-8, key + " guard contact")
        return [frame["tick"], near[2], far[2], round(near[1], 8), round(far[0], 8)]


def shot_profiles(sealed, phase, pub, blocks, sweep=False, breakline=False, gullwing=False):
    """Measure the side of the housing facing each shot, independently of pixel coverage."""
    path = sealed / f"{phase}-spindle-contact.json"
    command = ["node", QA / "spindle_slice.mjs", pub, path]
    if sweep:
        command.append("--sweep")
    if breakline:
        command.append("--breakline")
    if gullwing:
        command.append("--gullwing")
    cuts = json.loads(subprocess.check_output(command))
    rows = read(path)["assignments"]
    check(cuts["height"] == 1.21 and len(cuts["shutter"]) == 16, "north leaf, runners and brace")
    profiles, crossings = {}, []
    guard = cuts["guard"]
    if guard["edges"]:
        wall = blocks[84]
        limits = [(wall["x"] - wall["w"]/2, wall["x"] + wall["w"]/2), (0, wall["h"]),
                  (wall["z"] - wall["d"]/2, wall["z"] + wall["d"]/2)]
        check(all(lo - 1e-8 <= a <= b <= hi + 1e-8
                  for (lo, hi), (a, b) in zip(limits, guard["bounds"], strict=True)), "guard inside cover")
        cuts["receiver"].extend(guard["edges"])
    for cyan, amber, first, last, index, side in (
            (5, 5, 95, 101, 5, "east"), (1, 6, 560, 566, 84, "west"), (6, 3, 548, 550, 84, "east")):
        key = f"C{cyan}/A{amber}"
        part = "shutter" if index == 5 else "receiver"
        edges = cuts[part]
        sign = 1 if side == "east" else -1
        trials = [q for q in rows if (q["samples"][0]["cyan"]["seat"], q["samples"][0]["amber"]["seat"])
                  == (cyan, amber)]
        check(sorted(q["cyanMark"] for q in trials) == ["A", "B"], key + " both assignments")
        points, corners = [], []
        for tick in range(first, last + 1):
            frame = trials[0]["samples"][tick]
            check(frame == trials[1]["samples"][tick] and frame["tick"] == tick, key + " swapped samples")
            c, a = frame["cyan"], frame["amber"]
            check(c["torsoY"] == a["torsoY"] == cuts["height"] and c["z"] < a["z"], "horizontal pulse")
            margin = horizontal_edge(frame, blocks[index], index, side)["clearanceMm"]
            # The signed distance along X varies linearly over each face cut.
            # Interpolate X on the infinite line, then bound the limiting point to the shot.
            gap, x, z = min((sign * (c["x"] + (a["x"]-c["x"]) * (v-c["z"]) / (a["z"]-c["z"]) - u), u, v)
                            for _, p, q in edges for u, v in (p, q))
            check(c["z"] <= z <= a["z"], "limiting edge on segment")
            point = [round(x, 7), round(z, 7)]
            if not corners or corners[-1][1:] != point:
                corners.append([tick, *point])
            length = 0
            if margin < 0:
                hits = [frame[k]["pulseHit"] for k in ("cyanToAmber", "amberToCyan")]
                check(all(any(face["index"] == index for face in hit["faces"]) for hit in hits), "pulse blocker")
                length = math.dist(*[(hit["x"], hit["z"]) for hit in hits])
            if guard["edges"] and key == "C1/A6":
                crossing = guard_contacts(guard, frame)
                if crossing:
                    crossings.append(crossing)
            points.append([tick, margin, round(1000 * gap, 4), round(1000 * length, 4)])
        check(len(corners) == 1 or (gullwing and key == "C5/A5"), key + " shoulder")
        profiles[key] = dict(part=part, block=index, side=side, samples=points)
        if len(corners) == 1:
            profiles[key]["limitingCornerXZ"] = corners[0][1:]
        else:
            profiles[key]["cornerChangesTickXZ"] = corners
    if guard["edges"]:
        check([hit[0] for hit in crossings] == list(range(561, 566)), "five guard contacts")
        profiles["C1/A6"].update(guardFields=["tick", "cyanFace", "amberFace", "cyanEntryX", "amberEntryZ"],
                                 guardContacts=crossings)
    return cuts.get("sweep"), cuts.get("centre"), dict(torsoY=cuts["height"], fields=["tick", "nativeGapMm", "meshGapMm", "chordInBlockMm"],
                otherFacesAt97=cuts["otherHits"], profiles=profiles)


def coil_reference(sealed):
    """Keep one archive. Release labels and server assembly IDs change with a new build."""
    result = {}
    for key in ("seed", "return", "sight"):
        name = f"coil-{key}.json"
        current, reference = read(sealed / name), read(ARCHIVES / "tidemark" / name)
        if key == "seed":
            for data in (current, reference):
                for publication in data["publications"]:
                    del publication["release"], publication["serverSha256"]
        else:
            del current["serverSha256"], reference["serverSha256"]
        check(current == reference, "Coil Market archive " + key)
        result[key] = "tidemark/" + name
    return result



def rescue_walk(output, phase, server, revision, gullwing=False):
    stops = read(output / "story.json")
    walk = read(output / "sealed" / f"{phase}-spindle-story.json")
    check(len(stops) == (30 if gullwing else 26) and walk["guideSha256"] == file_hash(output / "story.json")
          and walk["serverSha256"] == server and walk["mapRevision"] == revision, "rescue guide")
    paths = walk["paths"]
    starts = {(team, slot, crouch) for team in ("cyan", "amber") for slot in range(1, 9) for crouch in (False, True)}
    check(len(paths) == 32 and {(r["team"], r["slot"], r["crouch"]) for r in paths} == starts, "rescue starts")
    details, hall = [], []
    if gullwing:
        check({(s["x"], s["z"], s["yaw"]) for s in stops[10:14]} ==
              {(x, z, -math.pi/2) for x, z in [(14.05, 3), (10.34, -.03), (10.34, 6.03), (13.17, 3)]},
              "west-facing hall stops")
    for i, (pose, group) in enumerate(zip(stops, zip(*(p["sequence"] for p in paths), strict=True), strict=True)):
        receiver = 1 <= i <= 4
        for point in group:
            check((pose["name"], pose["x"], pose["z"], pose["yaw"]) ==
                  (point["label"], point["at"]["x"], point["at"]["z"], point["yaw"])
                  and abs(point["step"] - (1 if receiver else .2)) < .003, "story views")
            if receiver:
                check(point["torsoHit"] > 1, "receiver distance")
            elif i < 10:
                check(.73 < point["firstHit"] < .75, "original slipway edge")
        if gullwing and 10 <= i < 14:
            aim = 3.09 if pose["z"] != 3 else None
            hits = [p[k] for p in group for k in ("firstHit", "torsoHit")]
            check(all(h is None if aim is None else abs(h - aim) < .003 for h in hits), "hall view")
            hall.append([pose["name"], pose["x"], pose["z"], aim])
        if i < 10:
            key = "torsoHit" if receiver else "firstHit"
            details.append([pose["name"], pose["x"], pose["z"], round(min(p[key] for p in group), 4)])
    error = max(p["returnError"] for p in paths)
    check(error <= .002, "return to berth")
    result = dict(paths=len(paths), rescueSteps=len(paths)*10, earlierSteps=len(paths)*16,
                method="All seats and stances replay list order. One metre at the receiver, 0.2 m at other stops. "
                       "West quay records the slipway wall at eye level, not a target on the water.",
                fields=["view", "x", "z", "minimumHitMetres"], views=details, maxErrorMetres=round(error, 6),
                sha256=digest(paths))
    if gullwing:
        result.update(hallSteps=len(paths)*4, hallViews=hall, hallFields=["view", "x", "z", "expectedHitMetres"],
                      hallMethod="Open views clear 16 m. Side views hit the wall within 3 mm at eye and torso height.")
    return result


def shoulder_checks(sealed, phase, server, revision, tape, rows, sweep):
    by_key = {(row["cyan"], row["amber"], row["cyanMark"]): row for row in rows}
    hashes = {}
    for held, name in ((False, "moving"), (True, "held")):
        suffix = "-held" if held else ""
        packet = read(sealed / f"{phase}-spindle-shoulder{suffix}.json")
        check(packet["mapRevision"] == revision and packet["serverSha256"] == server, "shoulder publication")
        assignments = packet["assignments"]
        check(len(assignments) == 8, "both marks on four pairs")
        hashes[name] = digest(assignments)
        selected = {}
        for assignment in assignments:
            frames = assignment["samples"]
            c, a = (frames[0][team]["seat"] for team in ("cyan", "amber"))
            mark = assignment["cyanMark"]
            row = by_key[c, a, mark]
            check_frames(frames, row, tape["tracks"], held)
            selected[f"C{c}/A{a} {mark}{row['amberMark']}"] = frames
        patch = sweep[name]["shoulder"]
        check(len(selected) == 8 and patch["raised"] == 66 and patch["top"] == 12, "elevated shoulder")
        for mark in ("AB", "BA"):
            key = "C2/A8 " + mark
            check(patch["runs"][key] == [[399, 448], [537, 540]], "two level gaps")
            check(all(selected[key][541][k]["pulseReaches"] for k in ("cyanToAmber", "amberToCyan")),
                  "open at 541")
        for key, tick, faces, start, end in patch["examples"]:
            frame = selected[key][tick]
            for direction, xyz in (("cyanToAmber", start), ("amberToCyan", end)):
                hit = frame[direction]["pulseHit"]
                check(hit and math.dist([hit[k] for k in "xyz"], xyz) < 1e-8, "native shoulder boundary")
    return hashes


def centre_checks(sealed, phase, server, revision, tape, rows, report):
    """Verify every native clear interval, then keep the two complementary doorway replays."""
    before = phase == "before"
    expected = 128 if before else 0
    check(set(report["clearSweeps"]) == {"moving", "held"}, "two movement policies")
    for policy, stats in report["clearSweeps"].items():
        check(stats["tested"] == 59676 and stats["blocked"] == expected and stats["raised"] == 0
              and stats["nativeStops"] == 50881 and not stats["unseen"]
              and len(stats["byAssignment"]) == (26 if before else 0), policy + " all-scene crossings")
    check(report["clearSweeps"]["moving"] == report["clearSweeps"]["held"], "coincident static crossings")
    tests = report["centreTrials"]
    assert_keys = {"moving AB", "moving BA", "held AB", "held BA"}
    check(set(tests) == assert_keys, "centre replay count")
    for key, trial in tests.items():
        end = 689 if key.endswith("AB") else 685
        check(trial["samples"] == end + 1 and trial["nativeWindows"] == [[97, 370], [398, end]]
              and trial["blocked"] == [[0, 104 if before else 96], [371, 397]]
              and trial["obstructions"] == ([[97, 104]] if before else []) and not trial["unseen"],
              "C5/A5 edge comparison " + key)
    check([t for t, *_ in report["edges"]] == list(range(92, 106)), "doorway frame range")
    details = report["crossingDetails"]
    if before:
        components = [
            ("spindle-tidemark", [92, 93, 94, 95]),
            ("cape-auction-hall-fittings", [1000, 1001]),
            ("cape-buildings", [940, 941]),
        ]
        check([(t, len(h)) for t, h in details] == list(enumerate([8, 4, 6, 6, 6, 4, 4, 2], 97))
              and [h[:2] for h in details[0][1]] == [[name, i] for name, faces in components for i in faces],
              "eight original crossings at 97 and continuing obstructions")
    else:
        check(not details, "no residual doorway crossing")
    by_key = {(r["cyan"], r["amber"], r["cyanMark"]): r for r in rows}
    traces = {}
    for held in (False, True):
        stem = "doors-held" if held else "doors"
        feed = read(sealed / f"{phase}-spindle-{stem}.json")
        check(feed["mapRevision"] == revision and feed["serverSha256"] == server, "hall publication")
        cases = set()
        for assignment in feed["assignments"]:
            frames = assignment["samples"]
            c, a = (frames[0][team]["seat"] for team in ("cyan", "amber"))
            key = (c, a, assignment["cyanMark"])
            cases.add(key)
            check_frames(frames, by_key[key], tape["tracks"], held)
        check(cases == {(c, a, m) for c, a in ((5, 5), (8, 7), (7, 8)) for m in "AB"}, "doorway controls")
        traces[stem] = digest(feed["assignments"])
    report["tracks"] = traces
    return report


def summarize(builds, output, rebate=False, fender=False, breakline=False, gullwing=False):
    sealed = output / "sealed"
    reports = []
    profiles = []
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
        if breakline:
            reports[-1]["fenderSha256"] = file_hash(scene / "fender.js")
            if gullwing:
                reports[-1]["breaklineSha256"] = file_hash(scene / "breakline.js")
            guide = rescue_walk(output, phase, server, revision, gullwing)
            if phase == "before":
                before_guide = guide
            check(guide == before_guide, "story and detour comparison")
        if phase == "after" or rebate or fender:
            reports[-1]["tidemarkSha256"] = file_hash(scene / "tidemark.js")
        if rebate or fender:
            reports[-1]["environmentSha256"] = file_hash(scene / "environment.js")
            blocks = read(assets / "maps" / f"{key}.json")["blocks"] + read(assets / "frontlines.json")[key]["cover"]
            sweep, centre, profile = shot_profiles(sealed, phase, pub, blocks, fender, breakline, gullwing)
            if gullwing:
                reports[-1]["hall"] = centre_checks(sealed, phase, server, revision, tape, rows, centre)
            profiles.append(profile)
            if fender:
                for policy, stats in sweep.items():
                    expected = proof["totals"][policy]
                    check(all(stats[k] == v for k, v in expected.items()) and not stats["clearHits"],
                          policy + " clear pulse sweep")
                reports[-1]["torsoSweep"] = sweep
                if breakline:
                    reports[-1]["shoulderTracks"] = shoulder_checks(sealed, phase, server, revision, tape, rows, sweep)
    check(reports[0]["mapSha256"] == reports[1]["mapSha256"], "Spindle solids")
    if fender:
        check(all((reports[0][k] != reports[1][k]) == gullwing for k in ("environmentSha256", "tidemarkSha256"))
              and reports[0]["sceneSha256"] != reports[1]["sceneSha256"], "guard publication")
        reports[1]["fenderSha256"] = file_hash(scene / "fender.js")
        if breakline:
            reports[1]["breaklineSha256"] = file_hash(scene / "breakline.js")
            check(reports[0]["fenderSha256"] == reports[1]["fenderSha256"] and
                  reports[0]["shoulderTracks"] == reports[1]["shoulderTracks"], "original fender and native traces")
    elif rebate:
        check(all(reports[0][k] == reports[1][k] for k in ("sceneSha256", "tidemarkSha256"))
              and reports[0]["environmentSha256"] != reports[1]["environmentSha256"], "shutter publication")
    else:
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
    if rebate or fender:
        before, after = profiles
        if gullwing:
            check(len(before["otherFacesAt97"]) == 8 and not after["otherFacesAt97"], "cleared centre line")
        else:
            check(before["otherFacesAt97"] == after["otherFacesAt97"], "unmodified distant fittings")
        stable = ("C5/A5", "C1/A6") if breakline else ("C5/A5" if fender else "C1/A6", "C6/A3")
        if gullwing:
            stable = ("C1/A6", "C6/A3")
        for pair in stable:
            check(before["profiles"][pair] == after["profiles"][pair], pair + " unchanged profile")
        if gullwing:
            old, new = reports
            new["gullwingSha256"] = file_hash(scene / "gullwing.js")
            check(old["breaklineSha256"] == new["breaklineSha256"] and old["torsoSweep"] == new["torsoSweep"]
                  and old["hall"]["tracks"] == new["hall"]["tracks"]
                  and old["hall"]["lineAt97"] == new["hall"]["lineAt97"], "receiver and doorway traces")
            check(all(s["shoulder"]["fixed"] == 2455 and s["shoulder"]["missing"] == 0
                      for s in new["torsoSweep"].values()), "all shoulder contacts")
            old_leaf, new_leaf = (p["profiles"]["C5/A5"] for p in profiles)
            check(all(a[:2] == b[:2] and a[3] == b[3] for a, b in zip(
                      old_leaf["samples"], new_leaf["samples"], strict=True)), "native doorway clearance")
            after["beforeShutter"] = old_leaf
            summary["story"] = guide
            summary["sweepMethod"] = (
                "The shoulder resolves residuals after the housing and guard. The hall sweep intersects each "
                "finite torso segment against the transformed static scene including both sides of fan triangles. "
                "Native stops require at least one triangle on the line from spawn, regardless of which mesh. "
                "Unseen counts stops with no triangle. Tested counts clear lines and blocked counts those "
                "crossing a triangle, once per assignment, tick and policy, even if several meshes "
                "intersect. All C5/A5 frames from spawn are checked in both directions using the same segment. "
                "Intervals are inclusive. Edge rows give tick, Cyan and Amber native blockers as block IDs and "
                "range in metres or null for clear, then triangle hits. Crossing details list tick and surfaces "
                "sorted from Cyan. This tests geometry independently of the camera or body pixels.")
        elif breakline:
            old, new = (p["profiles"]["C6/A3"] for p in profiles)
            check(old["samples"][0][2] > 0 and all(row[1] == row[2] for row in new["samples"]),
                  "east shoulder margin and reopening at 549")
            after["beforeReceiver"] = old
            for policy in ("moving", "held"):
                prior, current = (r["torsoSweep"][policy] for r in reports)
                prev, fixed = prior["shoulder"], current["shoulder"]
                check(dict(prior, shoulder=fixed) == current and prior["unmatched"] == 2455 and
                      prev["fixed"] == prev["clearHits"] == 0 and prev["missing"] == prior["unmatched"]
                      and dict(prev, fixed=2455, missing=0) == fixed, "all shoulder entries and exits")
            summary["story"] = guide
            summary["sweepMethod"] = (
                "Unmatched counts native blockers missed by the original housing and fender. Shoulder counts "
                "how many of those match the new mesh at both ends within 1e-8 m, including raised lines. "
                "Every new triangle is inside block 84. Clear lines miss that box. Runs cover all raised "
                "contacts plus C2/A8. Examples list pair, tick, faces and endpoints along the Cyan ray.")
        elif fender:
            old, new = (p["profiles"]["C1/A6"] for p in profiles)
            check(all(row[2] > 0 for row in old["samples"]) and "guardContacts" in new
                  and all(native == mesh for _, native, mesh, _ in new["samples"]), "guard flush at both edges")
            for policy in ("moving", "held"):
                prior, current = (r["torsoSweep"][policy] for r in reports)
                check(prior["receiverHits"] == current["receiverHits"] and not prior["guardHits"]
                      and current["guardOnly"] == prior["unmatched"] - current["unmatched"] > 0,
                      policy + " new guard contacts")
            summary["sweepMethod"] = ("Intersect every 3D torso segment with both sides of the housing and guard "
                                      "triangles. Level clear counts both torsos at 1.21 m. Unmatched counts blocked "
                                      "segments missing both meshes, grouped by entry and exit faces of block 84.")
            after["beforeReceiver"] = old
            seed_coil(output, builds[1][2])
            summary["coilReference"] = coil_reference(sealed)
        else:
            old, new = (p["profiles"]["C5/A5"] for p in profiles)
            check(old["samples"][2][2] < 0 < new["samples"][2][2]
                  and all(gap > 0 for _, _, gap, _ in new["samples"][2:]), "north brace clear at 97 and beyond")
            after["beforeShutter"] = old
        after["method"] = ("Both assignments match. Signed X gaps use the native horizontal torso line at "
                           "each limiting corner. Positive values clear the indicated part. Other mesh faces "
                           "crossing the C5/A5 torso line at 97 are listed by mesh, face and Z in metres. "
                           "These are geometric cuts, independent of camera offsets and visible pixel counts.")
        summary["shotProfiles"] = after
        release = "gullwing" if gullwing else "breakline" if breakline else "fender" if fender else "rebate"
        path = sealed / f"{release}-navigation.json"
    else:
        seed_coil(output, builds[1][2])
        path = sealed / "water-navigation.json"
    path.write_bytes((json.dumps(summary, indent=2) + "\n").encode())
    print("PASS", path, summary["split"], "split openings and", proof["interruptions"], "interruptions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    release = parser.add_mutually_exclusive_group()
    release.add_argument("--rebate", action="store_true", help="Compare Tidemark to Rebate using Node for mesh cuts.")
    release.add_argument("--fender", action="store_true", help="Compare Rebate to Fender and recheck Coil Market.")
    release.add_argument("--breakline", action="store_true", help="Compare Waymark to Breakline with all shoulders.")
    release.add_argument("--gullwing", action="store_true", help="Compare Breakline to Gullwing including the hall.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--summarize", action="store_true", help="Reuse existing captures.")
    args = parser.parse_args()
    labels = ("Tidemark", "Rebate") if args.rebate else ("Archlight", "Tidemark")
    if args.fender:
        labels = ("Rebate", "Fender")
    if args.breakline:
        labels = ("Waymark", "Breakline")
    if args.gullwing:
        labels = ("Breakline", "Gullwing")
    shoulders = args.breakline or args.gullwing
    builds = [("before", labels[0], args.before), ("after", labels[1], args.after)]
    if not args.summarize:
        capture(builds, args.output, args.rebate or shoulders, shoulders, args.gullwing)
    summarize(builds, args.output, args.rebate, args.fender or shoulders, shoulders, args.gullwing)
