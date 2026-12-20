"""Interleave releases, reverse page creation order and compare the same six-frame blocks."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from fifthnote_scout import VIEWS
from kilnmark_views import EXTRA, PRIOR
from frontline_render_check import write
from quillbend_cost import measure
from wellmark_timings import paired

GATE = json.loads((PRIOR / "views/comparison.json").read_bytes())["editions"]["after"]["shots"]
POSES = {
    "rio-de-janeiro": {k: [GATE[k][p] for p in ("x", "z", "yaw")] for k in ("gate", "return")},
    "seoul": {k: {**VIEWS, **EXTRA}[k] for k in ("corner", "shelf", "story", "yard")},
}


def run(pw, urls, world, poses=None):
    if poses is None:
        poses = POSES[world]
    samples = []
    for order in (0, 1):
        with pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
            run = measure(browser, urls[::-1] if order else urls, poses, world)
        if not order:
            revisions = run["revisions"]
        else:
            assert run["revisions"][::-1] == revisions
        for row in run["samples"]:
            row["loadedFirst"] = "after" if order else "before"
            if order:
                row["lead"] = 1 - row["lead"]
                row["before"], row["after"] = row["after"], row["before"]
            samples.append(row)
        print(world, order, run["summary"]["before"]["finish"], run["summary"]["after"]["finish"], flush=True)

    def groups(key):
        return {str(k): paired([r for r in samples if r[key] == k]) for k in sorted({r[key] for r in samples})}

    by_view = groups("view")
    for k in poses:
        subset = [r for r in samples if r["view"] == k]
        assert len(subset) == 96
        for key in ("lead", "loadedFirst"):
            by_view[k][key] = {str(v): paired([r for r in subset if r[key] == v])
                               for v in sorted({r[key] for r in subset})}
        print(k, by_view[k]["pairedBlockMedianDelta"], by_view[k]["fasterBlocks"], flush=True)
    return dict(browser=run["browser"], size=run["size"], views=poses, revisions=revisions, summary=paired(samples),
                byView=by_view, tiers=groups("tier"), samples=samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=list(POSES))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        for world in ([args.only] if args.only else POSES):
            write(args.output / (world + ".json"), run(pw, [args.before, args.after], world))
