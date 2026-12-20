"""Package the paired Skiff checks without duplicating the full Tideprint gallery.

Run from the repository root with WORK, the common root for ParallaxArrivals
and skiff_arrivals.mjs. Use WORK/motion for tideprint_visibility.py. Run both
editions with --stage before and --stage after, then call this script.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

from tideprint_visibility import seal


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select_photo(key):
    site, seat, view, number, *_ = key.split("/")
    if site in ("conveyor", "incline", "landing", "locker", "drain", "return"):
        return (seat, view) in (("east", "SS"), ("west", "CC"), ("north", "SS"), ("south", "CC"))
    return view == "aim" and (
        (site == "c7-a3-ab" and number == "164") or
        (site == "c2-a4-ba" and number == "83") or
        (site == "c2-a4-ab" and number == "445")
    )


def package(root):
    raw = root / "sealed"
    motion = root / "motion"
    seal(motion)
    source = motion / "sealed"
    out = root / "delivery"
    gallery = out / "motion"
    (gallery / "photos").mkdir(parents=True, exist_ok=True)
    (out / "native").mkdir(parents=True, exist_ok=True)

    report = load(source / "tideprint-sight.json")
    if report["pairedComparisons"] != 34248 or report["changes"] or report["alphaOrLostPlayer"]:
        raise ValueError("Unexpected Saffron mask or on-body colour change.")
    comparison = load(raw / "comparison.json")
    names = ["comparison.json"]
    for edition, pub in zip(("before", "after"), comparison["publications"], strict=True):
        prefix = edition + "-saffron-"
        signed = load(raw / (prefix + "readability-summary.json"))
        assert signed["accepted"] == 230 and signed["totals"] == {"c5": 90, "none": 140}
        assert signed["feedSha256"] == digest(raw / (prefix + "readability.json"))
        assert signed["nativeSha256"] == digest(root / (edition + "-native.json"))
        assert signed["serverSha256"] == pub["serverSha256"] == report["builds"][edition]["serverSha256"]
        assert signed["mapRevision"] == pub["mapRevision"] == report["builds"][edition]["revision"]
        names.extend([prefix + "returns.json", prefix + "readability-summary.json"])
    for name in names:
        shutil.copyfile(raw / name, out / "native" / name)

    # Keep all 34,248 measurements, and the hashes of all 96 matched images.
    # Retain one PNG per selected pair only when the two files are identical.
    readings = report.pop("photos")
    assert len(readings) == 96
    report["pairedPhotoSha256"] = {}
    report["photos"] = []
    for photo in readings:
        key = photo["key"]
        before, after = (motion / phase / photo["mode"] / (key.replace("/", "-") + ".png")
                         for phase in ("before", "after"))
        if photo["changed"] or digest(before) != digest(after):
            raise ValueError(f"Different frames at {key}")
        report["pairedPhotoSha256"][key] = digest(after)
        if select_photo(key):
            report["photos"].append(photo)
            for name in set(photo["files"].values()):
                assert digest(source / name) == digest(after)
                shutil.copyfile(source / name, gallery / name)
    for archive in ("inputs", "samples"):
        name = report[archive]["file"]
        assert digest(source / name) == report[archive]["sha256"]
        shutil.copyfile(source / name, gallery / name)
    report["methods"].append("All 96 photo pairs matched byte for byte. The gallery keeps both directions at each selected site and the digest of each source pair.")
    (gallery / "skiff-sight.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Packaged {len(report['photos'])} paired photos and {report['pairedComparisons']} readings.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    package(parser.parse_args().work.resolve())
