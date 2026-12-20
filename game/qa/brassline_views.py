"""Compare the two approaches to the Rosevault platform cabinet from repeatable legal camera positions."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha


WORLD = "yerevan"
PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/claywing/platform/survey.json"
NEW = ["brassline-platform"]
ARCHIVE = json.loads(PRIOR.read_bytes())["after"]
VIEWS = {k: (v["x"], v["z"], v["yaw"]) for k, v in ARCHIVE["shots"].items() if not v["crouch"]}
DETAIL = ("entry", "start", "bend", "relay", "sign", "leave", "back", "home")
VIEWS.update({
    "entry": (-2.44, 9.40, 0),
    "bend": (-2.44, 13.20, 0),
    "sign": (-2.55, 14, pi / 2),
    "leave": (-2.44, 18.60, pi),
    "home": (-2.44, 15, pi),
    "control": (-16.7, 27, 0),
})
SCENE = IDENTITY.replace("['goldspoke-repair','courier-yard']", json.dumps(NEW)).replace("after?2:0", "after?1:0")


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in VIEWS.items()}
    for tag in VIEWS:
        if tag == "control":
            continue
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
    for key in ("digest", "retained"):
        assert a["geometry"][key] == b["geometry"][key]
    prior = ARCHIVE
    assert prior["mapRevision"] == a["mapRevision"]
    for name, record in ([] if fallback else prior["shots"].items()):
        assert a["shots"][name]["webgl"] == record["sha256"]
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
        print(mode, {tag: r["pixels"] for tag, r in changes.items() if tag in VIEWS})
        for tag in DETAIL:
            assert changes[tag]["strong"] > 100, (mode, tag)
        if not fallback:
            assert not changes["control"]["pixels"]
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
