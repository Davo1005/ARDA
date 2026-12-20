"""Repeat the Rosevault walkthrough on both renderers, with extra sky and seam views."""
import argparse
import json
from math import pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from larkstamp_views import ART, CANVAS, OPEN, LOAD, SCENE, WORLD, cameras, measure, save, sha

STOPS = ("clock", "bench", "entry", "north", "south", "pots", "seam", "westward")


def capture(browser, url, output, side):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace("view.art.skyline","view.art?.skyline"), WORLD)
    geometry = page.evaluate(SCENE, True)
    assert page.evaluate("typeof view.scene.drawBackground==='function'")
    shots = cameras()
    for tag, yaw in [("seam", -2*pi*1086/1911), ("westward", -pi/2), ("loop", 2*pi)]:
        shots[tag] = dict(shots["clock"], yaw=yaw)
    for mode, renderer in [("webgl", ART), ("canvas", CANVAS)]:
        target = output / side / mode
        target.mkdir(parents=True, exist_ok=True)
        # Separate batches avoid giant data URLs in one protocol response.
        keys = list(shots)
        for i in range(0, len(keys), 16):
            batch = {name: shots[name] for name in keys[i:i+16]}
            for tag, pixels in page.evaluate(renderer.replace("v.depot=null;v.software=null;", "v.depot=null;"), batch).items():
                info = {}
                save(target, tag, pixels, info)
                shots[tag][mode] = info["sha256"]
    page.close()
    assert not errors, errors
    return dict(mapRevision=revision, geometry=geometry, shots=shots)


def compare(output, editions):
    old, new = editions["before"], editions["after"]
    assert old["mapRevision"] != new["mapRevision"]
    assert old["geometry"] == new["geometry"]
    report = dict(editions=editions, changes={})
    for mode in ("webgl", "canvas"):
        changes = report["changes"][mode] = {}
        for name in old["shots"]:
            pictures = []
            for side, data in editions.items():
                path = output / side / mode / (name + ".webp")
                assert sha(path.read_bytes()) == data["shots"][name][mode]
                with Image.open(path) as image:
                    pictures.append(image.convert("RGB"))
            r, g, blue = ImageChops.difference(*pictures).split()
            changes[name] = measure(ImageChops.lighter(r, ImageChops.lighter(g, blue)))
        print(mode, len(changes), sum(r["pixels"] for r in changes.values()),
              max(r["maxDelta"] for r in changes.values()), flush=True)
    (output / "comparison.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        runs = {side: capture(browser, url, args.out, side)
                for side, url in [("before", args.before), ("after", args.after)]}
    compare(args.out, runs)
