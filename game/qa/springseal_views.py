"""Compare the Salt Archive binding from the walk, both faces and the eastern shelf end."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha


WORLD = "salt-archive"
PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/gatefoil/release.json"
DETAIL = ("up", "east", "near", "south", "south-edge", "north-edge", "down", "north")
VIEWS = {
    "east": (34.8, -6.15, -pi/2),
    "south": (30.5, -9.45, 0),
    "north": (30.5, -2.85, pi),
    "near": (33.8, -6.15, -pi/2),
    "close": (33.41, -6.15, -pi/2),
    "up": (34.37, -8.2, atan2(-2.16, 2.05)),
    "down": (34.37, -4.1, atan2(-2.16, -2.05)),
    "south-edge": (31.905, -7.25, 0),
    "north-edge": (31.895, -5.05, pi),
    "ward": (37, -6.15, -pi/2),
    "pair": (34.5, -10.12, atan2(-3.7, 3.97)),
    "turn": (34.59, -2.1, atan2(-3.26, -4.03)),
    "peak": (14.661, -15.86, .18937976612547341),
    "record": (13.108, 18.192, 2.9714508832296644),
    "bank": (17.15, 9.246, -.698132),
    "walk": (30.4, -11.41, 0),
    "scan": (32.91, -7.88, atan2(-.90, 1.63)),
    "reveal": (32.86, -4.3, atan2(-.78, -1.81)),
    "fox": (33.22, -6.15, -pi/2),
}
SCENE = (IDENTITY.replace("['goldspoke-repair','courier-yard']", "['frontline-screen-4']")
         .replace("if(!m.decoration)", "if(m.decoration)")
         .replace("after?2:0", "after?1:1")
         .replace("return {digest", "const {extent,light}=view.depot.sunlight; return {sunlight:{extent,light},digest"))


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in VIEWS.items()}
    for tag in (*DETAIL, "pair", "walk", "turn", "scan", "reveal", "fox"):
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
    assert json.loads(PRIOR.read_bytes())["worlds"][WORLD] == a["mapRevision"]
    assert a["geometry"]["added"]["frontline-screen-4"]["faces"] < b["geometry"]["added"]["frontline-screen-4"]["faces"]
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
        for tag in ("peak", "bank"):
            assert changes[tag]["pixels"] == 0, (mode, tag, changes[tag])
        for tag in DETAIL:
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
