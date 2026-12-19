"""Replay single- and two-mover Rosevault room snapshots against a published ARDA server/client."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def actor(row, field, seat):
    return next(a for a in row[field] if a["id"] == seat)


def analyse(rows):
    selected = rows[0]["schedule"]["selectedSourceTick"]
    result = {}
    for policy, whole, isolated in (("delayed","delayedActors","isolatedDelayedActors"),
                                    ("omitted","omittedActors","isolatedOmittedActors")):
        position_ticks, gait_ticks = [], []
        distances = []
        for row in rows:
            tick = row["tick"]
            receipt = row["schedule"][policy]
            if tick == selected:
                assert not receipt["receivedNow"] and receipt["sourceTick"] == selected - 3
            if tick == selected + 2:
                assert receipt["receivedNow"] == (policy == "delayed")
                assert receipt["sourceTick"] == (selected if policy == "delayed" else selected - 3)
                if policy == "delayed":
                    assert math.isclose(receipt["receiveMs"] - receipt["captureMs"], 1000 / 30)
            if tick == selected + 3:
                assert receipt["receivedNow"] and receipt["sourceAgeTicks"] == 0
            differences = [a["id"] for a,b in zip(row[whole],row[isolated],strict=True) if a != b]
            assert set(differences) <= {"c3"} and len(row[whole]) == 16
            assert actor(row,isolated,"c3") == actor(row,"renderActors","c3")
            a,b = actor(row,whole,"c3"), actor(row,isolated,"c3")
            distance = math.hypot(a["x"]-b["x"], a["z"]-b["z"])
            distances.append(distance)
            if distance > 1e-8:
                position_ticks.append(tick)
            if abs(math.remainder(a["walkPhase"]-b["walkPhase"], 2*math.pi)) > 1e-8 or abs(a["walkAmount"]-b["walkAmount"]) > 1e-8:
                gait_ticks.append(tick)
        changed_ticks = sorted(set(position_ticks) | set(gait_ticks))
        assert changed_ticks and max(distances) > .01
        result[policy] = {"firstC3PresentationDifferenceTick": changed_ticks[0],
                          "lastC3PresentationDifferenceTick": changed_ticks[-1],
                          "c3PositionDifferenceTicks": position_ticks, "c3GaitDifferenceTicks": gait_ticks,
                          "absoluteToleranceMetresRadiansAndNormalizedGait": 1e-8,
                          "maxC3PositionDifferenceMetres": max(distances)}
    late = rows[selected + 2]["schedule"]["delayed"]
    return {"side": rows[0]["side"], "posture": rows[0]["posture"], "selectedSourceTick": selected,
            "delayedCaptureMs": late["captureMs"], "delayedReceiveMs": late["receiveMs"],
            "completeRosterReceiptsDuringDisplayedTicks": {
                mode: sum(r["schedule"][mode]["receivedNow"] for r in rows) for mode in ("ideal","delayed","omitted")
            }, **result}


def seal(phase, pub, out, bundle):
    data = read(bundle)
    control = read(out / "single/sealed" / f"{phase}-c1-delivery.json")
    original = read(out / "single/sealed" / control["framesFile"])
    archive = Path(__file__).resolve().parents[2] / "verification/arda-worlds/lastpost/after-c1-delivery-frames.json.gz"
    signed = read(archive)
    assert original["frames"] == signed["frames"] and original["staticControls"] == signed["staticControls"]
    assert data["revision"] == control["revision"]
    assert data["serverSha256"] == control["serverSha256"] == digest((pub / "PrismYard.Server.dll").read_bytes())
    rows = data["frames"]
    assert len(rows) == 248
    shots = [s for r in rows for s in (r["shot"], *r["controls"].values())]
    assert all(s["accepted"] and s["sequenceAfter"] == s["sequenceBefore"] + 1 for s in shots)
    assert all(r["shot"]["recipient"] == "a3" and r["shot"]["damage"] == 50 for r in rows)
    points = [actor(r,"actors","c3") for r in rows]
    minimum_separation = min(math.hypot(actor(r,"actors","c1")["x"] - a["x"],
                                        actor(r,"actors","c1")["z"] - a["z"]) for r,a in zip(rows,points))
    assert minimum_separation > .9 and all(a["grounded"] and a["wallContactSequence"] == 0 for a in points)
    summary = {"release": data["release"], "mapRevision": data["revision"], "serverSha256": data["serverSha256"],
               "publication": control["publication"], "frames": len(rows), "framesFile": bundle.name,
               "compressedSha256": digest(bundle.read_bytes()), "clock": data["delivery"],
               "originalSingleMoverShots": control["nativeShots"], "singleMoverOutcomes": control["actualRecipientAndDamage"],
               "lastpostOriginalFullFrameRowsMatched": len(signed["frames"]),
               "lastpostOriginalStaticControlsMatched": len(signed["staticControls"]),
               "originalPoseAndControlDifferencesFromSidelight": control["signedSidelightDifferences"],
               "twoMoverShots": len(shots), "twoMoverOutcomes": dict(Counter(f"{s['recipient'] or 'miss'}/{s['damage']}" for s in shots)),
               "allOccupiedShotsAtA7DamagedStandingA3": len(rows), "routes": control["routes"],
               "secondMover": {"seat":"c3", "startXZ":[points[0]["x"],points[0]["z"]], "endXZ":[points[30]["x"],points[30]["z"]],
                               "minimumDistanceToC1":minimum_separation},
               "series":[analyse([r for r in rows if (r["side"],r["posture"])==(side,stance)])
                         for side in ("left","right") for stance in ("SS","SC","CS","CC")],
               "scope":"Local authoritative GameRoom states emitted to the shooter's outbox, with controlled 60 Hz render arrival times. This exercises the published RemotePlayers.observe and sample calls without an actual network or physical handset. Colour and visible body pixels use a separate renderer fixture."}
    if phase == "after":
        previous = read(out / "sealed/before-frames.json.gz")
        summary["baselineRevision"] = previous["revision"]
        fields = ("camera","actors","shot","controls","schedule","renderActors","delayedActors",
                  "omittedActors","isolatedDelayedActors","isolatedOmittedActors")
        changes = {f:sum(a[f] != b[f] for a,b in zip(rows,previous["frames"],strict=True)) for f in fields}
        changes["allFrameRows"] = sum(a != b for a,b in zip(rows,previous["frames"],strict=True))
        summary["differences"] = changes
    path = out / f"sealed/{phase}-room-snapshot.json"
    path.write_bytes((json.dumps(summary,indent=2)+"\n").encode())
    assert not any(summary.get("differences",{}).values())
    print(data["release"], data["revision"], len(rows), "complete-roster frames;", len(shots), "two-mover pulses")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before","after"))
    parser.add_argument("publication",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("label")
    args = parser.parse_args()
    pub, out, phase = args.publication.resolve(), args.output.resolve(), args.phase
    if out == pub or pub in out.parents:
        parser.error("Use an output directory outside the publication.")
    source = Path(__file__).resolve().parent
    delivery = source.parent / "RosevaultDelivery/run.py"
    out.mkdir(exist_ok=True,parents=True)
    (out / "sealed").mkdir(exist_ok=True)
    subprocess.run([sys.executable,delivery,phase,pub,out/"single",args.label],check=True)
    binary = out / (phase+"-bin")
    subprocess.run(["dotnet","build",source/"Snapshot.csproj","-c","Release","--artifacts-path",out/(phase+"-compiler"),
                    "-o",binary,f"-p:GameDir={pub}","-v:q"],check=True)
    wire = out / (phase+"-wire.json")
    subprocess.run(["dotnet",binary/"BotNavigationChecks.dll",pub,wire],check=True)
    bundle = out / f"sealed/{phase}-frames.json.gz"
    subprocess.run(["node",source/"room-delivery.mjs",pub,wire,out/f"single/{phase}-frames.json",bundle],check=True)
    seal(phase,pub,out,bundle)


if __name__ == "__main__":
    main()
