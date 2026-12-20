"""Check Crossgrain against live Prismline, including every centre and extra depth sample.

Frozen actor poses and mask readings are verified from the release archives.
The larger legacy pass only needs to run on the new build.
"""
import argparse
import gzip
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from highbeam_visibility import archived
from lampline_check import load, write
from prismline_visibility import PREPARE, REFERENCE, builds, controls, prior_controls
from rivetline_edges import open_game

ARCHIVE = REFERENCE.parents[1] / "prismline/motion"


def reference():
    receipt = load(ARCHIVE / "prismline-sight.json")
    record = receipt["samples"]
    data = (ARCHIVE / record["file"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == record["sha256"]
    return receipt, json.loads(gzip.decompress(data))["after"]


# Extend the same browser probe without replacing render methods. Read back all
# RGBA bytes of the frame and all depth and colour samples of its software pass.
_HASHES = """
    const hash=async bytes=>[...new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))]
        .map(n=>n.toString(16).padStart(2,'0')).join('');
    const f=sw.focus, size=width*height, n=size+f.stride*(f.bottom-f.top);
    if(f.first!==size || sw.depth.length!==n || n!==sw.pixels.length)
      throw Error("Unexpected off-centre sample range");
    const [screen,staticDepth,staticPixels,depthHash,pixels]=await Promise.all(
      [rival,sw.staticDepth,sw.staticPixels,sw.depth,sw.pixels].map(hash));
    const planes={screen,staticDepth,staticPixels,depth:depthHash,pixels};
"""
CHECK = PREPARE.replace("    let raw=null", _HASHES + "    let raw=null").replace(
    "return {pixels:support.length", "return {planes,pixels:support.length")
assert CHECK.count("const planes=") == 1 and "return {planes," in CHECK


def sample(page, poses, held):
    signatures = {k: json.dumps(q, separators=(",", ":"), sort_keys=True) for k, q in poses.items()}
    keys = {sig: k for k, sig in signatures.items()}
    unique = list(keys)
    memo = {}
    for i in range(0, len(unique), 12):
        batch = unique[i:i+12]
        inputs = [dict(q=poses[keys[sig]], held=held,
                       lights=keys[sig].startswith("c6-a7-") and keys[sig].endswith(("/388", "/389", "/390")))
                  for sig in batch]
        readings = page.evaluate("""async list=>{
            const rows=[];
            for(const q of list)rows.push(await compareActors(q));
            return rows;
        }""", inputs)
        memo.update(zip(batch, readings, strict=True))
    return dict(unique=len(keys), poses={k: memo[sig] for k, sig in signatures.items()})


def capture(url, work, edition):
    builds(url, work, edition)
    setup = load(work / edition / "build.json")
    report, old = reference()
    assert setup["revision"] == report["builds"]["after"]["revision"]
    if edition == "before":
        assert setup == report["builds"]["after"]
    poses = controls()["poses"]
    assert len(poses) == 812
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for width, height in ((640, 360), (360, 204)):
            page, rev = open_game(browser, url)
            assert rev == setup["revision"]
            page.evaluate(CHECK, dict(width=width, height=height, gpu=False, smooth=False))
            for run in ("active", "unheld"):
                mode = "canvas" + str(width)
                source = old[mode][run]
                subset = {k: poses[k] for k in source}
                result = sample(page, subset, run == "active")
                write(work / edition / f"{mode}-{run}.json", result)
                mismatches = [k for k, r in result["poses"].items() if
                              {field: v for field, v in r.items() if field != "planes"} != source[k]]
                print(edition, mode, run, len(subset), "cameras", result["unique"], "distinct",
                      len(mismatches), "mask deltas", mismatches[:4], flush=True)
            page.close()


def fingerprint(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def seal(work, legacy=True):
    source, expected = reference()
    dest = work / "sealed"
    dest.mkdir(parents=True, exist_ok=True)
    setup = {name: load(work / name / "build.json") for name in ("before", "after")}
    assert source["builds"]["after"] == setup["before"]
    assert setup["before"]["revision"] == setup["after"]["revision"]
    pins = ("screen", "staticDepth", "staticPixels", "depth", "pixels")
    report = dict(
        builds=setup, reference=source["samples"], trials={}, focus={}, issues=[],
        method=[
            "Measure the published software renderer with Rivetline poses, including all 812 "
            "edge and alternate controls at 640 by 360 and both cameras at ticks 388 through 390 "
            "on each mark assignment at 360 by 204. Run with held equipment and again without it. "
            "Reuse only identical poses including the full roster, camera, time and target ID.",
            "SHA-256 covers the entire composed RGBA frame and four software arrays after drawing "
            "the rival. Both static and live colour and float depth include all centre samples "
            "and both off-centre planes. The same digest in the two publications is stored once.",
            "Compare the pixels contributed by each rival with Prismline's signed masks, including "
            "pixel locations, absolute RGB deltas, depth samples and light suppression controls. "
            "A visible edge does not establish an open shot.",
        ])
    receipts = {}
    for mode in ("canvas640", "canvas360"):
        for run, source_rows in expected[mode].items():
            trial = mode + "-" + run
            before, after = (load(work / edition / (trial + ".json")) for edition in setup)
            old, new = before["poses"], after["poses"]
            assert old.keys() == new.keys() == source_rows.keys() and before["unique"] == after["unique"]
            changes, witnesses = [], {}
            for key, original in source_rows.items():
                left = old[key].pop("planes")
                right = new[key].pop("planes")
                assert set(pins) == left.keys() == right.keys()
                diff = [k for k in pins if left[k] != right[k]]
                for edition, row in (("before", old[key]), ("after", new[key])):
                    if original != row:
                        diff.append(edition + " mask")
                witnesses[key] = left
                if diff:
                    changes.append(dict(key=key, fields=diff, candidate=right))
                if key.startswith(("c6-a7-", "c3-a6-", "c4-a4-")) and key.endswith(
                        ("/388", "/389", "/390", "/235", "/342")):
                    report["focus"].setdefault(trial, {})[key] = {
                        f: new[key][f] for f in ("pixels", "raw", "rays", "columns", "energy")}
            if changes:
                report["issues"].append(trial)
            receipts[trial] = witnesses
            report["trials"][trial] = dict(
                views=len(old), rendered=before["unique"], changes=changes, planesSha256=fingerprint(witnesses),
                beforeMaskSha256=fingerprint(old), afterMaskSha256=fingerprint(new))
    report["fullFramePairs"] = sum(row["views"] for row in report["trials"].values())
    report["distinctRendersPerBuild"] = sum(row["rendered"] for row in report["trials"].values())
    assert report["fullFramePairs"] == 1648
    if legacy:
        candidate = load(work / "after" / "prior.json")
        assert candidate["revision"] == setup["after"]["revision"]
        rows, prior = candidate["rows"], expected["prior"]
        assert rows.keys() == prior.keys() and len(rows) == 5904
        different = [key for key in prior if prior[key] != rows[key]]
        report["legacy"] = dict(views=len(rows), beforeMaskSha256=fingerprint(prior),
                                 afterMaskSha256=fingerprint(rows), changes=different)
        report["method"].append("Replay all 5,904 earlier unheld walking, approach and held-position "
                                "controls in Crossgrain against the Prismline Canvas archive.")
        if different:
            report["issues"].append("legacy")
    report["maskComparisons"] = report["fullFramePairs"] + report.get("legacy", {}).get("views", 0)
    report["planes"] = archived(dest, "crossgrain-planes.json.gz", receipts)
    write(dest / "crossgrain-sight.json", report)
    print(report["fullFramePairs"], "full frame pairs,", report["maskComparisons"], "mask pairs",
          report["issues"], flush=True)
    if report["issues"]:
        raise ValueError("Unexpected differences: " + ", ".join(report["issues"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("work", type=Path)
    parser.add_argument("--stage", choices=("all", "before", "after", "seal"), default="all")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    parser.add_argument("--skip-legacy", action="store_true", help="Limit a preflight to full frame pairs")
    args = parser.parse_args()
    if args.stage in ("all", "before"):
        capture(args.before, args.work, "before")
    if args.stage in ("all", "after"):
        with ThreadPoolExecutor(2) as pool:
            if not args.skip_legacy:
                background = pool.submit(prior_controls, args.after, args.work, "after", args.workers)
            capture(args.after, args.work, "after")
            if not args.skip_legacy:
                background.result()
    if args.stage in ("all", "seal"):
        seal(args.work, not args.skip_legacy)
