"""Package the two Cinder Library publications and compare all Vellum controls.

Run with WORK after ParallaxArrivals and lantern_arrivals.mjs for each phase.
Capture both editions with vellum_visibility.py --stage before and --stage after,
using WORK/sealed as the ledger directory and WORK/motion as the capture directory.
"""
import argparse
import json
import shutil
from pathlib import Path

from skiff_arrivals import digest, load
from vellum_visibility import VELLUM
from wildleaf_visibility import seal


def keep(key):
    site, side, view, tick, *_ = key.split("/")
    if site in ("books", "index", "reader", "slot"):
        return (side, view) in {("north", "SS"), ("south", "CC"), ("east", "SS"), ("west", "CC")}
    return view == "aim" and (site, tick) in {
        ("c6-a8-ab", "202"), ("c6-a8-ab", "221"), ("c6-a8-ba", "281"), ("c6-a8-ba", "299")
    }


def package(root):
    raw, motion, out = root / "sealed", root / "motion", root / "delivery"
    seal(motion, VELLUM)
    source = motion / "sealed"
    gallery, native = out / "motion", out / "native"
    report = load(source / "vellum-sight.json")
    if report["pairedComparisons"] != 18150 or report["changes"] or report["alphaOrLostPlayer"]:
        raise ValueError("Unexpected Cinder mask or on-body colour change.")
    comparison = load(raw / "comparison.json")
    names = ["comparison.json"]
    for edition, pub in zip(("before", "after"), comparison["publications"], strict=True):
        prefix = edition + "-cinder-"
        signed = load(raw / (prefix + "readability-summary.json"))
        static = load(raw / (prefix + "static.json"))
        assert signed["accepted"] == 368 and signed["totals"] == {"c5": 36, "none": 332}
        assert len(static["trials"]) == 636 and sum(t["damage"] > 0 for t in static["trials"]) == 540
        assert signed["feedSha256"] == digest(raw / (prefix + "readability.json"))
        assert signed["nativeSha256"] == digest(root / (edition + "-native.json"))
        assert signed["serverSha256"] == pub["serverSha256"] == static["serverSha256"] == report["builds"][edition]["serverSha256"]
        assert signed["mapRevision"] == pub["mapRevision"] == static["revision"] == report["builds"][edition]["revision"]
        names.extend(prefix + suffix + ".json" for suffix in ("returns", "static", "readability-summary"))
    native.mkdir(parents=True, exist_ok=True)
    for name in names:
        shutil.copyfile(raw / name, native / name)

    # Hash the source pairs before keeping a small, shared selection.
    (gallery / "photos").mkdir(parents=True, exist_ok=True)
    photos = report.pop("photos")
    assert len(photos) == 72
    report["pairedPhotoSha256"], report["photos"] = {}, []
    for row in photos:
        key = row["key"]
        before, after = (motion / phase / row["mode"] / (key.replace("/", "-") + ".png")
                         for phase in ("before", "after"))
        if row["changed"] or digest(before) != digest(after):
            raise ValueError(f"Different frames at {key}")
        report["pairedPhotoSha256"][key] = digest(after)
        if keep(key):
            report["photos"].append(row)
            for name in set(row["files"].values()):
                assert digest(source / name) == digest(after)
                shutil.copyfile(source / name, gallery / name)
    for archive in ("inputs", "samples"):
        name = report[archive]["file"]
        assert digest(source / name) == report[archive]["sha256"]
        shutil.copyfile(source / name, gallery / name)
    report["methods"].append("The 72 paired frames match byte for byte. Digests cover every pair. The gallery retains one witness per selected pair.")
    (gallery / "nightfold-sight.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(report['photos'])} paired photos and {report['pairedComparisons']} measurements.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    package(parser.parse_args().work.resolve())
