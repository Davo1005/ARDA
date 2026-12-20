"""Recreate the historical cameras and inspect the studio and gate in both renderers."""
import argparse
import hashlib
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from fifthnote_scout import VIEWS
from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha

PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/fifthnote"
NEW = ("kilnmark-turn", "kilnmark-trials", "kilnmark-rescue")
DETAIL = ("corner", "close", "shelf", "tiles", "yard", "story", "frontal")
EXTRA = {
    "close": (-10.4, 8.8, -pi / 2),
    "story": (-15.7, 8.78, pi),
    "frontal": (-16.12, 6.21, pi),
    "tiles": (-16.35, 5.85, atan2(-4.83, 3.76)),
}
SCENE = IDENTITY.replace("['goldspoke-repair','courier-yard']", json.dumps(NEW)).replace("after?2:0", "after?3:0")
PANEL = """()=>{
  const m=view.scene.meshes.find(m=>m.id==='resonance-rest-right');
  return {vertices:m.vertices,faces:m.faces};
}"""


def cameras():
    shots = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in {**VIEWS, **EXTRA}.items()}
    for tag in DETAIL:
        for suffix, low, z in [("-low", True, 1), ("-close", False, 2), ("-near", True, 2)]:
            shots[tag + suffix] = dict(shots[tag], crouch=low, zoom=z)
    return shots


def render(browser, url, folder, after, ref):
    page = browser.new_page()
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    gate = ref is not None
    world = "rio-de-janeiro" if gate else "seoul"
    revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), world)
    if gate:
        geometry = page.evaluate(PANEL)
        # Reordering patches also reindexes their vertices. Compare each
        # oriented polygon and material in the original paint order.
        faces = [{**face, "indices": [geometry["vertices"][i] for i in face["indices"]]}
                 for face in geometry["faces"]]
        if after:
            faces[0], faces[2] = faces[2], faces[0]
        raw = json.dumps(faces, sort_keys=True, separators=(",", ":")).encode()
        geo = dict(digest=hashlib.sha256(raw).hexdigest(), faces=len(geometry["faces"]))
        shots = {name: {k: v for k, v in obj.items() if k not in ("webgl", "canvas")}
                 for name, obj in ref["shots"].items()}
    else:
        geo = page.evaluate(SCENE, after)
        shots = cameras()
    for mode, renderer in [("webgl", ART), ("canvas", CANVAS)]:
        target = folder / mode
        target.mkdir(parents=True, exist_ok=True)
        photos = page.evaluate(renderer, shots)
        for key, pixels in photos.items():
            meta = {}
            save(target, key, pixels, meta)
            shots[key][mode] = meta["sha256"]
            if gate and not after:
                assert shots[key][mode] == ref["shots"][key][mode], (key, mode)
    page.close()
    print(world, folder.name, revision, geo, flush=True)
    return dict(mapRevision=revision, geometry=geo, shots=shots)


def compare(output, editions, gate):
    a, b = editions.values()
    assert a["mapRevision"] != b["mapRevision"]
    assert a["geometry"]["digest"] == b["geometry"]["digest"]
    if not gate:
        old = json.loads((PRIOR / "glaze/cameras.json").read_bytes())
        assert old["mapRevision"] == a["mapRevision"]
        assert all(a["shots"][tag]["webgl"] == pose["sha256"] for tag, pose in old["shots"].items())
    report = dict(editions=editions, changes={})
    for mode in ("webgl", "canvas"):
        changes = report["changes"][mode] = {}
        for key in a["shots"]:
            pics = []
            for side, edition in editions.items():
                path = output / side / mode / (key + ".webp")
                assert sha(path.read_bytes()) == edition["shots"][key][mode]
                with Image.open(path) as image:
                    pics.append(image.convert("RGB"))
            r, g, blue = ImageChops.difference(*pics).split()
            changes[key] = measure(ImageChops.lighter(r, ImageChops.lighter(g, blue)))
        print(mode, {k: v["pixels"] for k, v in changes.items() if v["pixels"]}, flush=True)
        if gate:
            for tag, result in changes.items():
                assert result["pixels"] == 0, (mode, tag, result)
                assert a["shots"][tag][mode] == b["shots"][tag][mode], (mode, tag)
        else:
            for tag in ("paper", "rack"):
                assert changes[tag]["pixels"] == 0
            for tag in DETAIL:
                assert changes[tag]["strong"] > 100
    (output / "comparison.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    parser.add_argument("--only", choices=["gate", "views"])
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for kind in ([args.only] if args.only else ["gate", "views"]):
            output = args.out / kind
            ref = None
            if kind == "gate":
                ref = json.loads((PRIOR / "views/comparison.json").read_bytes())["editions"]["after"]
            editions = {name: render(browser, url, output / name, name == "after", ref)
                        for name, url in [("before", args.before), ("after", args.after)]}
            compare(output, editions, ref is not None)


if __name__ == "__main__":
    main()
