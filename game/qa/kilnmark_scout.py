"""Follow the Ferry walk to the pavilion, then look for the print room on foot."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import ART, save
from frontline_render_check import OPEN
from prismline_art import LOAD

VIEWS = {
    "quay": (-10, -17.75, -pi / 2),
    "ticket": (-14.85, -17.85, atan2(-2.01, -1.225)),
    "porch": (-14.78, -13.65, atan2(7.98, 2.9)),
    "pavilion": (-6.8, -12.8, 0),
    "table": (-6.8, -6.3, 0),
    "arrow": (-6.8, -6.3, atan2(-1.92, -.8)),
    "gap": (-6.8, -6.59, -pi / 2),
    "exit": (-6.8, -8.65, -pi / 2),
    "turn": (-10.45, -8.65, atan2(1.64, 8.13)),
    "post": (-10.45, -7.1, pi / 2),
    "bank": (-10.45, -6.15, atan2(1.64, 5.63)),
    "door": (-10.45, -.52, pi / 2),
    "print": (-6.91, -.52, pi),
    "bridge": (-6.91, -.52, atan2(.63, 2.55)),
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
        revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), "stockholm")
        images = page.evaluate(ART, poses)
    args.out.mkdir(exist_ok=True, parents=True)
    for key, image in images.items():
        save(args.out, key, image, poses[key])
    doc = dict(mapRevision=revision, shots=poses)
    (args.out / "cameras.json").write_bytes((json.dumps(doc, indent=2) + "\n").encode())
    print(revision, len(images))


if __name__ == "__main__":
    main()
