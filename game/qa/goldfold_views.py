"""Compare the kitchen, loading lane and repair yard from repeatable legal camera positions."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha
from inkferry_scout import VIEWS

WORLD = "tokyo"
PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/inkferry/coil/cameras.json"
NEW = ["goldfold-" + k for k in ("counter", "lantern", "shelter")]
DETAIL = ("soba", "letter", "gate", "courier", "south", "eye", "wing", "return")
EXTRA = {
    "seal": (48.75, -5.05, atan2(.965, -4.654)),
    "bench": (48.75, -2.34, atan2(.965, -7.364)),
    "letter": (48.75, -4.28, atan2(3.25, -1.1)),
    "side": (49.60, -3.66, atan2(2.4, -1.26)),
    "threshold": (51.5, -3.66, pi / 2),
    "south": (48.75, -12.10, 0),
    "courier": (48.32, -11.36, 0),
    "eye": (49.43, -11.36, 0),
    "wing": (46.91, -11.36, 0),
    "east": (52.050, -11.36, atan2(-3.3, 1.41)),
    "west": (45.45, -11.36, atan2(3.3, 1.41)),
}
SCENE = IDENTITY.replace("['goldspoke-repair','courier-yard']", json.dumps(NEW)).replace("after?2:0", "after?3:0")


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in {**VIEWS, **EXTRA}.items()}
    for tag in (*DETAIL, "lantern"):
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
    prior = json.loads(PRIOR.read_bytes())
    assert prior["mapRevision"] == a["mapRevision"]
    for name, record in prior["shots"].items():
        assert a["shots"][name]["webgl"] == record["sha256"]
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
        for tag in ("walk", "fish", "fold", "paper", "threshold"):
            assert changes[tag]["pixels"] == 0, (mode, tag, changes[tag])
        for tag in (*DETAIL, "lantern"):
            for suffix in ("", "-low"):
                assert changes[tag + suffix]["strong"] > 100, (mode, tag, suffix)
        for tag in ("lantern", "lantern-low"):
            left, _, right, _ = changes[tag]["boundsLTRB"]
            assert left >= 450 and right < 635, (mode, tag, changes[tag])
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
