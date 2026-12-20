"""Compare both Spindle market approaches with the checked Breakline publication.

Run ParallaxArrivals --world spindle for each publication first.
"""
import argparse
import gzip
import hashlib
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from playwright.sync_api import sync_playwright

from breakline_visibility import (ARCHIVE, KESTREL, OPEN, SAMPLE, SURVEY, VIEWS, archived, capture, checked,
                                  corner_hits, load, local_views, measure, native, original, probe_path, race_views,
                                  runs, sample_floor, shoulder, summarize, verify_inputs, verify_shoulders,
                                  view_pair, write)

ART = "spindle-gullwing"
BUILDINGS, DOOR, STRIPES = "cape-buildings", "cape-auction-hall-fittings", "spindle-tidemark"
PARTS = {
    "pipe": (BUILDINGS, 934, 946), "clips": (BUILDINGS, 946, 964),
    "south": (DOOR, 1000, 1042), "north": (DOOR, 1156, 1198), "paint": (STRIPES, 0, 124),
}
BASE = ARCHIVE / "breakline"
WINDOW = range(92, 107)
DOORS = {"c5-a5": WINDOW, "c8-a7": range(344, 349), "c7-a8": range(217, 245)}
FAMILIES = {"contact": 2328, "parked": 424, "equipment": 4154, "edge": 1752}


def baseline(work):
    """Use old measurements only after checking the build, input tapes and complete edit chain."""
    report = load(BASE / "motion/breakline-sight.json")
    equipment = load(work / "before-equipment.json")
    assert all(equipment[k] == v for k, v in report["builds"]["after"].items())
    for name in ("contact", "parked", "shoulder", "shoulder-held"):
        with gzip.open(BASE / f"native/after-spindle-{name}.json.gz", "rb") as source:
            assert json.load(source)["assignments"] == load(work / f"before-{name}.json")["assignments"]
    ref = report["reference"]
    tidemark = ARCHIVE / "tidemark/motion"
    poses = checked(tidemark, ref["poses"])
    assert all(poses[k] == equipment[k] for k in ("sites", "routes"))
    history = {m: {k: row["after"] for k, row in rows.items()}
               for m, rows in checked(tidemark, ref["samples"]).items()}
    edge = checked(BASE / "motion", report["edgeBaseline"])
    for mode in VIEWS:
        history[mode].update(edge[mode])
    for name, receipt in (("rebate", ref["rebate"]), ("fender", ref["fender"]), ("breakline", report["changes"])):
        for mode, records in checked(ARCHIVE / name / "motion", receipt).items():
            for key, edit in records.items():
                assert history[mode][key] == edit["before"]
                history[mode][key] = edit["after"]
    assert sum(map(len, history.values())) == report["pairedComparisons"] == 25974
    return history


def mark(key, label):
    if key.startswith("c5-a5-") and label["site"] == "aim":
        return label["tick"] in (96, 97, 98, 104)
    return key in {f"street-{side}/{face}/{posture}/out/{tick}" for face in ("west", "east")
                   for side in ("south", "north") for posture, tick in (("SS", 22), ("CC", 29))}


def opened(browser, url, mode, unarmed=False):
    width, height, smooth = VIEWS[mode]
    page = browser.new_page(viewport={"width": width, "height": height})
    if unarmed:
        def hide_item(route):
            result = route.fetch()
            text = result.text()
            call = "base.faces.concat(faces)"
            assert text.count(call) == 1
            route.fulfill(response=result, body=text.replace(call, "item === prop ? base.faces : " + call))
        page.route("**/loadout-model.js*", hide_item)
    page.goto(url.rstrip("/") + "/health")
    revision = page.evaluate(OPEN.replace("gyumri", SURVEY.world))
    page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
    return page, revision


def capture_all(url, work, edition, mode, history):
    before = edition == "before"
    folder = work / edition / mode
    folder.mkdir(exist_ok=True, parents=True)
    equipment, moving, held = [load(work / f"{edition}-{g}.json") for g in SURVEY.groups]
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, rev = opened(browser, url, mode)
        assert rev == equipment["revision"] == moving["mapRevision"] == held["mapRevision"]
        if mode == "640-off":
            ids = [BUILDINGS, DOOR, STRIPES]
            meshes = page.evaluate("ids=>Object.fromEntries(view.scene.meshes.filter(m=>ids.includes(m.id))"
                                   ".map(m=>[m.id,m]))", ids)
            assert set(meshes) == set(ids)
            write(work / f"{edition}-parts.json", meshes)
            write(work / f"{edition}-grid.json", SURVEY.floor_grid(page, rev))
        cache, floors, changes = {}, {}, {}
        for family, count in FAMILIES.items():
            if family == "edge":
                inputs, labels = shoulder(page, work, edition, rev)
            elif family == "equipment":
                inputs, labels = local_views(page, equipment)
            else:
                inputs, labels = race_views(page, moving, held, family == "parked", SURVEY)
            assert len(inputs) == len(labels) == count
            if mode == "640-off":
                if family == "edge":
                    write(work / f"{edition}-shoulder-floors.json", sample_floor(page, inputs))
                else:
                    floors.update(sample_floor(page, inputs))
            if before:
                fresh = {k: v for k, v in inputs.items() if
                         (k.startswith("c5-a5-") and labels[k]["tick"] in WINDOW) or mark(k, labels[k])}
                actual = capture(page, fresh, cache)
                assert all(row == history[k] for k, row in actual.items())
                rows = {k: history[k] for k in inputs}
            else:
                base = load(work / "before" / mode / (family + ".json"))
                assert base["labels"] == labels
                rows = capture(page, inputs, cache)
                old = base["rows"]
                changes.update({k: (inputs[k], old[k], r) for k, r in rows.items() if old[k] != r})
                lost = [k for k, r in rows.items() if old[k]["onBody"] and not r["onBody"]]
                print(mode, family, "lost", len(lost), lost[:6], flush=True)
            photos = {}
            if mode == "640-off":
                for k, meta in labels.items():
                    if mark(k, meta):
                        name = k.replace("/", "-") + ".png"
                        original(page, inputs[k]).save(folder / name)
                        photos[k] = name
            write(folder / (family + ".json"), dict(revision=rev, labels=labels, rows=rows, photos=photos))
            print(edition, mode, family, count, len(changes), flush=True)
        if floors:
            write(work / f"{edition}-floors.json", floors)
        if not before:
            isolate(page, work, folder, changes)


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, replace(KESTREL, world=SURVEY.world))
    for name in ("contact", "parked", "shoulder", "shoulder-held", "doors", "doors-held"):
        shutil.copyfile(ledgers / f"{edition}-spindle-{name}.json", work / f"{edition}-{name}.json")
    history = baseline(work) if edition == "before" else {}
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(capture_all, url, work, edition, mode, history.get(mode)) for mode in VIEWS]
        for job in jobs:
            job.result()


def prepare(page, work):
    """Map each changed vertex to a single independent part of the earlier mesh."""
    before = load(work / "before-parts.json")
    after = page.evaluate("ids=>Object.fromEntries(view.scene.meshes.filter(m=>ids.includes(m.id))"
                          ".map(m=>[m.id,m]))", list(before))
    original, groups = {}, {}
    for name, a in before.items():
        b = after[name]
        assert a["faces"] == b["faces"]
        changed = {i for i, (p, q) in enumerate(zip(a["vertices"], b["vertices"], strict=True)) if p != q}
        picked = set()
        for part, (mesh, start, end) in PARTS.items():
            if mesh != name:
                continue
            indices = {i for f in a["faces"][start:end] for i in f["indices"]}
            assert indices <= changed and not picked & indices
            picked.update(indices)
            groups[part] = dict(mesh=name, first=start, faces=end-start, vertices=len(indices))
            original[part] = [name, [[i, a["vertices"][i]] for i in sorted(indices)]]
        assert changed == picked
    count = page.evaluate("""([parts,art])=>{
        const s=view.scene, extra=s.meshes.find(m=>m.id===art);
        if (extra && !extra.decoration) throw Error('Unexpected physical part');
        window.swapParts=selected=>{
            const meshes=s.meshes.map(m=>{
                if (m.id===art) return selected.includes("art") ? m : {...m,faces:[]};
                const vertices=m.vertices.slice();
                let edit=false;
                for (const [key,[name,old]] of Object.entries(parts)) if(name===m.id&&!selected.includes(key)) {
                    for (const [i,p] of old) vertices[i]=p;
                    edit=true;
                }
                return edit ? {...m,vertices} : m;
            });
            view.depot.setScene({...s,meshes},"cape-town");
        };
        return extra?.faces.length ?? 0;
    }""", [original, ART])
    groups["art"] = dict(mesh=ART, faces=count)
    return groups


def isolate(page, work, folder, changes):
    groups = prepare(page, work)
    page.evaluate("()=>swapParts([])")
    source = SAMPLE.replace("return {body:r.v.length", "return {pixels:Array.from(r.v),body:r.v.length")
    assert source != SAMPLE
    page.evaluate("src=>{window.readBody=(0,eval)(src)}", source)
    queries = {k: t[0] for k, t in changes.items()}
    previous = measure(page, queries)
    page.evaluate("()=>view.depot.setScene(view.scene,'cape-town')")
    current = measure(page, queries)
    masks = {}
    for k, (_, x, y) in changes.items():
        a, b = [{p // 256: p % 256 for p in rows[k].pop("pixels", [])} for rows in (previous, current)]
        assert previous[k] == x and current[k] == y, k
        assert len(a) == x["body"] and len(b) == y["body"]
        if a != b:
            common = a.keys() & b.keys()
            masks[k] = dict(removed=sorted(a.keys() - b.keys()), added=sorted(b.keys() - a.keys()),
                            reduced=sorted(i for i in common if b[i] < a[i]),
                            increased=sorted(i for i in common if b[i] > a[i]))
    write(folder / "isolation.json", dict(reproduced=len(changes), groups=groups, masks=masks))
    print(folder.name, "exact changes", len(changes), "masks", len(masks), flush=True)


def extra_views(page, work, edition):
    """Run through the last previously obstructed centre on the market approach."""
    moving, held = (load(work / f"{edition}-{name}.json") for name in ("doors", "doors-held"))
    survey = replace(SURVEY, ticks=lambda a, pair, first: (DOORS[pair.rsplit("-", 1)[0]], []))
    q, labels = race_views(page, moving, held, False, survey)
    assert len(q) == 576
    first = {"c5-a5": 97, "c8-a7": 345, "c7-a8": 218}
    for label in labels.values():
        pair = label["assignment"].rsplit("-", 1)[0]
        assert label["pulse"] == label["sight"] == (label["tick"] >= first[pair])
    return {k: v for k, v in q.items() if labels[k]["site"] != "travel"}


def profile(url, work, edition, mode, unarmed):
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, rev = opened(browser, url, mode, unarmed)
        assert rev == load(work / f"{edition}-equipment.json")["revision"]
        inputs = extra_views(page, work, edition)
        frames = capture(page, inputs, {})
        key = "without" if unarmed else "normal"
        out = work / edition / mode
        out.mkdir(exist_ok=True, parents=True)
        write(out / f"focus-{key}.json", dict(revision=rev, frames=frames))
        if mode == "640-off":
            for k, pose in inputs.items():
                if "-ab/" in k and "/aim/" in k and k.endswith("/97"):
                    name = key + "-" + k.replace("/", "-") + ".png"
                    original(page, pose).save(out / name)
        if unarmed or edition == "before":
            return
        # A given part can obscure another. Exercise all 32 subsets of the five independent edits.
        groups = prepare(page, work)
        short = {k: v for k, v in inputs.items() if "/aim/" in k and int(k.rsplit("/", 1)[1]) in (96, 97, 98)}
        controls = {}
        for mask in range(1 << len(PARTS)):
            active = [name for i, name in enumerate(PARTS) if mask & (1 << i)]
            page.evaluate("active=>swapParts(active)", active)
            controls["+".join(active) or "prior"] = capture(page, short, {})
        page.evaluate("()=>view.depot.setScene(view.scene,'cape-town')")
        restored = capture(page, short, {})
        baseline_frames = load(work / "before" / mode / "focus-normal.json")["frames"]
        assert all(controls["prior"][k] == baseline_frames[k] and restored[k] == frames[k] for k in short)
        controls["all"] = restored
        write(out / "effects.json", dict(groups=groups, variants=controls))
        print(mode, "A5", {k: [v[f"c5-a5-ab/a5/aim/{i}"]["body"] for i in (96, 97, 98)]
                           for k, v in controls.items() if k in ("prior", "all")}, flush=True)


def profiles(url, work, edition):
    def task(mode):
        for unarmed in (False, True):
            profile(url, work, edition, mode, unarmed)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(task, VIEWS))


def contact_mesh(page):
    """Match the renderer's floor-face eligibility and transformed contact geometry."""
    return page.evaluate("""id=>{
        const s=view.scene, all=new Map(s.meshes.map(m=>[m.id,m])), fixed=[], shutter=[];
        for(const inst of s.instances){
            const m=all.get(inst.mesh);
            if(m.decoration)continue;
            for(const f of m.floorFaces??m.faces){
                const pts=f.indices.map(i=>m.vertices[i]), h=pts[0][1], y=inst.position[1]+inst.scale[1]*h;
                if(y<-.25||y>.15||!pts.every(v=>Math.abs(v[1]-h)<.001))continue;
                if(m.id===id && pts.every(([x,y,z])=>x>7.25&&x<7.4&&(z>-1.1&&z<1||z>5&&z<7.1))){
                    if(inst.rotationY||inst.scale.some(v=>v!==1)||inst.position.some(v=>v!==0))
                        throw Error("Unexpected shutter transform");
                    shutter.push([f.material,pts]);
                }else fixed.push([inst.mesh,inst.position,inst.scale,inst.rotationY,f.material,pts]);
            }
        }
        return {fixed,shutter};
    }""", DOOR)


def verify_floor(work, urls, builds):
    entries, grids, hashes = {}, {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in urls.items():
            page, revision = opened(browser, url, "640-off")
            grid = load(work / f"{edition}-grid.json")
            assert revision == builds[edition]["revision"] == grid["revision"]
            groups = contact_mesh(page)
            entries[edition] = groups
            rows = page.evaluate("""bounds=>{
                const result=[];
                for(const [a,b,c,d]of bounds)for(let x=a*10;x<=b*10;x++)for(let z=c*10;z<=d*10;z++)
                    result.push([x,z,view.floorAt(x/10,z/10),view.floorAt.heightAt(x/10,z/10)]);
                return result;
            }""", grid["boundsMetres"])
            raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
            assert hashlib.sha256(raw).hexdigest() == grid["sha256"] and len(rows) == 42844
            hashes[edition], grids[edition] = grid["sha256"], rows
            page.close()
    assert entries["before"]["fixed"] == entries["after"]["fixed"]
    changes = [[a, b] for a, b in zip(grids["before"], grids["after"], strict=True) if a != b]
    assert changes == [[[73, z, "capeArt-oak", .030000000000000027], [73, z, "granite", -.025]]
                       for z in range(-10, 10)]
    for data in entries.values():
        assert len(data["shutter"]) == 6
        assert all(7.25 < x < 7.70 and (-8 <= z <= 1 or 5 <= z <= 8) for _, pts in data["shutter"] for x, y, z in pts)
    return dict(positions=42844, sha256=hashes, changes=changes, fixed=len(entries["before"]["fixed"]),
                footprints={e: v["shutter"] for e, v in entries.items()}, accessibleChanges=0,
                boundsMetres=grid["boundsMetres"], method=grid["method"],
                proof="All other horizontal contacts match. The six shutter undersides sit within "
                      "the walls' Z ranges of −8 to 1 and 5 to 8, between the east face at 7.25 and player "
                      "centre clearance at 7.70. The old oak has given way to granite at X 7.3.")


def report_doors(work, out, builds):
    for tape in ("doors", "doors-held"):
        old, new = [load(work / f"{e}-{tape}.json") for e in builds]
        assert old["assignments"] == new["assignments"] and len(old["assignments"]) == 6
        for rows, build in zip((old, new), builds.values(), strict=True):
            assert rows["mapRevision"] == build["revision"] and rows["serverSha256"] == build["serverSha256"]
    samples, influences, traces, photos = {}, {}, {}, []
    counts = {style: Counter() for style in ("normal", "without")}
    dropped = []
    for mode in VIEWS:
        mode_dir = work / "after" / mode
        effects = load(mode_dir / "effects.json")
        combinations = effects["variants"]
        assert len(combinations) == 33 and all(len(rows) == 12 for rows in combinations.values())
        traces[mode], samples[mode] = {}, {}
        influences[mode] = {
            key: {seat: [values[f"c5-a5-ab/{seat}/aim/{tick}"]["body"] for tick in (96, 97, 98)]
                  for seat in ("c5", "a5")} for key, values in combinations.items()}
        for rows in combinations.values():
            for k, value in rows.items():
                assert value == rows[k.replace("-ab/", "-ba/")], k
        for style in counts:
            a, b = [load(work / e / mode / f"focus-{style}.json") for e in builds]
            assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
            assert a["frames"].keys() == b["frames"].keys() and len(a["frames"]) == 384
            frames = {}
            traces[mode][style] = {}
            for k, x in a["frames"].items():
                y = b["frames"][k]
                path, tick_s = k.rsplit("/", 1)
                tick = int(tick_s)
                pair = k.split("/", 1)[0].rsplit("-", 1)[0]
                trace = traces[mode][style].setdefault(path, dict(before=[], after=[]))
                assert DOORS[pair][len(trace["before"])] == tick
                trace["before"].append(x["body"])
                trace["after"].append(y["body"])
                assert x["unobstructed"] == y["unobstructed"] and x["box"] == y["box"]
                stats = counts[style]
                stats["pairs"] += 1
                stats["newlyVisible"] += not x["onBody"] and bool(y["onBody"])
                stats["gained"] += y["body"] > x["body"]
                stats["fewer"] += y["body"] < x["body"]
                if (x["onBody"] and not y["onBody"]) or (x["body"] and not y["body"]):
                    dropped.append([style, mode, k, x["body"]])
                if pair == "c5-a5" and tick in (97, 98):
                    assert y["onBody"] and y["body"] >= x["body"], k
                    if style == "normal" and "/a5/" in path:
                        assert x["body"] == ((5, 5) if mode == "360-off" else (12, 16))[tick-97]
                if k in combinations["all"] and style == "normal":
                    assert x == combinations["prior"][k] and y == combinations["all"][k]
                frames[k] = dict(before=x, after=y)
                if mode == "640-off" and "-ab/" in k and k.endswith("/aim/97"):
                    name = style + "-" + k.replace("/", "-") + ".png"
                    item = view_pair(out, work, mode, style + "/" + k, name, frames[k], True)
                    photos.append({**item, "beforeBody": x["body"]})
            samples[mode][style] = frames
        samples[mode]["combinations"] = combinations
    return dict(ticks={k: list(t) for k, t in DOORS.items()}, counts=counts, lost=dropped,
                bodyPixels=traces, photos=photos, effects96to98=influences, samples=archived(out, "doors.json.gz", samples),
                method="Both team assignments and observers. Native fixes actor coordinates at the recorded "
                       "tick. Aim uses interpolated rival movement. Without suppresses only carried-item faces. "
                       "At 96–98 compare all 32 combinations of the edits with extra art hidden. Prior uses "
                       "all earlier vertices. All restores the complete new scene including the plaques. "
                       "Assignment counts match individually in the 32 variants and final scene.")


def seal(work, urls):
    builds, traces, lookup = verify_inputs(work, SURVEY)
    extra_feet = verify_shoulders(work, builds)
    reference = baseline(work)
    grid = verify_floor(work, urls, builds)
    out = work / "sealed"
    (out / "photos").mkdir(parents=True, exist_ok=True)
    doors = report_doors(work, out, builds)
    counts, changed, photos = {}, {}, []
    total = Counter()
    for mode in VIEWS:
        control = load(work / "after" / mode / "isolation.json")
        masks = control.pop("masks")
        groups, edits, lost = {}, {}, {}
        for family, size in FAMILIES.items():
            a, b = [load(work / e / mode / f"{family}.json") for e in builds]
            assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
            assert a["labels"] == b["labels"] and a["photos"] == b["photos"]
            assert a["rows"].keys() == b["rows"].keys() == a["labels"].keys()
            assert len(b["rows"]) == size
            assert all(reference[mode][k] == row for k, row in a["rows"].items())
            stats, changes, losses = summarize(a["rows"], a["labels"], b["rows"], masks)
            stats["gainedBodyPixels"] = sum(y["body"] > a["rows"][k]["body"] for k, y in b["rows"].items())
            total.update(stats)
            groups[family] = stats
            edits.update(changes)
            lost.update(losses)
            for k, name in a["photos"].items():
                paths = [work / e / mode / name for e in builds]
                pair = dict(before=a["rows"][k], after=b["rows"][k])
                photo = view_pair(out, work, mode, k, name, pair, paths[0].read_bytes() != paths[1].read_bytes())
                photo["files"].setdefault("before", photo["files"]["after"])
                photos.append({**photo, "beforeBody": pair["before"]["body"], "pulse": a["labels"][k]["pulse"]})
        assert len(edits) == control["reproduced"] and masks.keys() <= edits.keys()
        counts[mode] = dict(checks=groups, isolation=control, losses=lost)
        changed[mode] = edits

    report = dict(builds=builds, world=SURVEY.world, nativeWalks=len(traces["routes"]), nativeMatched=True,
                  pairedComparisons=total["pairs"], totals=total, modes=counts, photos=photos, doors=doors,
                  floorLookup=lookup, traverseFeet=extra_feet, floorGrid=grid, centreHits560to566=corner_hits(traces),
                  baseline="Breakline", changes=archived(out, "changes.json.gz", changed),
                  methods=[
                      "Check the native input tapes and both build hashes before reconstructing the baseline "
                      "from the Tidemark, Rebate, Fender and Breakline records. Recapture the market window "
                      "and selected local views before using the saved readings on the other poses.",
                      "Keep all 192 walks in both directions and standing and crouched posture pairs. "
                      "The Breakline C2/A8 crouched controls toggle posture on recorded standing poses and "
                      "carry no native pulse flag. Aim points toward the rival. Travel retains walking yaw.",
                      "For each changed reading restore just the old vertices and hide the new decoration. "
                      "Reinstate the complete scene. Require the two exact alpha masks and actor-dependent "
                      "colours. Pixel runs are [start,length] using zero-based y * width + x. The door "
                      "focus series overlaps some regular comparisons and is counted separately."
                  ])
    write(out / "gullwing-sight.json", report)
    print(dict(total), doors["counts"], "focused losses", doors["lost"][:10], flush=True)
    assert total["pairs"] == 25974 and not total["lostActors"] and not doors["lost"]
    assert not total["removedPixels"] and not total["reducedAlpha"]
    assert all(not group["fewer"] for group in doors["counts"].values())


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
    urls = dict(before=args.before_url, after=args.after_url)
    for edition, url in urls.items():
        if args.stage in (edition, "all"):
            run(url, getattr(args, edition + "_publication"), args.ledgers, work, edition)
            profiles(url, work, edition)
    if args.stage in ("seal", "all"):
        seal(work, urls)


if __name__ == "__main__":
    main()
