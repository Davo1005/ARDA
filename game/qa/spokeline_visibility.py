"""Measure Frostwheel market cover and the deck from both teams' approach paths.

Run ParallaxArrivals --world frostwheel for each publication first.
After sealing, use --door-proof BEFORE_URL AFTER_URL WORK to isolate the market doorway.
"""
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from wildleaf_visibility import (OPEN, SAMPLE, Survey, load, main, measure, probe_path,
                                 race_views, write)


# Show the alternative assignment at the same times as the six sight changes.
CROSSINGS = (341, 342, 381, 382, 435, 436, 510, 511, 535, 536, 604, 605)
AIM_TICKS = {
    "c7-a2-ab": CROSSINGS,
    "c7-a2-ba": CROSSINGS,
    "c5-a5-ab": (512, 513, 514),
    "c5-a5-ba": (512, 513, 514),
    "c8-a2-ab": (493, 494, 495),
    "c8-a2-ba": (493, 494, 495),
}


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    hold = {*range(first - 3, min(first + 13, final + 1)), final - 1, final}
    if name == "c7-a2-ba":
        hold.update(t for t in CROSSINGS if t > first)
    moving = set(hold)
    for side in ("cyanWindows", "amberWindows"):
        for start, end in assignment[side]:
            for edge in (start, end + 1):
                if edge <= final:
                    moving.update(range(max(0, edge - 2), min(edge + 3, final + 1)))
    for tick in AIM_TICKS.get(name, ()):
        moving.update(range(tick - 2, tick + 3))
    return sorted(moving), sorted(hold)


def photo(label):
    name, tick, view = label["assignment"], label["tick"], label["site"]
    if view == "aim":
        return tick in AIM_TICKS.get(name, ())
    if view == "parked":
        return name == "c7-a2-ba" and tick in (511, 605)
    return view == "travel" and (name, tick) in {("c7-a2-ba", 342), ("c7-a2-ab", 511)}


def deck_floor(page, revision):
    """Cross both ramp seams and the narrow eastern lane beside the bakery."""
    points = [[x, z] for x in range(130, 181) for z in range(-180, -59)]
    rows = page.evaluate("""points => points.map(([u, v]) => {
        const x = u / 10, z = v / 10;
        return [u, v, view.floorAt(x, z), view.floorAt.heightAt(x, z)];
    })""", points)
    raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
    return dict(revision=revision, positions=len(rows), sha256=hashlib.sha256(raw).hexdigest(),
                method="Step x 130..180 then z -180..-60 in decimetres, inclusive. "
                       "Hash compact JSON rows [x dm, z dm, floorAt, heightAt].")


SPOKELINE = Survey(
    "montreal", "frostwheel", "Spokeline", ("spokeline-cues",), sample_ticks, photo,
    (3434, 2520, 408),
    "Sample the market and bakery corners and both feet of the deck in 10 cm bands. Check four "
    "jambs, the medics' chest and the press in 25 cm bands. Switch teams, direction and both "
    "players' postures. Compare both mark assignments at the six C7/A2 boundaries, the C5/A5 "
    "ramp opening and the C8/A2 wall crossing.",
    floor_grid=deck_floor,
)


def door_proof(before_url, after_url, directory):
    """Separate the historic east doorway stones from the new decorations."""
    work = Path(directory)
    ticks = list(range(342, 351))
    pair = "c7-a2-ba"
    test = replace(SPOKELINE, ticks=lambda _, name, first: (ticks if name == pair else [], []))
    builds = load(work / "sealed" / "spokeline-sight.json")["builds"]
    rows = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in (("before", before_url), ("after", after_url)):
            page = browser.new_page(viewport={"width": 640, "height": 360})
            page.goto(url.rstrip("/") + "/health")
            revision = page.evaluate(OPEN.replace("gyumri", test.world))
            assert revision == builds[edition]["revision"]
            page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=640, height=360, smooth=False))
            page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
            moving, held = [load(work / f"{edition}-{kind}.json") for kind in ("contact", "parked")]
            inputs, labels = race_views(page, moving, held, False, test)
            assert len(inputs) == 6 * len(ticks) and all(v["sight"] and v["pulse"] for v in labels.values())
            normal = measure(page, inputs)
            reference = load(work / edition / "640-off" / "contact.json")["observations"]
            assert all(normal[k] == reference[k] for k, v in labels.items() if v["tick"] <= 344)
            # Remove the new paint before suppressing its neighbouring trim.
            # Otherwise both editions would have different exposed surfaces.
            page.evaluate("""() => {
                const scene = view.scene;
                const meshes = scene.meshes.map(m => m.id === "spokeline-cues" ? {...m, faces: []} : m);
                view.depot.setScene({...scene, meshes}, "montreal");
            }""")
            plain = measure(page, inputs)
            assert all(plain[k]["bodyHash"] == v["bodyHash"] for k, v in normal.items())
            removed = page.evaluate("""() => {
                const scene = view.scene, hall = scene.meshes.find(m => m.id === "montreal-market-hall");
                const faces = hall.faces.filter(f => !(
                    ["ashlar", "sillStone"].includes(f.material) && f.indices.every(i => {
                        const [x, y, z] = hall.vertices[i];
                        return x > 13.56 && x < 14.52 && y >= 0 && y < 3.27 &&
                            ((z > .33 && z < 1.19) || (z > 4.81 && z < 5.67));
                    })));
                const meshes = scene.meshes.map(m => m.id === hall.id ? {...m, faces} :
                    m.id === "spokeline-cues" ? {...m, faces: []} : m);
                view.depot.setScene({...scene, meshes}, "montreal");
                return hall.faces.length - faces.length;
            }""")
            assert removed == 168
            without = measure(page, inputs)
            page.evaluate("() => view.depot.setScene(view.scene, 'montreal')")
            restored = measure(page, inputs)
            assert restored == normal
            page.close()
            rows[edition] = normal, plain, without
    result = {}
    for index, state in enumerate(("original", "withoutCues", "withoutStoneJambs")):
        old, new = [rows[e][index] for e in ("before", "after")]
        assert all(old[k]["bodyHash"] == v["bodyHash"] for k, v in new.items())
        result[state] = {
            f"{seat}/{view}": [new[f"{pair}/{seat}/{view}/{t}"]["body"] for t in ticks]
            for seat in ("a2", "c7") for view in ("aim", "native", "travel")
        }
    assert result["original"]["a2/aim"][:-1] == [0] * 8
    assert result["original"]["a2/aim"][-1] > 0 and min(result["withoutStoneJambs"]["a2/aim"]) > 0
    write(work / "sealed" / "door-proof.json", dict(
        builds=builds, assignment=pair, ticks=ticks, bothTorsoAndPulseClear=True, bodyPixels=result,
        method="640 x 360 without smoothing. Compare both views each tick in both builds. Body alpha "
               "hashes match across builds in each state. Hide the new paint and confirm no body "
               "mask changes. Also suppress the 168 ashlar and sillStone faces on the east jambs "
               "of montreal-market-hall in the probe, then restore the scene "
               "and check all original readings. No change to collision or the published scene.",
        finding="Amber's aimed view hides Cyan through tick 349 in both editions. Native torso sight "
                "opens at 342. With the stone jambs hidden Cyan is visible from 342."))
    print("Verified east doorway", result["original"]["a2/aim"], result["withoutStoneJambs"]["a2/aim"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--door-proof"]:
        if len(sys.argv) != 5:
            raise SystemExit("--door-proof BEFORE_URL AFTER_URL WORK")
        door_proof(*sys.argv[2:])
    else:
        main(SPOKELINE, __doc__)
