"""Survey the Rosevault walk from the station to the pottery shelf."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import ART, save
from frontline_render_check import OPEN
from prismline_art import LOAD

VIEWS = {
    "approach": (-2, 12, 0),
    "clock": (-2, 24.3, 0),
    "turn": (-2, 27, -pi / 2),
    "shop": (-16.7, 27, 0),
    "bench": (-16.7, 30.65, atan2(.85, 1.9)),
    "side": (-15.85, 32.55, -pi / 2),
    "threshold": (-21.75, 32.55, 0),
    "tower": (-21.75, 34.15, -pi / 2),
    "jug": (-34.55, 33.99, -pi / 2),
    "shutters": (-37.45, 33.95, 0),
    "timber": (-37.45, 39, atan2(2.1, 15.7)),
    "door": (-35.35, 54.7, 0),
    "shelf": (-35.35, 57.15, -pi / 2),
    "return": (-37.1, 57.15, atan2(-.35, -18.15)),
    "north": (-36.55, 57.15, 0),
    "arch": (-36.55, 59.12, 0),
    "beyond": (-36.55, 61.25, 0),
    "path": (-36.55, 61.25, -pi / 2),
    "curve": (-42.60, 61.25, pi),
    "yard": (-42.60, 55.6, atan2(-3.15, 2.08)),
    "home": (-42.60, 53.6, pi / 2),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in VIEWS.items()}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page()
        page.goto(args.url.rstrip("/") + "/health")
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), "yerevan")
        images = page.evaluate(ART, poses)
    args.out.mkdir(exist_ok=True, parents=True)
    for key, image in images.items():
        save(args.out, key, image, poses[key])
    doc = dict(mapRevision=revision, shots=poses)
    (args.out / "cameras.json").write_bytes((json.dumps(doc, indent=2) + "\n").encode())
    print(revision, len(images))


if __name__ == "__main__":
    main()
