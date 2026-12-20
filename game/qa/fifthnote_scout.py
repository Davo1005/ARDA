"""Look for the repaired bowl on the unchanged Glaze Circuit guide."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import ART, save
from frontline_render_check import OPEN
from prismline_art import LOAD

VIEWS = {
    "paper": (-3.5, 1, atan2(1.6, 3)),
    "corner": (-1.9, 8.8, -pi / 2),
    "entry": (-10.4, 5.85, -pi / 2),
    "kiln": (-16.35, 5.85, atan2(-3.38, -2.39)),
    "shelf": (-16.35, 5.85, atan2(-3.78, 1.81)),
    "plinth": (-15.9, 8.8, atan2(-1.93, .62)),
    "rack": (-15.9, 8.8, atan2(1.36, .38)),
    "yard": (-15.7, 13, pi),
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
        revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), "seoul")
        images = page.evaluate(ART, poses)
    args.out.mkdir(exist_ok=True, parents=True)
    for key, image in images.items():
        save(args.out, key, image, poses[key])
    doc = dict(mapRevision=revision, shots=poses)
    (args.out / "cameras.json").write_bytes((json.dumps(doc, indent=2) + "\n").encode())
    print(revision, len(images))


if __name__ == "__main__":
    main()
