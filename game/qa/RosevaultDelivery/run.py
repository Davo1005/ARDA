"""Compare a suppressed or delayed Rosevault teammate update with the published ideal clock."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROUTE_FIELDS = ("views", "protections", "contacts", "doorReturns", "trips", "bots")
CLOCK_KEYS = {"ideal": "renderActors", "delayed": "delayedActors", "omitted": "omittedActors"}


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def value_hash(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def differences(left, right):
    check(len(left) == len(right), "Different coverage in reference and candidate")
    return sum(a != b for a, b in zip(left, right))


def state(frame, variant):
    return next(actor for actor in frame[CLOCK_KEYS[variant]] if actor["id"] == "c1")


def scenario(frames, side, posture):
    rows = [f for f in frames if (f["side"], f["posture"]) == (side, posture)]
    check([f["tick"] for f in rows] == list(range(31)), "Incomplete 60 Hz walk")
    selected = rows[0]["c1Schedule"]["selectedSourceTick"]
    check(selected == (9 if posture[0] == "S" else 6 if side == "left" else 3), "Wrong perturbation tick")
    stats = {}
    for variant in ("delayed", "omitted"):
        delta = []
        gait = []
        for frame in rows:
            tick = frame["tick"]
            source = frame["c1Schedule"][variant]
            if tick < selected:
                check(source == frame["c1Schedule"]["ideal"], "Unexpected early divergence")
            if tick == selected + 2 and variant == "delayed":
                check(source["sourceTick"] == selected and source["sourceAgeTicks"] == 2 and
                      source["ticksSinceArrival"] == 0, "Late snapshot age lost")
            if tick == selected + 2 and variant == "omitted":
                check(source["sourceTick"] == selected - 3, "Omitted update was accidentally applied")
            if tick == selected + 3:
                check(source["sourceTick"] == tick and source["ticksSinceArrival"] == 0, "Next snapshot shifted")

            ideal_roster, altered_roster = frame["renderActors"], frame[CLOCK_KEYS[variant]]
            check(len(ideal_roster) == len(altered_roster) == 16, "Roster changed")
            check(all(a["id"] == b["id"] and (a["id"] == "c1" or a == b)
                      for a, b in zip(ideal_roster, altered_roster)), "Another seat changed")
            a, b = state(frame, "ideal"), state(frame, variant)
            delta.append(abs(b["x"] - a["x"]))
            gait.append(max(abs(b["walkAmount"] - a["walkAmount"]), abs(b["walkPhase"] - a["walkPhase"])))
        changed = [i for i, v in enumerate(delta) if v > 1e-10]
        gait_changed = [i for i, v in enumerate(gait) if v > 1e-10]
        stats[variant] = {
            "maxDisplayXDifferenceM": round(max(delta), 8),
            "positionDifferenceTicks": changed, "gaitDifferenceTicks": gait_changed,
            "positionRejoinsIdealAtTick": changed[-1] + 1, "gaitRejoinsIdealAtTick": gait_changed[-1] + 1,
        }
    return {"side": side, "posture": posture, "selectedC1SourceTick": selected, "delayedArrivalTick": selected + 2,
            "nextOnTimeSnapshotTick": selected + 3, "stats": stats}


def navigation(repo, routes, tracks):
    archive = repo / "game/verification/arda-worlds"
    earlier = read(archive / "sidelight/rosevault-return.json")
    status = {name: routes[name] == earlier[name] for name in ROUTE_FIELDS}
    check(all(status.values()), "Signed station/room records differ from Sidelight")
    # Bobbin recorded XZ only and used True/False for the two marks.
    prior_hash = read(archive / "bobbin/after-grounded-shielding.json")["measurements"]["trackHash"]
    legacy = {name.split("-")[0] + ("-True" if name.endswith("-A") else "-False"): [[x, z] for x, y, z in trace]
              for name, trace in tracks.items()}
    measured_hash = value_hash(legacy)
    check(len(tracks) == 32 and measured_hash == prior_hash, "Archived approach trajectories differ")
    return {
        "completeTracks": len(tracks), "positionSamples": sum(map(len, tracks.values())),
        "allXYZSha256": value_hash(tracks), "legacyXZSha256": measured_hash, "allXZMatchBobbin": True,
        "sidelightRouteFieldsMatched": status, "signedTeamStanceTrips": len(routes["trips"]),
        "signedStationWalks": sum(s["name"] == "Signed Station walk" for trip in routes["trips"] for s in trip["routes"]),
        "patrolTurns": {b["team"]: len(b["turns"]) for b in routes["bots"]},
    }


def seal(phase, repo, out):
    path = out / f"{phase}-frames.json"
    data = read(path)
    native = read(out / "native" / f"{phase}-frames.json")
    recorded_path = repo / "game/verification/arda-worlds/sidelight/after-step-frames.json.gz"
    recorded = json.loads(gzip.decompress(recorded_path.read_bytes()))
    native_meta = read(out / "native/sealed" / f"{phase}-step.json")
    routes, tracks = read(out / f"{phase}-routes.json"), read(out / f"{phase}-tracks.json")
    check(data["revision"] == native_meta["revision"] == routes["revision"], "Mixed release revisions")
    check(data["serverSha256"] == native_meta["serverSha256"] == routes["serverSha256"], "Mixed server assemblies")
    archived_changes = {"frames": differences(native["frames"], recorded["frames"]),
                        "staticControls": differences(native["staticControls"], recorded["staticControls"])}
    check(not any(archived_changes.values()), "Actual native poses or controls differ from signed Sidelight")

    sealed = out / "sealed"
    sealed.mkdir(exist_ok=True)
    archive_name = f"{phase}-c1-delivery-frames.json.gz"
    contents = path.read_bytes()
    (sealed / archive_name).write_bytes(gzip.compress(contents, mtime=0))
    report = {
        "release": data["release"], "world": "Rosevault", "revision": data["revision"],
        "serverSha256": data["serverSha256"], "publication": native_meta["publication"],
        "framesFile": archive_name, "uncompressedSha256": sha(contents), "frames": len(data["frames"]),
        "nativeShots": native_meta["acceptedShots"], "actualRecipientAndDamage": native_meta["actualRecipientAndDamage"],
        "independentOccupiedCentreShots": dict(Counter(f["shot"]["recipient"] for f in data["frames"])),
        "signedSidelightDifferences": archived_changes, "signedSidelightFramesSha256": sha(recorded_path.read_bytes()),
        "timing": data["c1Delivery"], "routes": navigation(repo, routes, tracks),
        "series": [scenario(data["frames"], side, posture) for side in ("left", "right")
                   for posture in ("SS", "SC", "CS", "CC")],
        "scope": "One selected C1 update per walk, three independent presentations of the same native state. Deterministic local arrival times at 60 Hz, 20 Hz authoritative snapshots. Native shots fire once per sampled pose/roster, independently of presentation. First visible pixels and first sustained natural colour are measured by the renderer fixture.",
    }
    if phase == "after":
        old = read(out / "before-frames.json")
        old_tracks = read(out / "before-tracks.json")
        old_routes = read(out / "before-routes.json")
        old_native = read(out / "native/sealed/before-step.json")
        report["baseline"] = {"release": old["release"], "revision": old["revision"], "serverSha256": old["serverSha256"],
                              "publication": old_native["publication"]}
        check(old_tracks.keys() == tracks.keys(), "Deck marks changed")
        report["changedFromBaseline"] = {
            "fullFrameRows": differences(old["frames"], data["frames"]),
            "staticControls": differences(old["staticControls"], data["staticControls"]),
            "completeDeckTracks": sum(old_tracks[key] != points for key, points in tracks.items()),
            "signedRouteGroups": sum(old_routes[key] != routes[key] for key in ROUTE_FIELDS),
        }
    (sealed / f"{phase}-c1-delivery.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
    check(not any(report.get("changedFromBaseline", {}).values()), "Publication comparison differed")
    print(data["release"], data["revision"], report["frames"], "frames;", report["nativeShots"], "accepted native pulses")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("release")
    parser.add_argument("--repo", type=Path, help="ARDA checkout, when running this source outside it")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    repo = args.repo.resolve() if args.repo else next((p for p in source.parents if (p / "game/qa/RosevaultStep/run.py").is_file()), None)
    check(repo is not None, "Supply --repo to select the ARDA checkout")
    pub, out = args.publication.resolve(), args.output.resolve()
    check(out != pub and pub not in out.parents, "Output must be outside the publication")
    if args.phase == "after":
        check((out / "sealed/before-c1-delivery.json").is_file(), "Run before first, with the same output directory")
    out.mkdir(parents=True, exist_ok=True)
    phase = args.phase
    subprocess.run([sys.executable, repo / "game/qa/RosevaultStep/run.py", phase, pub, out / "native", args.release], check=True)
    subprocess.run(["node", source / "c1-delivery.mjs", pub, out / "native" / f"{phase}-frames.json",
                    out / f"{phase}-frames.json"], check=True)
    binary = out / f"{phase}-bin"
    subprocess.run(["dotnet", "build", source / "StationRoutes.csproj", "-c", "Release",
                    "--artifacts-path", out / f"{phase}-compiler", "-o", binary,
                    f"-p:GameDir={pub}", f"-p:QaDir={repo / 'game/qa/BotNavigationChecks'}", "-v:q"], check=True)
    subprocess.run(["dotnet", binary / "BotNavigationChecks.dll", pub, out / f"{phase}-routes.json",
                    out / f"{phase}-tracks.json"], cwd=repo, check=True)
    seal(phase, repo, out)


if __name__ == "__main__":
    main()
