"""Compare the station, pottery lane and north terrace from repeatable legal camera positions."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha
from goldfold_scout import VIEWS

WORLD = "yerevan"
PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/shutterfin/release.json"
DETAIL = ("outside", "work", "inside", "socket", "oblique", "shop", "shelf", "north")
EXTRA = {
    "outside": (-21.75, 32.55, pi/2),
    "inside": (-18.42, 32.55, -pi/2),
    "start": (-16.70, 31.20, atan2(-3.3, 1.35)),
    "near": (-19.14, 32.55, -pi/2),
    "reverse": (-20.76, 32.55, pi/2),
    "oblique": (-21.75, 34.02, atan2(1.75, -1.47)),
    "south": (-21.75, 30.87, atan2(1.75, 1.68)),
    "socket": (-19.99, 32.55, 0),
    "hinge": (-19.99, 32.55, pi),
    "outside-left": (-21.75, 32.55, atan2(1.63, 1.36)),
    "inside-left": (-18.59, 32.52, atan2(-1.4, -1.48)),
    "inside-right": (-18.44, 32.55, atan2(-1.45, 1.48)),
    "outside-right": (-21.75, 32.55, atan2(1.63, -1.35)),
    "drawing": (-15, 32.32, pi/2),
    "work": (-18.60, 32.32, pi/2),
}
SCENE = (IDENTITY.replace("['goldspoke-repair','courier-yard']",
                          "['nutfall-plans','yerevan-clockmakers-room','yerevan-karas-yard']")
         .replace("if(!m.decoration)", "if(m.id==='nutfall-plans' && !m.decoration)")
         .replace("after?2:0", "after?3:2")
         .replace("return {digest", "const {extent,light}=view.depot.sunlight; return {sunlight:{extent,light},digest"))


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in {**VIEWS, **EXTRA}.items()}
    for tag in DETAIL:
        for suffix, low, zoom in [("-low", True, 1), ("-close", False, 2), ("-near", True, 2)]:
            poses[tag + suffix] = dict(poses[tag], crouch=low, zoom=zoom)
    return poses


def capture(browser, url, folder, after, fallback=False):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    if fallback:
        page.route("**/yerevan-foothills.webp*", lambda r: r.abort())
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), WORLD)
    geometry = page.evaluate(SCENE, after)
    assert page.evaluate("!!view.scene.drawBackground") != fallback
    assert page.evaluate("view.scene.instances.some(i=>i.mesh==='yerevan-distant-ridge')") == fallback
    shots = cameras()
    if fallback:
        shots = {k: shots[k] for k in DETAIL}
    modes = [("webgl", ART)] if fallback else [("webgl", ART), ("canvas", CANVAS)]
    for mode, renderer in modes:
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


def compare(output, editions, fallback=False):
    a, b = editions["before"], editions["after"]
    assert a["mapRevision"] != b["mapRevision"]
    for key in ("digest", "retained", "sunlight"):
        assert a["geometry"][key] == b["geometry"][key]
    prior = json.loads(PRIOR.read_bytes())
    assert prior["worlds"][WORLD] == a["mapRevision"]
    # Prepared room mesh exposes four additional faces after the frame moves.
    old, new = [x["geometry"]["added"] for x in (a, b)]
    assert old["yerevan-karas-yard"] == new["yerevan-karas-yard"]
    assert old["yerevan-clockmakers-room"] == {"faces": 2341, "triangles": 5665}
    assert new["yerevan-clockmakers-room"] == {"faces": 2345, "triangles": 5673}
    assert new["nutfall-plans"] == {"faces": 223, "triangles": 941}
    report = dict(editions=editions, changes={})
    for mode in (("webgl",) if fallback else ("webgl", "canvas")):
        changes = report["changes"][mode] = {}
        for name in a["shots"]:
            pics = []
            for side, data in editions.items():
                path = output / side / mode / (name + ".webp")
                assert sha(path.read_bytes()) == data["shots"][name][mode]
                with Image.open(path) as image:
                    pics.append(image.convert("RGB"))
            r, g, blue = ImageChops.difference(*pics).split()
            changes[name] = measure(ImageChops.lighter(r, ImageChops.lighter(g, blue)))
        print(mode, {tag: r["pixels"] for tag, r in changes.items() if tag in DETAIL})
        for tag in ("outside", "work", "socket"):
            assert changes[tag]["pixels"] > 0, (mode, tag)
        if not fallback:
            assert changes["jug"]["pixels"] == 0, mode
    (output / "comparison.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for fallback in (False, True):
            target = args.out / "fallback" if fallback else args.out
            runs = {key: capture(browser, url, target / key, key == "after", fallback)
                    for key, url in [("before", args.before), ("after", args.after)]}
            compare(target, runs, fallback)
