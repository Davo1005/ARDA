"""Verify the prior Opal archive and isolate the one-tick camera opening."""
import json
import subprocess

from run import check, read
from trim_navigation import QA, file_hash


def compact(result, builds):
    reference = QA.parents[1] / "verification/arda-worlds/rivetline"
    prior = reference / "native/rivetline-navigation.json"
    poses = reference / "motion/edge-poses.json.gz"
    archive = read(prior)
    baseline, current = result["builds"]
    geometry = current["geometry"]
    check(geometry == archive["builds"][1]["geometry"], "same 135 light contacts and native shots")
    check(result["projectedContactsSha256"] == archive["projectedContactsSha256"] ==
          file_hash(reference / "native/rivetline-edges.json"), "signed crossing points")
    for key in ("fingerprints", "guide", "shots", "windows", "movement", "movingSight"):
        check(result[key] == archive[key], "Rivetline " + key)
    # Keep the complete historical ledgers in one place. Pair the fresh
    # bot-room observations and movement counts with the signed digests.
    for trial, (_, _, publication) in zip((baseline, current), builds, strict=True):
        trial.pop("geometry")
        trial["rendererSha256"] = file_hash(publication / "wwwroot/world-renderer.js")
    result["reference"] = dict(report=prior.as_posix(), sha256=file_hash(prior),
                               poses=poses.as_posix(), posesSha256=file_hash(poses))
    result["projectedContacts"] = (reference / "native/rivetline-edges.json").as_posix()
    result["checks"] = dict(guideShots=result["shots"]["acceptedShots"],
                            guideShotSha256=result["shots"]["sha256"],
                            cornerShots=geometry["edgeShots"]["accepted"],
                            cornerShotSha256=geometry["edgeShots"]["shotSha256"],
                            cornerTraces=geometry["edgeShots"]["traces"],
                            cornerTraceSha256=geometry["edgeShots"]["replaySha256"],
                            projectionSha256=geometry["survey"]["projectedSha256"])
    result.pop("shots")
    for k in ("moving", "held"):
        rows = geometry[k]
        result[k] = {field: rows[field] for field in (
            "segments", "clear", "reportedStaticOnClear", "staticStops", "emptyStops", "byBlock", "rivetline")}

    def projection(publication, samples):
        cmd = ["node", QA / "prismline.mjs", publication, poses, str(samples)]
        data = json.loads(subprocess.check_output(cmd))
        raster = data.pop("raster")
        check(raster["disagreements"] == 0 and raster["samples"] == samples and raster["trials"] == 12,
              "each raw depth contribution matches the geometric actor mask")
        return data, raster

    before, baseline["raster"] = projection(builds[0][2], 1)
    after, current["raster"] = projection(builds[1][2], 3)
    check(before == after, "same rig and world projections on both builds")
    cameras = {(f["seat"], f["tick"]): f for f in after["frames"]}
    check(len(cameras) == 6, "two directions on three ticks")
    opening = cameras["c6", 389]
    check(opening["rows"][0]["nearest"] == after["screenIDs"], "centre rays land on opposite screens")
    [(lo, hi)] = opening["rows"][0]["gaps"]
    check(319.5 < lo < 319+5/6 < 320+1/6 < hi < 320.5, "open subpixel interval")
    for f in cameras.values():
        for rig in ("equipped", "unequipped"):
            for mode in after["profiles"]:
                q = f[rig][mode]
                check(sum(q["columns"]) == q["unoccluded"] and
                      q["unoccluded"] + sum(q["obscured"].values()) == q["projected"]
                      and q["pixels"] <= q["unoccluded"] <= q["throughTwoScreens"], "rig ray counts")
    for build, key in ((baseline, "centre"), (current, "prismline")):
        visible = sum(f[rig][key]["unoccluded"] for f in after["frames"] for rig in ("equipped", "unequipped"))
        check(build["raster"]["visible"] == visible, "all expected visible surfaces")
    for rig in ("equipped", "unequipped"):
        check(opening[rig]["centre"]["throughTwoScreens"] == 0, "the two screens suffice")
        check(opening[rig]["prismline"]["pixels"] == 24 and cameras["a7", 389][rig]["prismline"]["pixels"] == 42,
              "open sight in both directions")
    check([cameras["c6", t]["equipped"]["prismline"]["pixels"] for t in (388, 389, 390)] == [34, 24, 0],
          "approach, opening and closure")
    after["method"] = (
        "For the archived 20 Hz presentation at native aim, both assignments have identical cameras and actors. "
        "Use the published joint buffers, transforms, equipped and unequipped rivals, and dressed world. "
        "Intersect rays from the eye near plane through the rig with both sides of each triangle. Each rig ray "
        "has its own depth comparison. Projected counts include all rig hits before testing blockers, pixels "
        "count locations with at least one unoccluded sample. ThroughTwoScreens repeats the occlusion test "
        "with only the two named meshes. Rows bracket clear spans to the actor depth in columns 318 to 324. "
        "Nearest lists the occluders at x=319.5 and 320.5. Columns count visible rays by horizontal sample. "
        "For each build compare the full software depth mask against the corresponding rays. Only the focus "
        "area has additional samples. A rig sample contributes when its depth is nearer than the static scene. "
        "These counts exclude shadows, overlays and first-person "
        "equipment. A partial silhouette at 388 or 390 leaves the torso pulse blocked. See windows.C6/A7.")
    result["camera"] = after
