"""Compare baked sunlight bounds and survey the first platform turn at full height and crouched."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from goldfold_scout import ART, LOAD, OPEN, VIEWS, save, sync_playwright


def inspect(browser, url, out):
    page = browser.new_page()
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), "yerevan")
    bounds = page.evaluate("({extent:view.depot.sunlight.extent,light:view.depot.sunlight.light})")
    if out is None:
        page.close()
        return dict(mapRevision=revision, sunlight=bounds)
    poses = {
        "start": VIEWS["approach"],
        "inward": (-1.9, 12, 0),
        "corner": (-1.9, 13.19, 0),
        "west": (-2.42, 12.75, 0),
        "past": (-2.42, 14, 0),
        "back": (-2, 16, pi),
        "reverse": (-2.42, 15.4, pi),
        "relay": (-2.95, 12.2, atan2(1.43, 1.8)),
    }
    shots = {k + suffix: dict(x=x, y=0, z=z, yaw=yaw, crouch=low, zoom=1, active=False)
             for k, (x, z, yaw) in poses.items() for suffix, low in [("", False), ("-low", True)]}
    out.mkdir(parents=True, exist_ok=True)
    photos = page.evaluate(ART, shots)
    for k, raw in photos.items():
        save(out, k, raw, shots[k])
    page.close()
    return dict(mapRevision=revision, sunlight=bounds, shots=shots)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        before = inspect(browser, args.before, None)
        after = inspect(browser, args.after, args.out)
    assert before["sunlight"] == after["sunlight"]
    assert before["mapRevision"] != after["mapRevision"]
    result = dict(before=before, after=after)
    (args.out / "survey.json").write_bytes((json.dumps(result, indent=2) + "\n").encode())
    print(len(after["shots"]), after["sunlight"])
