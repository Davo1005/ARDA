"""Walk both sides of the pottery gateway and workshop, including the two narrow reveals."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, LOAD, OPEN, measure, save, sha
from springseal_views import SCENE as POST_AUDIT

WORLD = "yerevan"

PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/threadwell/release.json"
DETAIL = ("entry", "turn", "north", "arc", "south", "west", "kiln", "pots")
VIEWS = {
    "arc": (-34.81,62.35,atan2(-.43,-2.15)),
    "north": (-34.49,61.73,pi),
    "turn": (-36.25,61.48,atan2(1.13,-1.6)),
    "seal": (-36.63,59.94,pi/2),
    "west": (-41.75,55.26,atan2(1.9,-.08)),
    "south": (-39.67,53.18,0),
    "kiln": (-41.23,53.95,atan2(1.44,1.16)),
    "pots": (-37.34,55.64,atan2(-2.1,.12)),
    "reverse": (-34.59,58.08,0),
    "shop": (-38.05,58.27,atan2(-1.47,-2.43)),
    "entry": (-37.1,57.15,atan2(1.68,2.8)),
    "lane": (-41.85,57.84,atan2(2.15,-2.8)),
    "first": (-34.99,61.25,-2.677548529502802),
    "second": (-42.6,53.6,1.2561022549403844),
    "shelf": (-40.94,55.05,pi/2),
    "fired": (-42.6,61.25,pi),
    "clock": (-3.386,-15.263,0),
    "bench": (-15.85,32.55,0),
    "way": (-37.1,57.15,atan2(-2.15,-2.08)),
}

SCENE = POST_AUDIT.replace("frontline-screen-4", "yerevan-potters-lane")


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in VIEWS.items()}
    for tag in (*DETAIL, "seal", "reverse", "first", "second", "shelf", "way"):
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
    assert a["geometry"]["added"]["yerevan-potters-lane"]["faces"] < b["geometry"]["added"]["yerevan-potters-lane"]["faces"]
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
        for tag in ("clock", "bench"):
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
