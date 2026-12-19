"""Check the water route, both faces of the market and the receiver.

Run ParallaxArrivals --world spindle for each publication first.
After sealing, use --door-proof BEFORE_URL AFTER_URL WORK to isolate the north door.
"""
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from wildleaf_visibility import (OPEN, SAMPLE, Survey, load, main, measure, probe_path,
                                 race_views, write)


WINDOWS = {
    "c1-a6": ((345, 350), (557, 569)),
    "c6-a3": ((544, 554),),
    "c5-a5": ((92, 102), (368, 373), (395, 400)),
}


def sample_ticks(assignment, name, first):
    last = len(assignment["samples"]) - 1
    hold = {*range(first - 3, min(first + 13, last + 1)), last - 1, last}
    moving = set(hold)
    for side in ("cyanWindows", "amberWindows"):
        for start, end in assignment[side]:
            for edge in (start, end + 1):
                if edge <= last:
                    moving.update(range(max(0, edge - 2), min(edge + 3, last + 1)))
    for start, end in WINDOWS.get(name.rsplit("-", 1)[0], ()):
        moving.update(range(start, end + 1))
    return sorted(moving), sorted(hold)


def photo(label):
    if label["site"] != "aim":
        return False
    return label["tick"] in {
        "c1-a6-ab": (348, 560, 561, 565, 566),
        "c1-a6-ba": (561, 566),
        "c6-a3-ab": (548, 549),
        "c6-a3-ba": (549,),
        "c5-a5-ab": (96, 97),
        "c5-a5-ba": (97,),
    }.get(label["assignment"], ())


def floor_grid(page, revision):
    bounds = [(6, 14, -7, 7), (15, 25, -8, 4), (-8, 5, -10, -7), (-23, -21, -36, 36)]
    points = [[x, z] for a, b, c, d in bounds
              for x in range(10 * a, 10 * b + 1) for z in range(10 * c, 10 * d + 1)]
    rows = page.evaluate("""points => points.map(([u, v]) => {
        const x = u / 10, z = v / 10;
        return [u, v, view.floorAt(x, z), view.floorAt.heightAt(x, z)];
    })""", points)
    raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
    return dict(revision=revision, boundsMetres=bounds, positions=len(rows),
                sha256=hashlib.sha256(raw).hexdigest(),
                method="Visit each [xMin, xMax, zMin, zMax] in order. Step x then z in decimetres, "
                       "inclusive. Hash compact JSON rows [x dm, z dm, floorAt, heightAt].")


TIDEMARK = Survey(
    "cape-town", "spindle", "Tidemark", ("spindle-tidemark", "spindle-basin"), sample_ticks, photo,
    (4154, 2328, 424),
    "Check the shelter, the receiver from all four sides, both doors at each jamb, the east "
    "market corners, first slope rail, sunflower house and deck. Include both teams, directions "
    "and all four posture pairs. Follow both assignments through each sight change, including the "
    "C1/A6 five-tick interruption, C6/A3 receiver edge and C5/A5 wall crossing.",
    floor_grid=floor_grid,
)


def door_proof(before_url, after_url, directory):
    """Compare both old sliding doors independently at the native opening."""
    work = Path(directory)
    report = load(work / "sealed" / "tidemark-sight.json")
    ticks = list(range(95, 100))
    test = replace(TIDEMARK, ticks=lambda _, name, first: (ticks if name.startswith("c5-a5-") else [], []))
    records = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in (("before", before_url), ("after", after_url)):
            page = browser.new_page(viewport={"width": 640, "height": 360})
            page.goto(url.rstrip("/") + "/health")
            revision = page.evaluate(OPEN.replace("gyumri", test.world))
            assert revision == report["builds"][edition]["revision"]
            page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=640, height=360, smooth=False))
            page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
            moving, held = [load(work / f"{edition}-{kind}.json") for kind in ("contact", "parked")]
            inputs, labels = race_views(page, moving, held, False, test)
            assert len(inputs) == 12 * len(ticks)
            assert all(v["pulse"] == v["sight"] == (v["tick"] >= 97) for v in labels.values())
            controls = load(work / edition / "640-off" / "contact.json")["observations"]
            rows = {"original": measure(page, inputs)}
            assert all(v == controls[k] for k, v in rows["original"].items())
            for side in ("south", "north"):
                count = page.evaluate("""side=>{
                    const s=view.scene, m=s.meshes.find(p=>p.id==="cape-auction-hall-fittings");
                    const centre=side==="north"?6.03:-.03;
                    const faces=m.faces.filter(f=>!(
                        ["capeArt-oak","capeArt-cedar"].includes(f.material) &&
                        f.indices.every(i=>{
                            const [x,y,z]=m.vertices[i];
                            return x>7.25 && x<7.55 && y>=0 && y<3.6 && Math.abs(z-centre)<1.05;
                        })));
                    const meshes=s.meshes.map(p=>p.id===m.id?{...p,faces}:p);
                    view.depot.setScene({...s,meshes},"cape-town");
                    return m.faces.length-faces.length;
                }""", side)
                assert count == 42
                rows["without" + side.capitalize()] = measure(page, inputs)
            page.evaluate("() => view.depot.setScene(view.scene,'cape-town')")
            restored = measure(page, inputs)
            assert restored == rows["original"]
            records[edition] = rows
            page.close()
    body = {}
    for state, rows in records["before"].items():
        assert all(v["bodyHash"] == records["after"][state][k]["bodyHash"] for k, v in rows.items())
        body[state] = {path: [rows[f"{path}/{t}"]["body"] for t in ticks]
                       for path in sorted({k.rsplit("/", 1)[0] for k in rows})}
    for marks in ("ab", "ba"):
        for camera in ("aim", "native"):
            key = f"c5-a5-{marks}/a5/{camera}"
            assert body["original"][key][2] == body["withoutSouth"][key][2] == 0
            assert body["withoutNorth"][key][2] > 0
    write(work / "sealed" / "door-proof.json", dict(
        builds=report["builds"], ticks=ticks, firstClearTick=97, bodyPixels=body,
        method="Compare C5 and A5 with both mark assignments at 640 x 360 without smoothing. "
               "Remove only the 42 oak and cedar faces of one sliding door in the renderer at a time. "
               "Check the original readings before and after. All body masks agree across builds "
               "in each state. No changes to collision, positions or native sight.",
        finding="The northern door hides Cyan in Amber's aimed and exact views on the first tick "
                "of torso sight. Removing the southern door alone leaves the first tick hidden."))
    print("Verified northern door", body["original"]["c5-a5-ab/a5/aim"],
          body["withoutNorth"]["c5-a5-ab/a5/aim"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--door-proof"]:
        if len(sys.argv) != 5:
            raise SystemExit("--door-proof BEFORE_URL AFTER_URL WORK")
        door_proof(*sys.argv[2:])
    else:
        main(TIDEMARK, __doc__)
