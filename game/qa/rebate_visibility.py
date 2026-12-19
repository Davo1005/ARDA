"""Verify Spindle market shutter visibility against the archived Tidemark release.

Run ParallaxArrivals --world spindle for each publication first. The optional
--stage switch allows the before run to finish while the next build publishes.
After sealing, use --edge-proof AFTER_URL WORK to export body pixel coordinates.
"""
import argparse
import gzip
import hashlib
import json
import shutil
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from tidemark_visibility import TIDEMARK
from wildleaf_visibility import (KESTREL, OPEN, SAMPLE, VIEWS, archived, load, local_views,
                                 measure, native, original, probe_path, race_views, sample_floor,
                                 verify_inputs, view_pair, write)

HISTORY = Path(__file__).resolve().parents[1] / "verification/arda-worlds/tidemark/motion"
WINDOW = range(92, 103)
HALL = "cape-auction-hall-fittings"
SURVEY = TIDEMARK


def archived_run(work):
    """Use old readings only for the very same build, native movement and sight."""
    report = load(HISTORY / "tidemark-sight.json")

    def checked(name):
        item = report[name]
        data = (HISTORY / item["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == item["sha256"]
        return json.loads(gzip.decompress(data))

    equipment = load(work / "before-equipment.json")
    assert all(equipment[k] == v for k, v in report["builds"]["after"].items())
    controls = checked("inputs")
    for key in ("sites", "routes"):
        assert controls[key] == equipment[key]
    for name, key in (("contact", "assignments"), ("parked", "parked")):
        assert controls[key] == load(work / f"before-{name}.json")["assignments"]
    samples = checked("samples")
    assert sum(map(len, samples.values())) == report["pairedComparisons"] == 20718
    return {m: {k: v["after"] for k, v in rows.items()} for m, rows in samples.items()}


def photograph(key, label):
    if label["site"] == "aim" and label["assignment"].startswith("c5-a5-"):
        return label["tick"] in (96, 97, 98)
    return key in {
        "street-north/east/SS/out/22", "street-north/west/SS/out/22",
        "street-north/east/CC/out/29", "street-north/west/CC/out/29",
    }


def record(url, work, edition, mode, history):
    before = edition == "before"
    dest = work / edition / mode
    dest.mkdir(parents=True, exist_ok=True)
    width, height, smooth = VIEWS[mode]
    equipment, moving, parked = [load(work / f"{edition}-{g}.json") for g in SURVEY.groups]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SURVEY.world))
        assert revision == equipment["revision"] == moving["mapRevision"] == parked["mapRevision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        if mode == "640-off":
            hall = page.evaluate("id=>view.scene.meshes.find(m=>m.id===id)", HALL)
            write(work / f"{edition}-hall.json", hall)
        all_queries, floors, saved, cache = {}, {}, {}, {}
        for family in ("contact", "parked", "equipment"):
            if family == "equipment":
                inputs, labels = local_views(page, equipment)
            else:
                inputs, labels = race_views(page, moving, parked, family == "parked", SURVEY)
            assert len(inputs) == SURVEY.expected[SURVEY.groups.index(family)]
            all_queries.update(inputs)
            if mode == "640-off":
                floors.update(sample_floor(page, inputs))
            tokens = {k: json.dumps(q, sort_keys=True, separators=(",", ":")) for k, q in inputs.items()}
            fresh = {k for k in inputs if family == "contact" and k.startswith("c5-a5-")
                     and labels[k]["tick"] in WINDOW}
            if before:
                assert all(k in fresh for k in inputs if k not in history)
            check = fresh if before else inputs.keys()
            batch = {t: inputs[k] for k, t in tokens.items() if k in check and t not in cache}
            cache.update(measure(page, batch))
            rows = {k: cache[t] if k in check else history[k] for k, t in tokens.items()}
            if before:
                assert all(rows[k] == history[k] for k in fresh if k in history)
            else:
                prior = load(work / "before" / mode / f"{family}.json")
                assert prior["labels"] == labels
                base = prior["rows"]
                for key, value in rows.items():
                    if value != base[key]:
                        saved[key] = (inputs[key], base[key], value)
            photos = {}
            if mode == "640-off":
                for key, label in labels.items():
                    if photograph(key, label):
                        name = key.replace("/", "-") + ".png"
                        original(page, inputs[key]).save(dest / name)
                        photos[key] = name
            write(dest / f"{family}.json", dict(revision=revision, labels=labels, rows=rows, photos=photos))
            print(edition, mode, family, len(rows), "t97", rows.get("c5-a5-ba/a5/aim/97", {}).get("body"),
                  "changed so far", len(saved), flush=True)
        if before:
            assert history.keys() <= all_queries.keys()
        if floors:
            write(work / f"{edition}-floors.json", floors)
            write(work / f"{edition}-grid.json", SURVEY.floor_grid(page, revision))
        if not before:
            isolate(page, work, dest, saved)


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, replace(KESTREL, world=SURVEY.world))
    for name in ("contact", "parked"):
        shutil.copyfile(ledgers / f"{edition}-spindle-{name}.json", work / f"{edition}-{name}.json")
    history = archived_run(work) if edition == "before" else {}
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode, history.get(mode)) for mode in VIEWS]
        for job in jobs:
            job.result()


def isolate(page, work, dest, saved):
    """Undo only the shifted vertices, then compare every changed pixel."""
    hall = load(work / "before-hall.json")
    new = page.evaluate("id=>view.scene.meshes.find(m=>m.id===id)", HALL)
    assert hall["faces"] == new["faces"]
    moved = {}
    for i, (a, b) in enumerate(zip(hall["vertices"], new["vertices"], strict=True)):
        assert a[1:] == b[1:]
        if abs(a[0] - b[0]) > 1e-12:
            x, y, z = a
            assert 7.25 < x < 7.55 and 0 <= y < 3.6 and abs(z - 6.03) < 1.05
            assert abs(b[0] - (7.25 + .40 * (x - 7.25))) <= 1e-12
            moved[str(i)] = a
    affected = [f for f in hall["faces"] if any(str(i) in moved for i in f["indices"])]
    assert len(moved) == 56 and len(affected) == 42
    assert Counter(f["material"] for f in affected) == {"capeArt-oak": 6, "capeArt-cedar": 36}
    assert all(str(i) in moved for f in affected for i in f["indices"])
    page.evaluate("""([id, moved])=>{
        const s=view.scene, meshes=s.meshes.map(m=>m.id!==id ? m : {
            ...m, vertices:m.vertices.map((v,i)=>moved[i] ?? v)
        });
        view.depot.setScene({...s, meshes},"cape-town");
    }""", [HALL, moved])
    source = SAMPLE.replace("return {body:r.v.length", "return {pixels:Array.from(r.v),body:r.v.length")
    assert source != SAMPLE
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", source)
    trials = {k: value[0] for k, value in saved.items()}
    reverted = measure(page, trials)
    page.evaluate("() => view.depot.setScene(view.scene, 'cape-town')")
    restored = measure(page, trials)
    losses, gains, reduced = {}, {}, {}
    for k, (_, old, current) in saved.items():
        a, b = [{p // 256: p % 256 for p in frames[k].pop("pixels", [])} for frames in (reverted, restored)]
        assert reverted[k] == old and restored[k] == current, k
        assert len(a) == old["body"] and len(b) == current["body"]
        if a.keys() - b.keys():
            losses[k] = len(a.keys() - b.keys())
        if b.keys() - a.keys():
            gains[k] = len(b.keys() - a.keys())
        dim = sum(b[i] < a[i] for i in a.keys() & b.keys())
        if dim:
            reduced[k] = dim
    write(dest / "isolation.json", dict(
        planeX=7.25, depthScale=.40, movedVertices=len(moved), affectedFaces=len(affected),
        reproduced=len(saved), removedPixels=losses, addedPixels=gains, reducedAlpha=reduced))
    print(dest.name, len(saved), "reverted", len(gains), "gains", len(losses), "losses", flush=True)


GRID_HASH = {
    "before": "56de7c7bd122c5a80c5dc8cdd63ac46f122c33001dfc1d963cbd2911f83486d7",
    "after": "916aec7010df8066b2a7605a1f2fd79e43b5959093fe589bf95840504d55c70f",
}


def floor_proof(work, builds, urls):
    """Check the full grid and every contact polygon, including between grid points."""
    data, records, changed = {}, {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in urls.items():
            page = browser.new_page()
            page.goto(url.rstrip("/") + "/health")
            revision = page.evaluate(OPEN.replace("gyumri", SURVEY.world))
            grid = load(work / f"{edition}-grid.json")
            assert revision == grid["revision"] == builds[edition]["revision"]
            assert grid["sha256"] == GRID_HASH[edition] and grid["positions"] == 42844
            rows = page.evaluate("""bounds => {
                const rows = [];
                for (const [a,b,c,d] of bounds) for (let x=10*a;x<=10*b;x++) for (let z=10*c;z<=10*d;z++)
                    rows.push([x,z,view.floorAt(x/10,z/10),view.floorAt.heightAt(x/10,z/10)]);
                return rows;
            }""", grid["boundsMetres"])
            raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
            assert hashlib.sha256(raw).hexdigest() == GRID_HASH[edition]
            data[edition] = rows
            # Mirror the renderer's contact-face selection, including instance transforms.
            records[edition] = page.evaluate("""async id => {
                const s=view.scene, meshes=new Map(s.meshes.map(m=>[m.id,m])), fixed=[], footprint=[];
                for (const instance of s.instances) {
                    const m=meshes.get(instance.mesh);
                    if (m.decoration) continue;
                    for (const f of m.floorFaces ?? m.faces) {
                        const p=f.indices.map(i=>m.vertices[i]), h=p[0][1];
                        const y=instance.position[1]+instance.scale[1]*h;
                        if (y<-.25 || y>.15 || !p.every(v=>Math.abs(v[1]-h)<.001)) continue;
                        if (m.id===id && p.every(([x,y,z])=>x>7.25 && x<7.37 && z>5 && z<7.1)) {
                            if (instance.rotationY || instance.scale.some(v=>v!==1) || instance.position.some(v=>v!==0))
                                throw Error("Unexpected door transform");
                            footprint.push([f.material,p]);
                        } else fixed.push([instance.mesh,instance.position,instance.scale,instance.rotationY,f.material,p]);
                    }
                }
                const arena=await (await fetch("/api/arena?world=cape-town")).json();
                const bytes=new TextEncoder().encode(JSON.stringify([fixed,arena.walkSurfaces]));
                const hash=await crypto.subtle.digest('SHA-256',bytes);
                return {wall:arena.blocks[6],footprint,otherPolygons:fixed.length,
                    otherPolygonsAndWalkSurfaces:[...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('')};
            }""", HALL)
            page.close()
            changed[edition] = records[edition].pop("footprint")
            assert Counter(mat for mat, _ in changed[edition]) == {"capeArt-oak": 1, "capeArt-cedar": 2}
            assert all(7.25 < x < 7.70 and 5 < z < 8 for _, points in changed[edition] for x, _, z in points)
    fixed = records["before"]
    assert fixed == records["after"] and fixed["wall"] == dict(x=7, z=6.5, w=.5, d=3, h=4.4)
    differences = [[a, b] for a, b in zip(data["before"], data["after"], strict=True) if a != b]
    expected = [[[73, z, "capeArt-oak", .030000000000000027], [73, z, "granite", -.025]]
                for z in range(51, 71)]
    assert differences == expected
    return dict(positions=grid["positions"], boundsMetres=grid["boundsMetres"], method=grid["method"],
                sha256=GRID_HASH, changes=differences, changedFootprints=changed, **fixed,
                playerRadius=.45, accessibleChanges=0,
                proof="All other horizontal contact polygons, transforms and walk surfaces agree. "
                      "The three changed shutter undersides lie within the z span of block 6, "
                      "between its east face x=7.25 and player clearance x=7.70. At x=7.3 the "
                      "old sheet read oak, while the exposed floor now reads granite.")


def seal(work, urls):
    builds, traces, lookup = verify_inputs(work, SURVEY)
    grid = floor_proof(work, builds, urls)
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    counts, sequences, changed, photos = {}, {}, {}, []
    for mode in VIEWS:
        matched = load(work / "after" / mode / "isolation.json")
        added = matched.pop("addedPixels")
        buckets, window, edits = {}, {}, {}
        for family in SURVEY.groups:
            a, b = [load(work / e / mode / f"{family}.json") for e in builds]
            assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
            assert a["labels"] == b["labels"] and a["photos"] == b["photos"]
            assert a["rows"].keys() == b["rows"].keys() == b["labels"].keys()
            stats = Counter()
            for k, label in b["labels"].items():
                x, y = a["rows"][k], b["rows"][k]
                assert x["unobstructed"] == y["unobstructed"] and x["box"] == y["box"]
                stats["pairs"] += 1
                stats["maskChanges"] += x["bodyHash"] != y["bodyHash"]
                stats["newlyVisible"] += not x["onBody"] and bool(y["onBody"])
                stats["lostActors"] += bool(x["onBody"]) and not y["onBody"]
                stats["addedPixels"] += added.get(k, 0)
                if x != y:
                    edits[k] = dict(before=x, after=y, addedPixels=added.get(k, 0))
                if label.get("assignment", "").startswith("c5-a5-") and label["tick"] in WINDOW:
                    path = k.rsplit("/", 1)[0]
                    series = window.setdefault(path, dict(before=[], after=[]))
                    assert label["tick"] == WINDOW.start + len(series["before"])
                    series["before"].append(x["body"])
                    series["after"].append(y["body"])
                    assert label["sight"] == label["pulse"] == (label["tick"] >= 97)
                    if "/a5/" in path and label["site"] in ("aim", "native") and label["tick"] <= 98:
                        assert bool(x["body"]) == bool(x["onBody"]) == (label["tick"] >= 98)
                        assert y["body"] == y["onBody"]
                        assert bool(y["body"]) == (label["tick"] >= 97)
                if k in b["photos"]:
                    photo = view_pair(out, work, mode, k, b["photos"][k], dict(after=y), True)
                    photos.append({**photo, "beforeBody": x["body"]})
            buckets[family] = dict(stats)
        assert len(window) == 12 and all(len(s["before"]) == len(WINDOW) for s in window.values())
        for marks in ("ab", "ba"):
            for camera in ("aim", "native"):
                sample = window[f"c5-a5-{marks}/a5/{camera}"]
                assert sample["before"][97 - WINDOW.start] == 0
                assert sample["after"][96 - WINDOW.start:99 - WINDOW.start] == (
                    [0, 5, 5] if mode == "360-off" else [0, 12, 16])
        assert len(edits) == matched["reproduced"]
        assert not matched["removedPixels"] and not matched["reducedAlpha"], mode
        assert not any(v["lostActors"] for v in buckets.values()), mode
        counts[mode], sequences[mode], changed[mode] = dict(checks=buckets, isolation=matched), window, edits

    total = Counter()
    for data in counts.values():
        for group in data["checks"].values():
            total.update(group)
    assert total["pairs"] == sum(SURVEY.expected) * len(VIEWS)
    history = load(HISTORY / "tidemark-sight.json")
    report = dict(builds=builds, world=SURVEY.world, nativeWalks=len(traces["routes"]),
                  nativeMatched=True, floorLookup=lookup, floorGrid=grid,
                  pairedComparisons=total["pairs"], totals=dict(total), modes=counts,
                  firstClearTick=97, firstTick=WINDOW.start, lastTick=WINDOW.stop - 1,
                  bodyPixels=sequences, photos=photos,
                  reference=dict(release="Tidemark", poses=history["inputs"], samples=history["samples"]),
                  changes=archived(out, "changes.json.gz", changed),
                  methods=[
                      "Check both seats in both assignments every tick from 92 through 102 inclusive. "
                      "Aim tracks torso bearing with 20 Hz interpolation. Native uses exact opponent pose. "
                      "Travel preserves the walking camera angle. Counts exclude boot shadows.",
                      "In both assignments verify the first A5 aimed and exact body and colour pixels "
                      "at tick 97, one tick earlier than before. A body edge can be visible while "
                      "the centre of the screen still shows the wall.",
                      "Reuse the Tidemark after readings only with matching publication, movement and sight. "
                      "Recapture the entire t92–102 window before the change and require exact agreement. "
                      "The compressed file stores changed readings only, keyed by resolution and pose.",
                      "For every changed reading reverse only the 56 vertices of the northern oak and cedar shutter. "
                      "Verify the former reading, restore the release scene and verify the new reading. "
                      "Test each occupied pixel and its alpha for loss. Count colour visibility separately."
                  ])
    write(out / "rebate-sight.json", report)
    print(dict(total), len(photos), "pairs of photos")


def edge_proof(after_url, directory):
    """Archive [x, y, alpha] in top-left pixel coordinates for the 640 x 360 doorway views."""
    work = Path(directory)
    rows = load(work / "after" / "640-off" / "contact.json")
    window = replace(SURVEY, ticks=lambda _, pair, first: (
        [96, 97, 98] if pair.startswith("c5-a5-") else [], []))
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": 640, "height": 360})
        page.goto(after_url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SURVEY.world))
        assert revision == rows["revision"] == load(work / "after-equipment.json")["revision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=640, height=360, smooth=False))
        moving, held = [load(work / f"after-{kind}.json") for kind in ("contact", "parked")]
        inputs, labels = race_views(page, moving, held, False, window)
        queries = {k: v for k, v in inputs.items() if labels[k]["site"] in ("aim", "native")}
        packed = page.evaluate("""qs => Object.fromEntries(
            Object.entries(qs).map(([k, q]) => [k, Array.from(stepSample(q).v)]))""", queries)
    assert len(packed) == 24
    points = {}
    for key, values in packed.items():
        reference = rows["rows"][key]
        data = b"".join(i.to_bytes(4, "little") for i in values)
        assert hashlib.sha256(data).hexdigest() == reference["bodyHash"]
        assert len(values) == reference["body"]
        points[key] = [[i // 256 % 640, i // 256 // 640, i % 256] for i in values]
    for key in points:
        if key.startswith("c5-a5-ab/"):
            assert points[key] == points[key.replace("-ab/", "-ba/")]
    # Both assignments are identical here, so retain one set of coordinates.
    episode = {k: v for k, v in points.items() if k.startswith("c5-a5-ab/")}
    assert len(episode["c5-a5-ab/a5/aim/97"]) == 12
    write(work / "sealed" / "episode.json", episode)
    print("Verified 24 masks and saved the 12 distinct camera/tick records")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for edition in ("before", "after"):
        parser.add_argument(edition + "_url")
    for name in ("before_publication", "after_publication", "ledgers", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage in (edition, "all"):
            run(getattr(args, edition + "_url"), getattr(args, edition + "_publication"),
                args.ledgers, work, edition)
    if args.stage in ("seal", "all"):
        seal(work, dict(before=args.before_url, after=args.after_url))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--edge-proof"]:
        if len(sys.argv) != 4:
            raise SystemExit("--edge-proof AFTER_URL WORK")
        edge_proof(*sys.argv[2:])
    else:
        main()
