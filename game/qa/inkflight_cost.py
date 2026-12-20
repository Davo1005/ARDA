"""Interleave both press walls, details and the view out of the hall."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from inkflight_views import ROUTE, WORLD
from kilnmark_cost import run


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    poses = {key: ROUTE[key] for key in ("loom","fold","table","east","exit")}
    with sync_playwright() as pw:
        data = run(pw, [args.before, args.after], WORLD, poses)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write(args.output, data)
