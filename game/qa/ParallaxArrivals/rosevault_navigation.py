"""Verify Bellflower's two Rosevault panels against Rivet. Run from the checkout root."""
import argparse
import gzip
import json
from pathlib import Path
import shutil
import sys

from run import check, check_rays, digest, read
from trim_navigation import QA, file_hash, room_summary, run

SUITE = QA.parent / "RosevaultArrivals"
CHECKER = "BotNavigationChecks.dll"


def capture(builds, out):
    sealed = out / "sealed"
    sealed.mkdir(parents=True, exist_ok=True)
    runner = out / "runner"
    run("node", SUITE / "Guide.mjs", builds[1][2] / "wwwroot", out / "poses.json")
    run("dotnet", "build", QA.parent / "BotNavigationChecks", "-c", "Release", "--artifacts-path",
        out / "check-artifacts", "-o", runner, "-v:q")
    for phase, label, pub in builds:
        run(sys.executable, "-B", SUITE / "run.py", phase, pub, out, label)
        binary = out / f"bin-{phase}" / CHECKER
        run("dotnet", binary, pub, sealed / phase, label, "--relay")
        run("dotnet", binary, pub, sealed / f"{phase}-rosevault-walk.json", out / "poses.json", "--walk")
        run("node", QA / "rosevault_relay.mjs", pub, sealed / f"{phase}-rosevault",
            sealed / f"{phase}-sweep.json", "--sweep",
            *(["--next", sealed / "next-panel.json"] if phase == "after" else []))
        shutil.copyfile(pub / "PrismYard.Server.dll", runner / "PrismYard.Server.dll")
        run("dotnet", runner / CHECKER, "--rosevault-encounters", pub, sealed / f"{phase}-rosevault-rooms.json")
    key = read(sealed / "after-rosevault.json")["world"]
    run("dotnet", runner / CHECKER, "--moving-sight", key, builds[0][2], builds[1][2], sealed / "sight.json")


def visits(out, physical, walk):
    poses = read(out / "poses.json")
    views = poses["views"] + poses["guides"]
    check(len(poses["views"]) == 15 and len(poses["guides"]) == 16
          and file_hash(out / "poses.json") == walk["viewsSha256"], "station guide")
    paths = walk["paths"]
    seats = physical["doorReturns"]
    starts = {(team, seat, crouch) for team in ("cyan", "amber") for seat in range(1, 9) for crouch in (False, True)}
    check(len(paths) == len(seats) == 32 and {(p["team"], p["seat"], p["crouch"]) for p in paths}
          == {(p["team"], p["slot"], p["crouch"]) for p in seats} == starts, "seat coverage")
    checks = []
    for pose, group in zip(views, zip(*(p["sequence"] for p in paths), strict=True), strict=True):
        check(all((pose["name"], pose["x"], pose["z"], pose["yaw"]) ==
                  (r["label"], r["at"]["x"], r["at"]["z"], r["yaw"])
                  and r["firstHit"] > 1 and abs(r["step"] - 1) <= .003 for r in group), "staged view")
        checks.append([pose["name"], pose["x"], pose["z"], group[0]["index"] + 84,
                       round(min(r["firstHit"] for r in group), 4)])
    check(all(len(r["doors"]) == 13 and len(r["shelterReturns"]) == 3 for r in seats), "doorways and shelters")
    errors = [v["returnError"] for p in seats for v in p["doors"] + p["shelterReturns"]]
    errors.extend(p["returnError"] for p in paths)
    check(max(errors) <= .002, "return to origin")
    matrices = [m for p in physical["protections"] for m in p["matrices"]]
    check(len(matrices) == 4 and all(len(m["lines"]) == len(m["pulses"]) == m["opposingSeatsPerStart"] == 8
                                    and not any(m["lines"] + m["pulses"]) for m in matrices), "spawn protection")
    check(all(ray["clear"] for r in physical["views"] for ray in r["sight"]), "scenic views")
    totals = {key: sum(len(t[key]) for t in physical["trips"]) for key in ("routes", "visits", "rooms", "crossings", "sight")}
    return dict(seatStances=len(paths), storySteps=32*15, guideSteps=32*16, protectedPairs=256,
                doorReturns=len(seats)*13, shelterReturns=len(seats)*3, maxErrorM=round(max(errors), 6),
                fields=["view", "x", "z", "targetBlock", "minFirstHitMetres"], stops=checks,
                scenicChecks=sum(len(r["sight"]) for r in physical["views"]), circuits=totals)


def publication(out, phase, label, pub):
    root = out / "sealed"
    prefix = phase + "-rosevault"

    def get(suffix):
        return read(root / f"{prefix}{suffix}.json")

    signed, relay, returns, walk = (get(s) for s in ("", "-relay", "-returns", "-walk"))
    sweep = read(root / f"{phase}-sweep.json")
    replay = json.loads(gzip.decompress((root / f"{prefix}-extended.json.gz").read_bytes()))
    server = file_hash(pub / "PrismYard.Server.dll")
    revision = signed["mapRevision"]
    check(all(d["serverSha256"] == server and d.get("mapRevision", d.get("revision")) == revision
              for d in (signed, relay, returns, walk, sweep, replay)), "one publication")
    check(all(d["release"] == label for d in (signed, sweep, replay, relay)), "release label")
    rooms = room_summary(get("-rooms"), pub, revision, server)
    check(len(replay["trials"]) == 128 and len(replay["tracks"]) == 32, "all assignments")
    lookup = {(r["cyan"], r["amber"], r["cyanMark"]): r for r in replay["trials"]}
    changed = [r for r in replay["trials"] if r["moving"] != r["held"]]
    check(len(changed) == 1 and changed[0] == lookup[2, 8, "B"], "held C2/A8 control")
    check(len(relay["assignments"]) == 6, "three pairs and both marks")
    for row in relay["assignments"]:
        trial = lookup[row["cyanSeat"], row["amberSeat"], row["cyanMark"]]
        check(trial["moving"] == row["cyanWindows"] == row["amberWindows"], "focus windows")
        for t, frame in enumerate(row["samples"]):
            check_rays(frame, any(lo <= t <= hi for lo, hi in trial["moving"]))
            for side in ("cyan", "amber"):
                body = frame[side]
                check([body[k] for k in ("x", "y", "z", "torsoY")] ==
                      replay["tracks"][body["id"] + "-" + row[side+"Mark"]][t], "focused poses")
    hashes = dict(signed["equalities"], tracks=digest(replay["tracks"]), trials=digest(replay["trials"]),
                  focusRelay=digest(relay["assignments"]), walk=digest(walk["paths"]))
    native = dict(equalities=hashes, samples=signed["samples"], races=signed["arrivalFirsts"],
                  contacts=signed["exposure"]["windowCount"], roomShots=signed["exposure"]["roomShots"],
                  patrolLegs=signed["patrolLegs"], walks=visits(out, returns, walk), heldDifference=changed[0])
    build = dict(release=label, revision=revision, serverSha256=server, rooms=rooms, mesh=sweep["sweep"],
                 blockedWithoutFace=sweep["blockedWithoutFace"], clearWithFace=sweep["clearWithFace"])
    return native, build, sweep


def summarize(builds, out):
    (native, old, before), (candidate, new, after) = [publication(out, *p) for p in builds]
    check(candidate == native and old["revision"] != new["revision"], "unchanged native paths and encounters")
    check(old["blockedWithoutFace"] == 14 and new["blockedWithoutFace"] == old["clearWithFace"]
          == new["clearWithFace"] == 0, "selected edges")
    for policy in ("moving", "held"):
        previous, current = old["mesh"][policy], new["mesh"][policy]
        check(dict(previous, panels=current["panels"]) == current, "same clear lines")
        for a, b in zip(previous["panels"], current["panels"], strict=True):
            check(a["remaining"] == a["gaps"] > 0 and not a["aligned"]
                  and dict(a, remaining=0, aligned=a["gaps"]) == b, "both ends of every original gap")
    sight = read(out / "sealed/sight.json")
    check((sight["priorRevision"], sight["revision"], sight["serverSha256"]) ==
          (old["revision"], new["revision"], new["serverSha256"]), "sight revision")
    check(sight["samples"] > 0 and not any(sight[k] for k in ("screened", "exposed", "positionChanges",
                                                               "relocatedSamples")), "moving sight unchanged")
    edges = []
    for a, b in zip(before["edges"], after["edges"], strict=True):
        check(dict(a, samples=b["samples"]) == b, "matched edge")
        rows = []
        for left, right in zip(a["samples"], b["samples"], strict=True):
            check(left[:3] == right[:3], "matched tick and signed margin")
            rows.append([*left[:3], bool(left[3]), bool(right[3])])
        edges.append(dict(a, samples=rows))
    report = dict(world="Rosevault", tickRate=60, builds=[old, new], **native,
                  method="128 assignments per policy from spawn through second arrival. Stop the first entrant on "
                         "its first flat-deck tick only in held trials. Clip torso lines to both panels and compare "
                         "all new triangles with the native bounds. Require both ends within 1e-8 m on all former "
                         "panel misses. OtherGeometry counts misses with a different static hit on the line. "
                         "The guide checks replay Bellflower story and detour stops in list order on both releases.",
                  movingSight={k: sight[k] for k in ("samples", "unchangedVisible", "screened", "exposed",
                                                      "positionChanges", "relocatedSamples")},
                  fields=["tick", "nativeClear", "signedXGapMm", "oldStaticHit", "newStaticHit"], edges=edges)
    path = out / "sealed/bellflower-navigation.json"
    path.write_bytes((json.dumps(report, separators=(",", ":")) + "\n").encode())
    print(f"PASS {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--summarize", action="store_true", help="Validate existing captures only.")
    args = parser.parse_args()
    builds = [("before", "Rivet", args.before), ("after", "Bellflower", args.after)]
    if not args.summarize:
        capture(builds, args.output)
    summarize(builds, args.output)
