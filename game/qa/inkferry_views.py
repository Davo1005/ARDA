"""Replay the ferry survey in both renderers and verify the original triangle stream."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldspoke_views import ART, CANVAS, IDENTITY, LOAD, OPEN, measure, save, sha
from kilnmark_scout import VIEWS

WORLD = "stockholm"
PRIOR = Path(__file__).resolve().parents[1] / "verification/arda-worlds/kilnmark/ferry/cameras.json"
NEW = ["inkferry-" + k for k in ("turn", "waybill", "printer", "proofs", "crossing")]
DETAIL = ("exit", "quay-sign", "turn", "bank", "door", "master", "cargo", "high")
EXTRA = {
    "out": (-10.45, -8.65, -pi / 2),
    "quay-sign": (-10.45, -8.65, atan2(-5.33, -2.22)),
    "corner": (-10.45, -4.04, atan2(1.54, 1.035)),
    "press": (-10.45, -3.005, pi / 2),
    "master": (-7.15, .8, pi / 2),
    "cargo": (-7.15, -1.27, pi / 2),
    "high": (-6.91, .8, pi),
    "sheets": (-6.91, -.52, pi / 2),
}
SCENE = IDENTITY.replace("['goldspoke-repair','courier-yard']", json.dumps(NEW)).replace("after?2:0", "after?5:0")


# Keep the final scene and rebuild only the sunlight texture with the original
# geometry. This separates light on the cabinet from the ink on the gable.
RESTORE_SHADOW = """async removed=>{
  const {scene,world,depot:v}=view,gl=v.gl;
  const {worldTriangles}=await import('/depot-renderer.js');
  const geometry=worldTriangles({...scene,meshes:scene.meshes.filter(m=>!removed.includes(m.id)),instances:scene.instances.filter(i=>!removed.includes(i.mesh))},world);
  const b=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,b);
  gl.bufferData(gl.ARRAY_BUFFER,geometry.data,gl.STATIC_DRAW);
  v.sunlight.bake(b,geometry,v.program,v.attributes);
  gl.deleteBuffer(b);
  gl.activeTexture(gl.TEXTURE2);
  gl.bindTexture(gl.TEXTURE_2D,v.sunlight.texture);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindBuffer(gl.ARRAY_BUFFER,v.staticBuffer);
}"""


def shadow_control(page, folder, poses):
    target = folder / "relit"
    target.mkdir(exist_ok=True)
    page.evaluate(RESTORE_SHADOW, NEW)
    images = page.evaluate(ART, {key: poses[key] for key in ("print", "high")})
    files = {}
    for name, pixels in images.items():
        info = {}
        save(target, name, pixels, info)
        files[name] = info["sha256"]
    return files


def cameras():
    poses = {k: dict(x=x, y=0, z=z, yaw=yaw, crouch=False, zoom=1, active=False)
             for k, (x, z, yaw) in {**VIEWS, **EXTRA}.items()}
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
        if mode == "webgl":
            relit = shadow_control(page, folder, shots)
    page.close()
    assert not errors, errors
    print(folder.name, revision, geometry, len(shots), flush=True)
    return dict(mapRevision=revision, geometry=geometry, shots=shots, relit=relit)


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
        for tag in ("quay", "ticket", "porch", "pavilion", "table", "post"):
            assert changes[tag]["pixels"] == 0, (mode, tag, changes[tag])
        # Only distant paint to the left of each post and the wall to the
        # right of the bridge jamb may change in these three views.
        for tag, limit in (("arrow", 261), ("gap", 135)):
            assert changes[tag]["boundsLTRB"][2] <= limit, (mode, tag, changes[tag])
        assert changes["bridge"]["boundsLTRB"][0] >= 500
        for tag in DETAIL:
            for suffix in ("", "-low"):
                assert changes[tag + suffix]["strong"] > 100, (mode, tag, suffix)
    for tag in ("print", "high"):
        controls = []
        for side, data in editions.items():
            path = output / side / "relit" / (tag + ".webp")
            assert sha(path.read_bytes()) == data["relit"][tag]
            if side == "before":
                assert data["relit"][tag] == data["shots"][tag]["webgl"]
            with Image.open(path) as pic:
                controls.append(pic.convert("RGB"))
        box = ImageChops.difference(*controls).getbbox()
        report.setdefault("sameShadowBounds", {})[tag] = box
    assert 0 < report["sameShadowBounds"]["print"][3] < 110
    assert 0 < report["changes"]["canvas"]["print"]["boundsLTRB"][3] < 110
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
