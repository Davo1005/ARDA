"""Look for unstable paint or an exposed counter seam during repeatable camera sweeps."""
import argparse
import base64
import hashlib
from io import BytesIO
from math import atan2
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from brassline_edges import write
from gatefoil_views import ART, CANVAS, LOAD, OPEN, WORLD

# All points are checked against the 450 mm footprint and floor in ART.
# Hold the rain clock fixed so that the same pose can be compared in reverse.
TRACKS = {
    "approach": ((47.72, -5.12), (51.18, -5.12), (52.01, -5.245)),
    "sign": ((50.77, -4.06), (50.77, -5.79), (52.01, -5.245)),
    "boat": ((49.3, -4.28), (51.42, -4.28), (50.57, -6.445)),
    "corner": ((51.42, -3.64), (52.54, -3.64), (51.765, -6.435)),
}
PAINT = ("gate ? .00009 : .00036", ".00036")


def cameras():
    result = {}
    for tag, (start, end, target) in TRACKS.items():
        for low in (True, False):
            for i in range(13):
                x, z = [a + (b - a) * i / 12 for a, b in zip(start, end)]
                yaw = atan2(target[0] - x, target[1] - z)
                result[f"{tag}/{int(low)}/{i}"] = dict(x=x, z=z, y=0, crouch=low, yaw=yaw, zoom=1)
    return result


def render(browser, url, shots, wide):
    pg = browser.new_page()
    errors = []
    pg.on("pageerror", lambda exc: errors.append(str(exc)))
    changed = []

    def alter(route):
        response = route.fetch()
        text = response.text()
        assert response.ok and text.count(PAINT[0]) == 1
        route.fulfill(response=response, body=text.replace(*PAINT))
        changed.append(True)

    if wide:
        pg.route("**/worlds/tokyo/lantern-seal.js*", alter)
    pg.goto(url.rstrip("/") + "/health")
    pg.evaluate(OPEN)
    revision = pg.evaluate(LOAD, WORLD)
    assert len(changed) == int(wide)
    data = {}
    for mode, command in [("webgl", ART), ("canvas", CANVAS)]:
        images = pg.evaluate(command, shots)
        data[mode] = {k: base64.b64decode(v.split(",")[-1]) for k, v in images.items()}
        assert set(data[mode]) == set(shots)
        print(mode, len(shots), "reference" if wide else "live", flush=True)
    pg.close()
    assert not errors, errors
    return revision, data


def rgb(data):
    with Image.open(BytesIO(data)) as pic:
        assert pic.size == (640, 360)
        return np.asarray(pic.convert("RGB")).astype(np.int16)


def changes(before, after):
    # Ignore edges that can move a pixel or two when test paint is raised.
    ref, image = rgb(before), rgb(after)
    delta = np.abs(ref - image).max(axis=2)
    y, x = np.where(delta >= 40)
    points = []
    for j, i in zip(y, x):
        if 2 <= j < 358 and 2 <= i < 638:
            block = ref[j-2:j+3, i-2:i+3]
            if np.abs(block - ref[j, i]).max() < 12:
                points.append(dict(x=int(i), y=int(j), normal=image[j, i].tolist(), raised=ref[j, i].tolist()))
    return dict(contrast=len(y), interior=len(points), points=points) if points else dict(contrast=len(y), interior=0)


def check(browser, url):
    poses = cameras()
    revision, live = render(browser, url, poses, False)
    reverse = {k: v for k, v in reversed(poses.items()) if int(k.split("/")[2]) % 3 == 0}
    rev, backwards = render(browser, url, reverse, False)
    assert revision == rev
    test = {k: v for k, v in poses.items() if k.split("/")[0] in ("sign", "approach")}
    rev, reference = render(browser, url, test, True)
    assert revision == rev
    out = dict(revision=revision, poses=poses, checks={})
    for mode, images in live.items():
        assert all(images[k] == backwards[mode][k] for k in reverse), mode
        diff = {k: changes(reference[mode][k], images[k]) for k in test}
        totals = {field: sum(values[field] for values in diff.values()) for field in ("contrast", "interior")}
        out["checks"][mode] = dict(reverseMatches=len(reverse), comparison=diff, totals=totals,
                                    frames={k: hashlib.sha256(v).hexdigest() for k, v in images.items()})
        print(mode, totals)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        write(args.output, check(browser, args.url))
