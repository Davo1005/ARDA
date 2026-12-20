"""Photograph the kitchen and side gate at matched positions on the two published builds."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha


WORLD = "tokyo"
PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/shutterfin/views/comparison.json"
SELECTED = ["goldfold-lantern", "goldfold-paper-boat", "tokyo-lantern-court"]
ARCHIVE = json.loads(PRIOR.read_bytes())["editions"]["after"]
VIEWS = {k: (v["x"], v["z"], v["yaw"]) for k, v in ARCHIVE["shots"].items()
         if not v["crouch"] and v["zoom"] == 1}
DETAIL = ("approach", "harbour", "bow", "joint", "marker", "crest", "letter", "below")
VIEWS.update({
    "harbour": (50.53, -4.31, pi),
    "folds": (49.06, -4.22, atan2(1.52, -2.22)),
    "hull": (50.95, -5.22, atan2(-.34, -1.22)),
    "sluice": (51.51, -4.79, atan2(-1, -1.64)),
    "crest": (50.25, -5.15, pi/2),
    "canopy": (50.995, -5.212, pi/2),
    "bow": (49.8, -4.96, atan2(.25, -1.52)),
    "joint": (51.52, -4.55, atan2(.2, -1.90)),
    "marker": (50.83, -4.43, atan2(1.17, -.82)),
    "mouth": (51.64, -4.04, atan2(.29, -1.63)),
    "below": (50.36, -3.67, pi),
    "receiver": (51.24, -7.98, atan2(.43, 1.3)),
    "approach": (50.57, -2.7, pi),
    "bowl": (49.55, -3.43, atan2(.73, -3.02)),
    "print": (50.15, -4.72, atan2(1.86, -.52)),
})
SCENE = (IDENTITY.replace("['goldspoke-repair','courier-yard']", json.dumps(SELECTED))
         .replace("if(!m.decoration)", "if(!m.decoration && m.id!=='tokyo-lantern-court')")
         .replace("after?2:0", "after?3:2")
         .replace("return {digest", "const {extent,light}=view.depot.sunlight; return {sunlight:{extent,light},digest"))


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in VIEWS.items()}
    for tag in DETAIL:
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
    for key in ("digest", "retained", "sunlight"):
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
        for tag in ("walk", "fish", "gate", "shelter"):
            assert changes[tag]["pixels"] == 0, (mode, tag, changes[tag])
        for tag in ("harbour-low", "approach", "marker-low", "crest-low", "letter-low"):
            assert changes[tag]["pixels"] > 100, (mode, tag)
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
