"""Survey the courier route from the market kitchen to the umbrella yard."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import ART, save
from frontline_render_check import OPEN
from prismline_art import LOAD

VIEWS = {
    "walk": (39, -12.05, 0),
    "fish": (37.85, -4.4, -pi / 2),
    "street": (39, 2.6, pi / 2),
    "curtain": (48.75, 2.6, pi),
    "soba": (48.75, -5.05, pi),
    "lantern": (48.75, -5.05, atan2(3.35, 1.39)),
    "lane": (53.075, -3.66, pi),
    "turn": (53.075, -9.48, atan2(-1.025, -1.88)),
    "gate": (53.075, -11.36, -pi / 2),
    "fold": (48.75, -11.36, atan2(-1.60, -1.69)),
    "paper": (48.75, -11.36, atan2(1.53, -1.69)),
    "shelter": (48.75, -11.36, 0),
    "toward-court": (48.75, -11.36, pi / 2),
    "return": (44.71, -11.36, pi / 2),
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
        revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), "tokyo")
        images = page.evaluate(ART, poses)
    args.out.mkdir(exist_ok=True, parents=True)
    for key, image in images.items():
        save(args.out, key, image, poses[key])
    doc = dict(mapRevision=revision, shots=poses)
    (args.out / "cameras.json").write_bytes((json.dumps(doc, indent=2) + "\n").encode())
    print(revision, len(images))


if __name__ == "__main__":
    main()
