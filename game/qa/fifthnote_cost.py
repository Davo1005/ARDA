"""Time the four note markers at the comparison cameras."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from quillbend_cost import measure
from wellmark_timings import paired


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / "verification/arda-worlds/fifthnote/views/comparison.json"
    references = json.loads(source.read_bytes())["editions"]
    shots = references["after"]["shots"]
    poses = {k: [shots[k][v] for v in ("x", "z", "yaw")] for k in ("gate", "bench", "exit", "return")}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        data = measure(browser, [args.before, args.after], poses, world="rio-de-janeiro")
    assert data["revisions"] == [references[k]["mapRevision"] for k in ("before", "after")]
    data["byView"] = {k: paired([row for row in data["samples"] if row["view"] == k]) for k in poses}
    write(args.output, data)
    print(data["summary"])
