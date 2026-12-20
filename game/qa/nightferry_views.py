"""Compare the ledger prints from the aisle and along the return past shelf 20."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, LOAD, OPEN, measure, save, sha
from springseal_views import WORLD, SCENE as POST_AUDIT

PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/wickflash/release.json"
DETAIL = ("harbour", "voyage", "sail", "watch", "lantern", "shore", "fox", "pages")
VIEWS = {
    "voyage": (19.88, -5.99, 0),
    "sail": (19.8, -5.03, .047),
    "watch": (20.91, -4.78, atan2(-.67, 1.55)),
    "harbour": (22.09, -6.25, atan2(-1.51, 2.92)),
    "shore": (19.36, -.06, pi),
    "fox": (19.365, -1.11, pi),
    "landing": (17.18, -.72, atan2(2.04,-1.94)),
    "lantern": (22.93, -4.55, atan2(-1.51,1.4)),
    "spine": (24.42,-1.65,atan2(-2.21,-1.25)),
    "lamp": (21.52, -4.65, atan2(.63, 1.24)),
    "pages": (18.21, -1.35, atan2(1.00, -1.41)),
    "drawers": (20.52, -6.85, atan2(.43, 3.85)),
    "return": (23.8, -4.88, atan2(-1.8, 1.65)),
    "close": (19.9, -4.36, 0),
    "reader": (21.46, -5.62, atan2(-1, 2.22)),
    "book": (19.5, -1.63, pi),
    "record": (13.108, 18.192, 2.9714508832296644),
    "bank": (17.15, 9.246, -.698132),
    "keeper": (24.55,-3,-pi/2)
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
    for tag in (*DETAIL, "landing", "keeper", "return", "reader", "drawers", "spine"):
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
        # The tops of the fox's ears appear just above the reader on the
        # record approach. Limit those changes to the distant shelf.
        left, top, right, bottom = changes["record"]["boundsLTRB"]
        assert 235 <= left < right <= 292 and 168 <= top < bottom <= 186
        for tag in ("lamp", "bank"):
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
