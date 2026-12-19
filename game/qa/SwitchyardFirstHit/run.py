"""Check actual Switchyard pulses against the signed first-step disk and the east guard."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def seal(phase, publication, out):
    sealed = out / "sealed"
    source = Path(__file__).resolve().parent
    archive = source.parents[1] / "verification/arda-worlds/twinfare"
    report = read(out / (phase + "-cylinder.json"))
    step = read(sealed / (phase + "-switchyard-step.json"))
    prior = read(archive / "after-switchyard-step.json")
    frames = read(sealed / step["framesFile"])
    historic = read(archive / prior["framesFile"])
    assert frames["frames"] == historic["frames"] and frames["controls"] == historic["controls"]
    assert step["navigation"] == prior["navigation"] and step["damage"] == prior["damage"]
    assert report["revision"] == step["mapRevision"] and report["serverSha256"] == step["serverSha256"]
    assert report["serverSha256"] == hashlib.sha256((publication / "PrismYard.Server.dll").read_bytes()).hexdigest()

    stance = publication / "wwwroot/movement-stance.js"
    js = """const {eyeHeight} = await import(process.argv[1]);
console.log(JSON.stringify([false,true].map(crouching => eyeHeight({y:0,crouching}))));"""
    standing, crouched = json.loads(subprocess.check_output(
        ["node","--input-type=module","-e",js,stance.resolve().as_uri()],text=True))
    rows = report["rows"]
    for row in rows:
        posture = row["posture"]
        row["shooterRenderEyeY"] = row["groundY"] + (crouched if posture[0] == "C" else standing)
        row["targetRenderEyeY"] = row["targetFeetY"] + (crouched if posture[1] == "C" else standing)

    gallery = []
    for tick in range(4):
        key = f"c5/SS/{tick}"
        aperture = report["apertures"][key]
        group = [r for r in rows if r["apertureKey"] == key]
        gallery.append({
            "tick": tick, "cameraX": group[0]["sourceTorso"]["x"],
            "eastEdgeThresholdChordMm": aperture["eastChordThresholdMm"],
            "horizontalDiskAreaBeyondGuardPercent": aperture["horizontalDiskAreaFractionEastOfGuard"] * 100,
            "signedEastClearanceMm": {str(abs(r["offsetMm"])):r["guardEastClearanceMm"] for r in group},
        })
        for row in (r for r in rows if r["tick"] == tick):
            other = report["apertures"][row["apertureKey"]]
            assert abs(other["eastChordThresholdMm"] - aperture["eastChordThresholdMm"]) < 1e-8
            assert abs(row["guardEastClearanceMm"]-gallery[-1]["signedEastClearanceMm"][str(abs(row["offsetMm"]))]) < 1e-8
    report.update({
        "publication":step["publication"], "framesFile":step["framesFile"], "frameKey":["sh","posture","offsetMm","tick"],
        "nativeAndRenderPreviewRowsMatchedTwinfare":len(frames["frames"]), "compactControlsMatchedTwinfare":len(frames["controls"]),
        "allNativeRecipientsInFullStep":step["damage"]["allRecipients"], "navigation":step["navigation"],
        "diagnosticRecipients":dict(Counter(r["shot"]["recipient"] or "miss" for r in rows)),
        "sampledNativeLines":sum(a["sampledClear"]+a["sampledBlocked"] for a in report["apertures"].values()),
        "renderEyeModuleSha256":hashlib.sha256(stance.read_bytes()).hexdigest(), "gallery":gallery,
        "definitions":{
            "diskEntry":"First contact with the rival's horizontal scoring disk if the signed line reaches it. Consult firstBlocker and shot for what happened.",
            "targetDiskOffsetMm":"Signed perpendicular distance from the target centre to the shot line, positive camera-right. Target local axes use the target's actual yaw. Both signs of the historical mirrored tests reach world east.",
            "guardEastClearanceMm":"World X of the ray minus world X of the guard's outer face, measured at its nearer Z face. Positive means east of the guard. This is a local physical clearance in millimetres.",
            "horizontalDiskAreaFractionEastOfGuard":"Area in the horizontal disk east of its boundary line from source to the nearest outer corner, divided by πr². It measures ground-plane area, not visible character pixels or hit probability.",
            "sampledNativeLines":"Each of 32 shooter/stance/tick poses also checks WorldDefinition.TracePulse across 901 eastward-signed disk chords: integer mm −449 through +449, plus ±449.99. Native obstruction must agree with the analytical boundary on every sampled line.",
            "render":"Renderer and game pulses have different origins. Separate imagery compares the actual model and camera to these published disk, torso and guard data. No anatomical top/bottom is implied."}})
    if phase == "after":
        baseline = read(sealed / "before-first-hit.json")
        report["baselineRevision"] = baseline["revision"]
        report["changes"] = {"diagnosticRows":sum(a != b for a,b in zip(rows,baseline["rows"],strict=True))}
        report["changes"].update({k:int(report[k] != baseline[k]) for k in ("apertures","gallery","guard","navigation")})
    dest = sealed / (phase + "-first-hit.json")
    dest.write_bytes((json.dumps(report, separators=(",",":"),ensure_ascii=False) + "\n").encode())
    assert not any(report.get("changes",{}).values()), "Candidate differs. Inspect the receipt."
    print(report["release"],report["revision"],report["diagnosticRecipients"],report["sampledNativeLines"],"native traces")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before","after"))
    parser.add_argument("publication",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("label")
    args = parser.parse_args()
    phase,pub,out = args.phase,args.publication.resolve(),args.output.resolve()
    if out == pub or pub in out.parents:
        parser.error("Use an output directory outside the publication")
    source = Path(__file__).resolve().parent
    subprocess.run([sys.executable,source.parent/"SwitchyardStep/run.py",phase,pub,out,args.label],check=True)
    binary = out / (phase+"-hit-bin")
    subprocess.run(["dotnet","build",source/"FirstHit.csproj","-c","Release","--artifacts-path",out/(phase+"-hit-compiler"),
                    "-o",binary,f"-p:GameDir={pub}","-v:q"],check=True)
    subprocess.run(["dotnet",binary/"BotNavigationChecks.dll",pub,out/(phase+"-frames.json"),out/(phase+"-cylinder.json")],check=True)
    seal(phase,pub,out)


if __name__ == "__main__":
    main()
