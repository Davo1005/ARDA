"""Compare native Kestrel C7/A6 approach poses and moving rivals on both sides of three rescue installations."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import gzip
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from coalclay_motion_check import MODES, OPEN, SAMPLE, load, probe_path, write
from flaskline_check import onset, original, read_query


@dataclass(frozen=True)
class ArrivalScenario:
    world: str
    release: str
    contact_name: str
    cyan_id: str
    amber_id: str
    photo_ticks: frozenset[int]
    equipment_description: str
    photograph_reentries: bool = False


KESTREL = ArrivalScenario(
    "kestrel-cableway",
    "lampline",
    "kestrel",
    "c7",
    "a6",
    frozenset((0, 5, 6, 7, 8)),
    "the gondola radio, machine lens and rescue cases",
)
GAIT = """async frames => {
    const {RivalMotion} = await import('/rival-motion.js');
    const motion = new RivalMotion();
    return frames.map(({tick, actor}) => {
        const time = 4500 + tick * 1000 / 60;
        if (tick % 3 === 0) motion.observe(actor,time);
        return motion.sample(time);
    });
}"""


def native(publication, work, label, scenario=KESTREL):
    project = Path(__file__).resolve().parent / "LamplineMotion" / "LamplineMotion.csproj"
    binary = work / (label + "-bin")
    subprocess.run(
        [
            "dotnet",
            "build",
            str(project),
            "-p:ArenaPublication=" + str(publication.resolve()),
            "--artifacts-path",
            str(work / ("build-" + label)),
            "-o",
            str(binary),
            "--nologo",
            "-v:q",
        ],
        check=True,
    )
    subprocess.run(
        [
            "dotnet",
            str(binary / "BotNavigationChecks.dll"),
            str(publication.resolve()),
            str(work / (label + "-equipment.json")),
            scenario.world,
        ],
        check=True,
    )


def actor(raw):
    return {**raw, "modelId": raw["model"], "pulseSequence": 0, "wallContactSequence": 0}


def query(camera, target, tick):
    return dict(camera=camera, actors=[target], target=target["id"], timeMs=4500 + 1000 * tick / 60)


def make_cases(page, contact, equipment, scenario=KESTREL):
    seats = (
        ("cyan", scenario.cyan_id, "amber", "cyanToAmber"),
        ("amber", scenario.amber_id, "cyan", "amberToCyan"),
    )
    inputs, labels, pictures = {}, {}, set()
    for assignment in contact["assignments"]:
        name = scenario.cyan_id + assignment["cyanMark"] + "-" + scenario.amber_id + assignment["amberMark"]
        samples = assignment["samples"]
        if [r["tick"] for r in samples] != list(range(61)):
            raise ValueError("Expected every native frame 0 through 60.")
        for team, id_, other, direction in seats:
            poses = [actor(r[other]) for r in samples]
            presentation = page.evaluate(GAIT, [dict(tick=t, actor=p) for t, p in enumerate(poses)])
            pulse = onset([r[direction]["pulseReaches"] for r in samples])["windows"]
            # Preserve the closing window as well as initial opening frames.
            end = next((stop for start, stop in pulse if stop < 60), None)
            extra = {end, end + 1} if end is not None else {30, 60}
            for tick, (row, target, remote) in enumerate(zip(samples, poses, presentation, strict=True)):
                observer = actor(row[team])
                ray = row[direction]
                if observer["id"] != id_ or observer["crouching"] or observer["modelId"] != "fitter":
                    raise ValueError("Unexpected native Racer identity or posture.")
                bearing = math.atan2(target["x"] - observer["x"], target["z"] - observer["z"])
                if abs(math.remainder(bearing - ray["aimYaw"], 2 * math.pi)) > 1e-10:
                    raise ValueError("Camera differs from native centred aim.")
                for framing, yaw in [("aim", ray["aimYaw"]), ("travel", observer["yaw"])]:
                    for model, rendered in [
                        ("20Hz", remote),
                        ("native", {**remote, **{f: target[f] for f in ("x", "y", "z", "yaw")}}),
                    ]:
                        key = f"{name}/{id_}/{framing}/{model}/{tick}"
                        inputs[key] = query({**observer, "yaw": yaw}, rendered, tick)
                        labels[key] = dict(
                            tick=tick, site="race", sight=ray["torsoSight"], pulse=ray["pulseReaches"]
                        )
                        if model == "20Hz" and tick in scenario.photo_ticks | extra:
                            pictures.add(key)
    for route in equipment["routes"]:
        seq = route["samples"]
        sampled = page.evaluate(GAIT, [dict(tick=r["tick"], actor=r["actor"]) for r in seq])
        prefix = "/".join([route["site"], route["face"], route["posture"]])
        if route.get("returning"):
            prefix += "/return"
        for row, animated in zip(seq, sampled, strict=True):
            if not row["measure"]:
                continue
            # The clearance trial uses native feet at each mark and the release rendererâ€™s gait.
            target = {**animated, **row["actor"]}
            key = prefix + "/" + str(row["tick"])
            inputs[key] = query(row["camera"], target, row["tick"])
            labels[key] = dict(tick=row["tick"], site=route["site"], pulse=row["pulse"])
    return inputs, labels, pictures


def capture(url, work, label, mode, photos_only=False, scenario=KESTREL):
    native_pose = load(work / (label + "-equipment.json"))
    contact = load(work / (label + "-contact.json"))
    if contact["mapRevision"] != native_pose["revision"] or contact["tickRate"] != 60:
        raise ValueError("Mismatched native fixtures.")
    root = work / label / mode
    root.mkdir(exist_ok=True, parents=True)
    width, height, smooth = MODES[mode]
    with sync_playwright() as pw, pw.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader", "--mute-audio"]
    ) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        if page.evaluate(OPEN.replace("gyumri", scenario.world)) != native_pose["revision"]:
            raise ValueError("Browser and native map revisions differ.")
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        inputs, labels, pictures = make_cases(page, contact, native_pose, scenario)
        if photos_only:
            cached = load(root / "samples.json")
            if cached["revision"] != native_pose["revision"] or cached["labels"] != labels:
                raise ValueError("Photos must use the matching measured revision and camera labels.")
            observations = cached["observations"]
        else:
            observations = {}
            keys = list(inputs)
            for i in range(0, len(keys), 18):
                ks = keys[i : i + 18]
                observations.update(zip(ks, read_query(page, [inputs[k] for k in ks]), strict=True))
        for group in {key.rsplit("/", 1)[0] for key in inputs if "/20Hz/" in key}:
            first = next((tick for tick in range(61) if observations[f"{group}/{tick}"]["onBody"]), None)
            if scenario.photograph_reentries:
                for t in range(1, 61):
                    if bool(observations[f"{group}/{t}"]["onBody"]) != bool(
                        observations[f"{group}/{t-1}"]["onBody"]
                    ):
                        pictures.update((f"{group}/{t-1}", f"{group}/{t}"))
            if first is not None:
                pictures.update(f"{group}/{tick}" for tick in (max(0, first - 1), first))
        # Select actual partial silhouettes on every equipment face, in both target stances.
        for site in (s["id"] for s in native_pose["sites"]):
            prefixes = {
                k.rsplit("/", 1)[0]
                for k, v in labels.items()
                if v["site"] == site and k.split("/")[2] in ("SS", "CC")
            }
            for prefix in prefixes:
                candidates = [
                    k
                    for k in inputs
                    if k.rsplit("/", 1)[0] == prefix
                    and 0 < observations[k]["body"] < observations[k]["unobstructed"]
                ]
                if not candidates:
                    raise ValueError("No partial equipment edge on " + prefix)
                pictures.add(
                    min(
                        candidates,
                        key=lambda k: abs(observations[k]["body"] / observations[k]["unobstructed"] - 0.5),
                    )
                )
        gallery = {}
        for k in sorted(pictures):
            if mode != "360-on":
                continue
            name = k.replace("/", "_") + ".png"
            q = inputs[k]
            original(page, q).save(root / name, compress_level=2)
            gallery[k] = dict(file=name, camera=q["camera"], actor=q["actors"][0])
    write(
        root / "samples.json",
        dict(revision=native_pose["revision"], observations=observations, labels=labels, gallery=gallery),
    )
    print(label, mode, len(observations), "complete", flush=True)


def archive(path, value):
    path.write_bytes(gzip.compress(json.dumps(value, separators=(",", ":")).encode(), mtime=0))


def seal(work, scenario=KESTREL):
    root = work / "sealed"
    photos = root / "photos"
    source = root / "source"
    fixtures = root / "inputs"
    for d in (photos, source, fixtures):
        d.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    for name in dict.fromkeys(
        (scenario.release + "_check.py", "lampline_check.py", "flaskline_check.py", "coalclay_motion_check.py")
    ):
        shutil.copyfile(here / name, source / name)
    shutil.copyfile(probe_path(), source / "probe.js")
    shutil.copytree(
        here / "LamplineMotion",
        source / "LamplineMotion",
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("bin", "obj"),
    )
    contacts = {e: load(work / (e + "-contact.json")) for e in ("before", "after")}
    equipment = {e: load(work / (e + "-equipment.json")) for e in contacts}
    if (
        contacts["before"]["assignments"] != contacts["after"]["assignments"]
        or equipment["before"]["routes"] != equipment["after"]["routes"]
    ):
        raise ValueError("Physical poses, signed lines or routes changed between publications.")
    for e in contacts:
        shutil.copyfile(work / (e + "-contact.json"), fixtures / (f"{e}-{scenario.contact_name}-contact.json"))
        archive(fixtures / (e + "-equipment.json.gz"), equipment[e])
    shots = {}
    for assignment in contacts["after"]["assignments"]:
        key = scenario.cyan_id + assignment["cyanMark"] + "-" + scenario.amber_id + assignment["amberMark"]
        for row in assignment["samples"]:
            if "duel" in row and "occupied" in row:
                for side, seat in [("cyan", scenario.cyan_id), ("amber", scenario.amber_id)]:
                    shots[key, seat, row["tick"]] = {
                        roster: row[roster][side + "Recipient"] for roster in ("duel", "occupied")
                    }
    all_samples = {}
    events = {}
    changed = []
    records = []
    totals = {}
    risks = []
    for mode in MODES:
        dirs = {e: work / e / mode for e in contacts}
        data = {e: load(d / "samples.json") for e, d in dirs.items()}
        baseline = data["before"]
        final = data["after"]
        a = final["observations"]
        b = baseline["observations"]
        if a.keys() != b.keys() or baseline["labels"] != final["labels"]:
            raise ValueError("Mismatched case keys or aims.")
        all_samples[mode] = {}
        events[mode] = {}
        totals[mode] = {}
        for k, new in a.items():
            old = b[k]
            info = final["labels"][k]
            site = info["site"]
            counts = totals[mode].setdefault(site, dict(samples=0, offscreen=0, covered=0, partial=0, clear=0))
            counts["samples"] += 1
            counts[
                (
                    "offscreen"
                    if new["unobstructed"] == 0
                    else (
                        "covered"
                        if new["body"] == 0
                        else "clear" if new["body"] == new["unobstructed"] else "partial"
                    )
                )
            ] += 1
            fields = [f for f in ("bodyHash", "colourSupportHash", "colourDeltaHash") if old[f] != new[f]]
            if fields:
                changed.append(
                    dict(
                        mode=mode,
                        key=k,
                        fields=fields,
                        body=[old["body"], new["body"]],
                        onBody=[old["onBody"], new["onBody"]],
                    )
                )
            if old["bodyHash"] != new["bodyHash"] or (old["onBody"] and not new["onBody"]):
                risks.append([mode, k])
            all_samples[mode][k] = dict(**info, before=old, after=new)
            if shots and site == "race":
                assignment, seat = k.split("/")[:2]
                all_samples[mode][k]["recipients"] = shots[assignment, seat, info["tick"]]
        for group in sorted({k.rsplit("/", 1)[0] for k in a if final["labels"][k]["site"] == "race"}):
            seq = [all_samples[mode][group + "/" + str(t)] for t in range(61)]
            events[mode][group] = dict(
                nativeSight=onset([r["sight"] for r in seq]),
                nativePulse=onset([r["pulse"] for r in seq]),
                before=onset([r["before"]["onBody"] for r in seq]),
                after=onset([r["after"]["onBody"] for r in seq]),
                visible=[r["after"]["onBody"] for r in seq],
            )
            if shots:
                events[mode][group]["actualDamage"] = {
                    roster: onset([r["recipients"][roster] is not None for r in seq])
                    for roster in ("duel", "occupied")
                }
        for k, item in final["gallery"].items():
            if k not in baseline["gallery"]:
                raise RuntimeError("The paired edge-photo selection changed at " + k)
            files = {}
            box = a[k]["box"]
            for e, d in dirs.items():
                photo = d / data[e]["gallery"][k]["file"]
                buf = photo.read_bytes()
                fname = "photos/full-" + hashlib.sha256(buf).hexdigest()[:20] + ".png"
                if not (root / fname).exists():
                    (root / fname).write_bytes(buf)
                files[e] = dict(full=fname)
                if box:
                    with Image.open(photo) as im:
                        x, y, w, h = box
                        rect = (
                            max(0, x - 6),
                            max(0, y - 6),
                            min(im.width, x + w + 6),
                            min(im.height, y + h + 6),
                        )
                        crop = im.crop(rect)
                        name = (
                            "photos/actor-"
                            + hashlib.sha256(crop.tobytes() + str(crop.size).encode()).hexdigest()[:20]
                            + ".png"
                        )
                        if not (root / name).exists():
                            crop.save(root / name)
                    files[e]["actor"] = dict(file=name, box=rect)
            with Image.open(root / files["before"]["full"]) as old_photo, Image.open(
                root / files["after"]["full"]
            ) as new_photo:
                delta = ImageChops.difference(old_photo, new_photo)
                changed_box = delta.getbbox()
                photo_change = (
                    sum(rgb != (0, 0, 0) for rgb in delta.crop(changed_box).getdata()) if changed_box else 0
                )
            records.append(
                dict(
                    changedNaturalPixels=photo_change,
                    changedNaturalBounds=changed_box,
                    mode=mode,
                    key=k,
                    **final["labels"][k],
                    camera=item["camera"],
                    actor=item["actor"],
                    box=box,
                    body=a[k]["body"],
                    onBody=a[k]["onBody"],
                    files=files,
                )
            )
    archive(fixtures / "samples.json.gz", all_samples)
    write(root / "photos.json", dict(records=records))
    receipt = dict(
        world=scenario.world,
        revisions={e: v["mapRevision"] for e, v in contacts.items()},
        serverHashes={e: v["serverSha256"] for e, v in equipment.items()},
        pairedComparisons=sum(sum(c["samples"] for c in m.values()) for m in totals.values()),
        totals=totals,
        race=events,
        changes=changed,
        changedBodyOrLostPlayer=risks,
        gallery="photos.json",
        samples="inputs/samples.json.gz",
        methods=[
            "The two native Fitter competitors supply 61 consecutive frames at 60 Hz. Each observer uses its true feet and either signed centre aim or the movement yaw. Remote feet come from the published RivalMotion, observing at 20 Hz, or from the actual native tick with the identical gait.",
            f"The separate Wayfinder rival crosses each side of {scenario.equipment_description} at 60 Hz. Each 25 cm band records authoritative feet and a stationary observer aimed at the rival. Opposite faces swap teams. All four observer/rival stance pairs use the native grounded movement integrator.",
            "Depth-tested target alpha excludes shadows. Natural actor colour compares a native frame with a matched body-suppressed frame retaining the boot shadow, counting changed RGB only on the body mask. Original full photographs and coordinate-preserving crops are lossless PNG.",
        ],
    )
    write(root / (scenario.release + "-sight.json"), receipt)
    print(
        "paired",
        receipt["pairedComparisons"],
        "changes",
        len(changed),
        "silhouette/visibility regressions",
        len(risks),
        "photos",
        len(records),
        flush=True,
    )
    if risks:
        raise RuntimeError("A player silhouette or previous on-body visibility changed.")


def main(scenario=KESTREL):
    ap = argparse.ArgumentParser(
        description="Compare the actual native routes and player silhouettes in " + scenario.world + "."
    )
    for name in ("before_url", "after_url"):
        ap.add_argument(name)
    for name in ("before_publication", "after_publication", "contact_dir", "work"):
        ap.add_argument(name, type=Path)
    ap.add_argument("--stage", choices=["all", "before", "after", "seal"], default="all")
    args = ap.parse_args()
    w = args.work.resolve()
    w.mkdir(parents=True, exist_ok=True)
    for label in ("before", "after"):
        if args.stage not in ("all", label):
            continue
        native(getattr(args, label + "_publication"), w, label, scenario)
        shutil.copyfile(
            args.contact_dir / (f"{label}-{scenario.contact_name}-contact.json"), w / (label + "-contact.json")
        )
        with ThreadPoolExecutor(3) as pool:
            list(
                pool.map(
                    lambda mode: capture(getattr(args, label + "_url"), w, label, mode, scenario=scenario),
                    MODES,
                )
            )
    if args.stage in ("seal", "all"):
        seal(w, scenario)


if __name__ == "__main__":
    main()
