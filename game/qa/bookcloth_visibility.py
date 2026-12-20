"""Bookcloth controls on both original surveys.

Run Vellum and Tideprint --stage before, then bookcloth_edges.mjs, then this
module for each world. Keep their mask, floor, stance and gait checks. For any
difference, isolate only the new faces appended to the existing decoration.
"""
import argparse
import json
from pathlib import Path
import shutil

import tideprint_visibility as saffron
import wildleaf_visibility as cinder
from lampline_check import write
from skiff_arrivals import digest, load, select_photo
from lantern_arrivals import keep
from sunletter_visibility import measure
from vellum_visibility import VELLUM


def isolate(page, controls, dest, *_):
    """Restore exactly the old geometry, then verify production values again."""
    root = dest.parents[2]
    meta = load(root / "sealed" / "edge-hits.json")
    data = meta["delta"]
    page.evaluate("""({world, delta}) => {
      const scene = view.scene;
      const original = scene.meshes.find(m=>m.id===delta.mesh);
      if(!original?.decoration || original.faces.length !== delta.after)
        throw Error("Unrecognized bookcloth geometry");
      const meshes=scene.meshes.map(m=>m===original ? {...m,faces:m.faces.slice(0,delta.before)} : m);
      view.depot.setScene({...scene,meshes},world);
    }""", dict(world=meta["world"], delta=data))
    poses = {k: v[0] for k, v in controls.items()}
    hidden = measure(page, poses)
    page.evaluate("world=>view.depot.setScene(view.scene,world)", meta["world"])
    restored = measure(page, poses)
    failures = [k for k, (_, old, new) in controls.items() if hidden[k] != old or restored[k] != new]
    print(dest.name, len(poses), "changes", len(failures), "unexplained", flush=True)
    write(dest / "controls.json", dict(faces=data["added"], changes=len(controls), failures=failures))


def review_pixels(motion, report):
    """Compare the complete failed mask list, preserving every entry."""
    review = load(motion / "edge-pixels.json")
    assert review["mapRevision"] == report["builds"]["after"]["revision"]
    modes = review["modes"]
    assert sum(row["compared"] for row in modes.values()) == report["pairedComparisons"]
    actual = sorted([mode, key] for mode, data in modes.items() for key in data["masks"])
    assert actual and actual == sorted(report["alphaOrLostPlayer"])
    for mode, row in modes.items():
        assert not row["visibleFlagsChanged"]
        assert not row["full"]["disappeared"] and not row["withoutProp"]["disappeared"]
        assert all(a == b for path in row["windows"].values() for a, b in path.values())
        control = report["background"][mode]
        assert not control["failures"] and control["changes"] == row["changes"]
    report["verdicts"] = dict(strictMaskParity="failed", strictDifferences=len(actual),
        measuredVisibility="passed", details="edge-pixels.json",
        limits="Small silhouette differences remain. Visibility checks cover sampled frequencies and poses only.")
    return review


def package(folder, world, edge_review=False):
    raw, motion, out = folder / "sealed", folder / "motion", folder / "delivery"
    source = motion / "sealed"
    gallery, native = out / "motion", out / "native"
    library = world == "cinder"
    if not edge_review:
        if library:
            cinder.seal(motion, VELLUM)
        else:
            saffron.seal(motion)
    report = load(source / ("vellum-sight.json" if library else "tideprint-sight.json"))
    assert report["pairedComparisons"] == (18150 if library else 34248)
    if edge_review:
        review = review_pixels(motion, report)
        write(gallery / "edge-pixels.json", review)
    else:
        assert not report["alphaOrLostPlayer"]
    paired = load(raw / "comparison.json")["publications"]
    names = ["comparison.json", "edge-hits.json"]
    for edition, pub in zip(("before", "after"), paired, strict=True):
        stem = f"{edition}-{world}-"
        signed = load(raw / (stem + "readability-summary.json"))
        build = report["builds"][edition]
        assert build["revision"] == pub["mapRevision"] == signed["mapRevision"]
        assert build["serverSha256"] == pub["serverSha256"] == signed["serverSha256"]
        assert signed["feedSha256"] == digest(raw / (stem + "readability.json"))
        assert signed["nativeSha256"] == digest(folder / (edition + "-native.json"))
        assert signed["accepted"] == (368 if library else 230)
        assert signed["totals"] == ({"c5":36,"none":332} if library else {"c5":90,"none":140})
        assert len(signed["staticScene"]["unmarked"]) == ((16 if library else 6) if edition == "before" else 0)
        if library:
            saved = load(raw / (stem + "static.json"))
            assert saved["serverSha256"] == pub["serverSha256"] and saved["revision"] == pub["mapRevision"]
            assert len(saved["trials"]) == 636 and sum(t["damage"] > 0 for t in saved["trials"]) == 540
            names.append(stem + "static.json")
        names.extend([stem + "returns.json", stem + "readability-summary.json"])
    native.mkdir(parents=True, exist_ok=True)
    for name in names:
        shutil.copyfile(raw / name, native / name)

    (gallery / "photos").mkdir(parents=True, exist_ok=True)
    photos = report.pop("photos")
    assert len(photos) == (72 if library else 96)
    report["pairs"], report["photos"] = {}, []
    select = keep if library else select_photo
    for row in photos:
        key = row["key"]
        checks = {}
        for phase in ("before", "after"):
            capture = motion / phase / row["mode"] / (key.replace("/", "-") + ".png")
            checks[phase] = digest(capture)
            assert checks[phase] == digest(source / row["files"][phase])
        report["pairs"][key] = dict(**checks, changed=row["changed"], bounds=row["changedBounds"])
        if select(key):
            report["photos"].append(row)
            for name in set(row["files"].values()):
                shutil.copyfile(source / name, gallery / name)
    for archive in ("inputs", "samples"):
        name = report[archive]["file"]
        assert digest(source / name) == report[archive]["sha256"]
        shutil.copyfile(source / name, gallery / name)
    report["methods"][-1] = ("For each changed reading, hide only the newly appended faces, reproduce the old "
                             "measurement, then restore the candidate geometry and reproduce the new measurement.")
    report["methods"].append("Digests and difference bounds cover all pairs. The photo selection uses the same sample keys in both builds.")
    write(gallery / "bookcloth-sight.json", report)
    print(f"{world} saved {len(report['photos'])} pairs out of {len(photos)} captured.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("world", choices=("cinder", "saffron"))
    parser.add_argument("url")
    parser.add_argument("publication", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--seal-existing", action="store_true")
    parser.add_argument("--edge-review", action="store_true",
                        help="Package the strict failure with bookcloth_pixels.py visibility findings.")
    args = parser.parse_args()
    folder = args.work.resolve() / args.world
    if not (args.seal_existing or args.edge_review):
        # Only this test process uses the narrower knockout. The original
        # surveys retain their original controls on all other runs.
        lib = args.world == "cinder"
        runner = cinder if lib else saffron
        runner.isolate = isolate
        runner.run_build(args.url, folder / "sealed", args.publication, folder / "motion",
                         "after", *((VELLUM,) if lib else ()))
    package(folder, args.world, args.edge_review)
