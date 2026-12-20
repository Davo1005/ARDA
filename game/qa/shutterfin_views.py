"""Compare the dining room, serving screen and eastern opening from repeatable legal camera positions."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha


WORLD = "tokyo"
PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/goldfold/views/comparison.json"
NEW = ["shutterfin-counter"]
ARCHIVE = json.loads(PRIOR.read_bytes())["editions"]["after"]
VIEWS = {k: (v["x"], v["z"], v["yaw"]) for k, v in ARCHIVE["shots"].items()
         if not v["crouch"] and v["zoom"] == 1}
DETAIL = ("curtain", "bench", "soba", "seal", "watch", "trays", "glance", "rim")
VIEWS.update({
    "watch": (47.85, -5.05, atan2(-1.16, -2.26)),
    "trays": (50.82, -5.33, pi),
    "glance": (51.36, -4.86, atan2(-1, -2.45)),
    "rim": (51.97, -3.86, atan2(-1, -3.45)),
    "slot": (52, -3.66, atan2(-.45, -4.43)),
    "opposite": (48.75, -8.09, 0),
    "far": (53.075, -6.05, atan2(-1.8, -1.25)),
})
SCENE = IDENTITY.replace("['goldspoke-repair','courier-yard']", json.dumps(NEW)).replace("after?2:0", "after?1:0")


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in VIEWS.items()}
    for tag in (*DETAIL, "slot", "opposite", "far", "lantern"):
        for suffix, low, zoom in [("-low", True, 1), ("-close", False, 2), ("-near", True, 2)]:
            poses[tag + suffix] = dict(poses[tag], crouch=low, zoom=zoom)
    return poses


def capture(browser, url, folder, after):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), WORLD)
    geometry = page.evaluate(SCENE, after)
    shots = cameras()
    for mode, renderer in [("webgl", ART), ("canvas", CANVAS)]:
        target = folder / mode
        target.mkdir(parents=True, exist_ok=True)
        for tag, pixels in page.evaluate(renderer, shots).items():
            info = {}
            save(target, tag, pixels, info)
            shots[tag][mode] = info["sha256"]
    page.close()
    assert not errors, errors
    print(folder.name, revision, geometry, len(shots), flush=True)
    return dict(mapRevision=revision, geometry=geometry, shots=shots)


def compare(output, editions):
    a, b = editions["before"], editions["after"]
    assert a["mapRevision"] != b["mapRevision"]
    for key in ("digest", "retained"):
        assert a["geometry"][key] == b["geometry"][key]
    prior = ARCHIVE
    assert prior["mapRevision"] == a["mapRevision"]
    for name in a["shots"].keys() & prior["shots"].keys():
        assert a["shots"][name] == prior["shots"][name], name
    report = dict(editions=editions, changes={})
    for mode in ("webgl", "canvas"):
        changes = report["changes"][mode] = {}
        for name in cameras():
            pics = []
            for side, data in editions.items():
                path = output / side / mode / (name + ".webp")
                assert sha(path.read_bytes()) == data["shots"][name][mode]
                with Image.open(path) as image:
                    pics.append(image.convert("RGB"))
            r, g, blue = ImageChops.difference(*pics).split()
            changes[name] = measure(ImageChops.lighter(r, ImageChops.lighter(g, blue)))
        print(mode, {tag: r["pixels"] for tag, r in changes.items() if tag in VIEWS})
        # The new screen enters at the far right of the exit-letter view.
        # Keep the original seal, post and lane clear.
        assert changes["letter"]["boundsLTRB"][0] >= 550
        for tag in ("walk", "fish", "fold", "paper", "gate", "shelter", "lantern"):
            assert changes[tag]["pixels"] == 0, (mode, tag, changes[tag])
        for tag in DETAIL:
            for suffix in ("", "-low"):
                assert changes[tag + suffix]["strong"] > 100, (mode, tag, suffix)
    (output / "comparison.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        runs = {key: capture(browser, url, args.out / key, key == "after")
                for key, url in [("before", args.before), ("after", args.after)]}
    compare(args.out, runs)
