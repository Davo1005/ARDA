"""Compare Cinder Library barricades, moving sight and archived narrow-screen controls.

Run ParallaxArrivals --world cinder for each publication before capturing its views.
"""
import base64
import hashlib
import json
from pathlib import Path
import struct
import zlib

from lampline_check import load
from wildleaf_visibility import Survey, main

ARCHIVE = Path(__file__).resolve().parents[1] / "verification/arda-worlds/errata/edges.json"
PHOTOS = {
    "c6-a8-ab": (201, 202, 220, 221, 244, 245, 390, 391, 499, 500),
    "c6-a8-ba": (280, 281, 298, 299, 319, 320),
    "c7-a8-ab": (212, 213, 325, 326),
    "c8-a6-ba": (42, 43, 75, 76),
}


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    hold = {first + dt for dt in range(-3, 13)} | {final - 1, final}
    ticks = set(hold)
    focus = name.startswith("c6-a8-")
    for direction in ("cyanWindows", "amberWindows"):
        for start, end in assignment[direction]:
            for edge in (start, end + 1):
                if edge <= final:
                    pad = 5 if focus else 3
                    ticks.update(range(edge - pad, edge + pad + 1))
    if focus:
        ticks.update(range(193, 254) if name.endswith("ab") else range(272, 329))
        hold.update(ticks)
    return sorted(ticks), sorted(hold)


def photo(label):
    kind = label["site"]
    if kind == "archive":
        return False
    name, t = label["assignment"], label["tick"]
    if kind == "aim":
        return t in PHOTOS.get(name, ())
    if kind == "parked":
        return (name, t) in {("c6-a8-ab", 536), ("c6-a8-ba", 629)}
    return kind == "travel" and (name, t) in {("c6-a8-ab", 202), ("c6-a8-ba", 281)}


def archive():
    """Replay each previous one-pixel and completely hidden recipient at the original yaw."""
    edges = load(ARCHIVE)
    reference = edges["editions"]["after"]
    masks = edges["masks"]["after"]["dense"]["360"]
    inputs, labels = {}, {}
    for name, hit in reference["denseHits"].items():
        pair, posture, aim = name.split("/")
        shooter, target = pair.split(">")
        assert hit["receiver"] == target
        px = edges["maskAtlas"][masks[name][target]]["visible"]
        if px > 1:
            continue
        roster = {seat: dict(**pose, id=seat, team="cyan" if seat[0] == "c" else "amber",
                             modelId="wayfinder", crouching=False, grounded=True, isMoving=False,
                             activeSlot=19, spawnSequence=1, wallContactSequence=0, pulseSequence=0)
                  for seat, pose in reference["seats"].items()}
        camera, actor = roster.pop(shooter), roster.pop(target)
        camera.update(yaw=hit["yaw"], crouching=posture[0] == "C")
        actor["crouching"] = posture[1] == "C"
        key = f"archive/{shooter}-{target}/{posture}/{aim}"
        # Put the actual recipient first for the shared floor sampler.
        inputs[key] = dict(camera=camera, target=target, actors=[actor, *roster.values()], timeMs=4500)
        labels[key] = dict(site="archive", source=name, prior360=px, yaw=hit["yaw"])
    assert len(inputs) == 58 and sum(v["prior360"] for v in labels.values()) == 26
    return inputs, labels


def check_archive(rows):
    """Use the single surviving pixel's screen index to test location as well as count."""
    edges = load(ARCHIVE)
    masks = edges["masks"]["after"]["dense"]["360"]
    matches = {}
    for row in rows.values():
        if row["site"] != "archive":
            continue
        name = row["source"]
        index, = masks[name].values()
        raw = zlib.decompress(base64.b64decode(edges["maskAtlas"][index]["zlibBase64"]))
        assert len(raw) == 2 * 360 * 204 // 8
        pixels = [8 * i + bit for i, value in enumerate(raw[:len(raw) // 2]) if value
                  for bit in range(8) if value & (1 << bit)]
        assert len(pixels) == row["prior360"] <= 1
        for edition in ("before", "after"):
            state = row[edition]
            # The Errata atlas stores coverage bits. The current probe additionally
            # packs each pixel's alpha into the low byte of its screen index.
            payload = b"".join(struct.pack("<I", i * 256 + state["alpha"]) for i in pixels)
            assert state["body"] == len(pixels) and hashlib.sha256(payload).hexdigest() == state["bodyHash"]
        matches[name] = [pixels[0] % 360, pixels[0] // 360] if pixels else None
    assert len(matches) == 58
    return dict(width=360, height=204, smooth=False, matchedXY=matches)


def mosaic_floor(page, revision):
    """Probe the final runner independently of the reader walk, which passes west of the inlay."""
    grid = [[x, z] for x in range(12700, 18401, 100) for z in range(-11000, -2099, 100)]
    rows = page.evaluate("""points => points.map(([u,v]) => {
        const x=u/1000, z=v/1000;
        return [u,v,view.floorAt(x,z),view.floorAt.heightAt(x,z)];
    })""", grid)
    raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
    return dict(revision=revision, positions=len(grid), sha256=hashlib.sha256(raw).hexdigest(),
                method="Both builds matched. Sample x 12700..18400 then z -11000..-2100 in 100 mm steps, "
                       "inclusive. Hash compact JSON rows [x mm, z mm, floorAt, heightAt].")


VELLUM = Survey(
    "cinder-library", "cinder", "Vellum", ("vellum-cues", "vellum-path"), sample_ticks, photo,
    (2964, 2460, 568, 58),
    "Walk both barricades and their inside gap from either side, in both directions and all four "
    "stance pairs. Sample feet in 10 cm bands there, then every 25 cm past the reader onto the mosaic. "
    "Also replay the 26 one-pixel and 32 hidden Wayfinder "
    "recipients from errata/edges.json in full rooms using their archived headings and postures. "
    "These are rendering controls, without a new damage simulation. C6/A8 holds also sample every "
    "selected moving tick including both short openings.",
    archive, check_archive, mosaic_floor,
)


if __name__ == "__main__":
    main(VELLUM, __doc__)
