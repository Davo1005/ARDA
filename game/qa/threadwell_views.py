"""Walk round shelf 20 in both directions and audit the east post and its two side panels."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, LOAD, OPEN, measure, save, sha
from springseal_views import WORLD, SCENE as POST_AUDIT

PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/springseal/release.json"
DETAIL = ("bend", "keeper", "moon", "thread", "south", "north", "return", "drawers")
VIEWS = {
    "bend": (24.42, -1.65, atan2(-2.21, -1.25)),
    "keeper": (24.55, -3, -pi / 2),
    "moon": (23.56, -3, -pi / 2),
    "thread": (23.87, -3.17, atan2(-1.56, .17)),
    "south": (21.52, -4.65, atan2(.63, 1.24)),
    "north": (21.77, -1.48, atan2(.4, -1.14)),
    "return": (23.8, -4.88, atan2(-1.8, 1.65)),
    "drawers": (20.52, -6.85, atan2(.43, 3.85)),
    "east": (24.2, -3, -pi / 2),
    "hinge": (23.76, -1.47, atan2(-1.6, -1.42)),
    "edge": (22.82, -2.05, atan2(-.5, -.7)),
    "contact": (22.6, 6, atan2(22.037 - 22.6, -20.83)),
    "cross": (22.8, 6, atan2(22.103 - 22.8, -20.808)),
    "c2": (22, -6, atan2(.6, 12)),
    "gate": (24.74, 3.7, atan2(-2.6, -6.7)),
    "peak": (14.661, -15.86, .18937976612547341),
    "record": (13.108, 18.192, 2.9714508832296644),
    "bank": (17.15, 9.246, -.698132),
    "fox": (34.37, -8.2, atan2(-2.16, 2.05)),
}

# Check the bounding box in normalized coordinates and hash the complete
# unedited triangle stream using the same method as the previous release.
SCENE = POST_AUDIT.replace("frontline-screen-4", "frontline-screen-6").replace(
    "added[m.id]={faces:", """const bounds=[0,1,2].map(i=>{
        const v=m.vertices.map(p=>p[i]);
        return [Math.min(...v),Math.max(...v)];
    });
    if(JSON.stringify(bounds)!=='[[-0.5,0.5],[0,1],[-0.5,0.5]]')throw Error('Shelf bounds changed');
    added[m.id]={bounds,faces:""")


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in VIEWS.items()}
    for tag in (*DETAIL, "east", "hinge", "edge", "contact", "cross", "c2"):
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
    assert a["geometry"]["added"]["frontline-screen-6"]["faces"] < b["geometry"]["added"]["frontline-screen-6"]["faces"]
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
        for tag in ("record", "bank"):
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
