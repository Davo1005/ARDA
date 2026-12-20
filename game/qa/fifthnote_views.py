"""Compare the fifth note along the original walking route, in both renderers."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from clasp_views import save, sha
from ferrule_scout import ART, LOAD, OPEN, ROUTE, WORLD
from goldspoke_views import CANVAS, IDENTITY
from quillbend_views import measure

FERRULE = Path(__file__).resolve().parents[1] / "verification/arda-worlds/ferrule/resonance"
KEEP = IDENTITY.replace("'goldspoke-repair','courier-yard'",
                        "'resonance-rest-right','resonance-rest-bench','resonance-rest-exit'").replace("after?2:0", "after?3:0")
DETAILS = {
    "right": (-26.24, 1.06, -pi / 2),
    "pickup": (-22.55, 4.60, pi),
    "street": (-21.14, 8.68, 0),
    "return": (-24.85, 14.70, atan2(.85, -7.08)),
    "maker": (-23.78, 11.16, atan2(1.23, -3.54)),
}
FOCUS = ("gate", "bench", "exit", "street", "return", "maker")
PROTECT = {"strings": (250, 12, 391, 307), "braces": (229, 143, 412, 359), "bench": (294, 141, 349, 196)}


def capture(browser, url, folder, after):
    page = browser.new_page()
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    world = page.evaluate(WORLD)
    rev = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), world)
    geo = page.evaluate(KEEP, after)
    route = page.evaluate(ROUTE, world)
    shots = route["shots"]
    for name, (x, z, yaw) in DETAILS.items():
        shots[name] = dict(shots["gate"], x=x, z=z, yaw=yaw)
    for name in FOCUS:
        for suffix, crouch, zoom in [("-low", True, 1), ("-close", False, 2), ("-near", True, 2)]:
            shots[name + suffix] = dict(shots[name], crouch=crouch, zoom=zoom)
    shots["parts"] = dict(shots["pickup"], zoom=2, crouch=True)
    for mode, render in [("webgl", ART), ("canvas", CANVAS)]:
        output = folder / mode
        output.mkdir(parents=True, exist_ok=True)
        images = page.evaluate(render, shots)
        for tag, png in images.items():
            meta = {}
            save(output, tag, png, meta)
            shots[tag][mode] = meta["sha256"]
    page.close()
    print(folder.name, rev, geo, len(shots), flush=True)
    return dict(mapRevision=rev, geometry=geo, **route)


def compare(folder, editions):
    before, after = editions.values()
    ref = json.loads((FERRULE / "cameras.json").read_bytes())
    assert before["mapRevision"] == ref["mapRevision"] != after["mapRevision"]
    for name in ("walks", "path", "start"):
        assert before[name] == after[name] == ref[name]
    assert before["geometry"]["digest"] == after["geometry"]["digest"]
    assert all(before["shots"][k]["webgl"] == v["sha256"] for k, v in ref["shots"].items())
    checks = {}
    for mode in ("webgl", "canvas"):
        changes = checks[mode] = {}
        for tag in before["shots"]:
            pics = []
            for side, data in editions.items():
                path = folder / side / mode / (tag + ".webp")
                assert sha(path.read_bytes()) == data["shots"][tag][mode]
                with Image.open(path) as image:
                    pics.append(image.convert("RGB"))
            diff = ImageChops.difference(*pics)
            if tag in PROTECT:
                assert diff.crop(PROTECT[tag]).getbbox() is None, (tag, mode)
            r, g, b = diff.split()
            changes[tag] = measure(ImageChops.lighter(r, ImageChops.lighter(g, b)))
        print(mode, {name: row["strong"] for name, row in changes.items()})
        for tag in ("gate", "bench", "exit", "street", "return"):
            assert changes[tag]["strong"] > 200, (mode, tag)
    return dict(editions=editions, changes=checks, protected=PROTECT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        data = {side: capture(browser, getattr(args, side), args.out / side, side == "after")
                for side in ("before", "after")}
    report = compare(args.out, data)
    (args.out / "comparison.json").write_bytes((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode())
