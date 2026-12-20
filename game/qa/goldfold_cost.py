"""Time the food counter, gate, courier panel, yard entrance and a control view in both load orders."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from goldfold_views import VIEWS, WORLD
from kilnmark_cost import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    poses = {key: VIEWS[key] for key in ("soba", "lantern", "shelter", "gate", "fold")}
    with sync_playwright() as pw:
        result = run(pw, [args.before, args.after], WORLD, poses)
    write(args.output, result)
