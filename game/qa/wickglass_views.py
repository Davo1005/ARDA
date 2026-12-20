"""Compare consecutive Cerulean Lift publications and isolate the three obstacles.

Run CeruleanArrivals for each build first. The CLI matches handline_views.py.
"""
import argparse
import hashlib
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from handline_views import CERULEAN
from highbeam_visibility import archived
from lampline_check import MODES, OPEN, SAMPLE, load, make_cases, native, original, probe_path, write
from sunletter_visibility import measure

ART = "wickglass-marker"
POST = "lisbon-street-lantern"
TICKS = (28, 36, 37, 38, 39)
RACES = ("c8A-a6B", "c8B-a6A")


def distinct(page, inputs):
    keys = {k: json.dumps(q, separators=(",", ":"), sort_keys=True) for k, q in inputs.items()}
    readings = measure(page, {name: inputs[k] for k, name in keys.items()})
    return {k: readings[name] for k, name in keys.items()}


def focus(inputs, contact):
    """Include controls even on the last tick when A3 no longer receives the pulse."""
    cases = {}
    for name in RACES:
        for t in TICKS:
            for eye, rival in (("c8", "a6"), ("a6", "c8")):
                full = inputs[f"{name}/{eye}/occupied/{rival}/{t}"]
                fewer = inputs[f"{name}/{eye}/without-a3/{rival}/{t}"]
                parked = next(a for a in full["actors"] if a["id"] == "a3")
                assert len(full["actors"]) == 15 and len(fewer["actors"]) == 14
                assert [a for a in full["actors"] if a["id"] != "a3"] == fewer["actors"]
                assert full["camera"] == fewer["camera"]
                assert all(parked[k] == v for k, v in contact["rosterAtSpawn"]["a3"].items())
                for roster in ("occupied", "without-a3"):
                    key = f"{name}/{eye}/{roster}/{rival}/{t}"
                    cases[key] = inputs[key]
                for roster in ("occupied", "recipient-alone"):
                    key = f"{name}/{eye}/{roster}/a3/{t}"
                    pose = {**full, "target": "a3"}
                    if roster == "recipient-alone":
                        pose["actors"] = [parked]
                    assert key not in inputs or inputs[key] == pose, key
                    cases[key] = pose
                duel = f"{name}/{eye}/aim/20Hz/{t}"
                cases[duel] = inputs[duel]
            direct = name.replace("a6", "a3")
            for eye in ("c8", "a3"):
                k = f"{direct}/{eye}/aim/20Hz/{t}"
                cases[k] = inputs[k]
    assert len(cases) == 120
    return cases


def sample_floor(page, inputs):
    points = {k: [[a["x"], a["z"]] for a in (q["camera"], *q["actors"])] for k, q in inputs.items()}
    points["lantern"] = [[6.55+x/100, -20.10+z/100] for x in range(-60, 61, 2) for z in range(-60, 61, 2)]
    readings = page.evaluate("""pts=>Object.fromEntries(Object.entries(pts).map(([k,rows])=>
      [k,rows.map(([x,z])=>[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z)])]))""", points)
    raw = json.dumps(readings, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return dict(grid=len(points["lantern"]), samples=sum(map(len, points.values())),
                sha256=hashlib.sha256(raw).hexdigest())


def scene_controls(page):
    return page.evaluate("""async ([post, art])=>{
      const {mesh,box,instance}=await import('/assets/depot/geometry.js');
      const map=await(await fetch('/assets/maps/lisbon.json')).json();
      const b=map.blocks.find(x=>x.id==='lisbon-lamp-2'), s=view.scene;
      const lamps=s.instances.filter(i=>i.mesh===post&&Math.abs(i.position[0]-b.x)<1e-6&&Math.abs(i.position[2]-b.z)<1e-6);
      if(lamps.length!==1 || lamps[0].rotationY || lamps[0].scale.some(x=>x!==1))throw Error('Bad lamp transform');
      const lamp=s.meshes.find(m=>m.id===post), extra=s.meshes.find(m=>m.id===art);
      const all=s.instances.filter(i=>i.mesh===art);
      if(extra&&(!extra.decoration||all.length!==1||all[0].position.some(x=>x!==0)))throw Error('Bad decoration');
      const bare=s.instances.filter(i=>i.mesh!==art&&i!==lamps[0]);
      const postOnly=mesh('qa-plain-post'), collision=mesh('qa-collision');
      const shaft=lamp.vertices.slice(8,16), span=i=>Math.max(...shaft.map(v=>v[i]))-Math.min(...shaft.map(v=>v[i]));
      const low=Math.min(...shaft.map(v=>v[1]));
      if(Math.abs(span(0)-.105)>1e-7 || Math.abs(span(2)-.105)>1e-7 || b.w!==.44 || b.d!==.44)throw Error('Changed sizes');
      box(postOnly,'iron',b.x,low+span(1)/2,b.z,span(0),span(1),span(2));
      box(collision,'iron',b.x,b.h/2,b.z,b.w,b.h,b.d);
      window.usePost=v=>{
        if(v==='actual')return view.depot.setScene(s,'lisbon');
        const shape=v==='shaft'?postOnly:v==='collision'?collision:null;
        const instances=shape?[...bare,instance(shape.id,0,0,0)]:
          v==='original'?s.instances.filter(i=>i.mesh!==art):bare;
        view.depot.setScene({...s,meshes:shape?[...s.meshes,shape]:s.meshes,instances},'lisbon');
      };
      return {block:b,post:lamps[0],shaft:shaft,markerFaces:extra?.faces.length??0};
    }""", [POST, ART])


def pictures(folder, page, cases, variant):
    if folder.name != "800-off":
        return
    for eye, roster, target, tick in (
        ("c8", "occupied", "a3", 28), ("c8", "occupied", "a3", 38),
        ("c8", "occupied", "a6", 39), ("c8", "without-a3", "a6", 28),
        ("a6", "occupied", "c8", 36), ("a6", "without-a3", "c8", 36),
    ):
        if variant != "actual" and (roster, tick) not in (("occupied", 28), ("without-a3", 36)):
            continue
        k = f"c8A-a6B/{eye}/{roster}/{target}/{tick}"
        original(page, cases[k]).save(folder / f"{variant}-{eye}-{roster}-{target}-{tick}.png")


def record(url, work, edition, mode):
    width, height, smooth = MODES[mode]
    folder = work / edition / mode
    folder.mkdir(parents=True, exist_ok=True)
    equipment, contact = (load(work / f"{edition}-{g}.json") for g in ("equipment", "contact"))
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url.rstrip("/") + "/health")
        rev = page.evaluate(OPEN.replace("gyumri", CERULEAN.world))
        assert rev == equipment["revision"] == contact["mapRevision"]
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        inputs, labels, _ = make_cases(page, contact, equipment, CERULEAN)
        assert len(inputs) == len(labels) == 3726
        cases = focus(inputs, contact)
        geo = scene_controls(page)
        if bool(geo["markerFaces"]) != (edition == "after"):
            raise ValueError(f"Prepared {edition} scene has {geo['markerFaces']} Wickglass marker faces")
        variants = {}
        for variant in ("actual", "bare", "shaft", "collision", "original"):
            page.evaluate("v=>usePost(v)", variant)
            variants[variant] = distinct(page, cases)
            if variant == "actual" or (edition == "before" and variant != "original"):
                pictures(folder, page, cases, variant)
        page.evaluate("()=>usePost('actual')")
        assert variants["actual"] == distinct(page, cases)
        write(folder / "controls.json", dict(revision=rev, geometry=geo, variants=variants))
        print(edition, mode, "controls", [variants["actual"][f"c8A-a6B/c8/occupied/a3/{t}"]["body"]
                                           for t in TICKS], flush=True)
        if mode == "800-off":
            write(work / f"{edition}-floor.json", sample_floor(page, inputs))
        data = distinct(page, inputs)
        assert all(data[k] == v for k, v in variants["actual"].items() if k in data)
        changes = {}
        if edition == "after":
            old = load(work / "before" / mode / "readings.json")
            assert old["labels"] == labels
            base = old["rows"]
            changed = {k: inputs[k] for k, v in data.items() if base[k] != v}
            lost = [k for k, v in data.items() if base[k]["onBody"] and not v["onBody"]]
            print(mode, "changes", len(changed), "lost", len(lost), lost[:6], flush=True)
            page.evaluate("()=>usePost('original')")
            removed = distinct(page, changed)
            page.evaluate("()=>usePost('actual')")
            restored = distinct(page, changed)
            for k in changed:
                assert base[k] == removed[k] and data[k] == restored[k], k
                changes[k] = [base[k]["body"], data[k]["body"]]
        write(folder / "readings.json", dict(revision=rev, labels=labels, rows=data, changes=changes))
        print(edition, mode, "verified", len(data), flush=True)


def run(url, publication, ledgers, work, edition):
    native(publication, work, edition, CERULEAN)
    for name in ("contact", "interception"):
        shutil.copyfile(ledgers / f"{edition}-cerulean-{name}.json", work / f"{edition}-{name}.json")
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(record, url, work, edition, mode) for mode in MODES]
        for job in jobs:
            job.result()


def ledgers(work, out):
    builds = {}
    old = None
    for edition in ("before", "after"):
        equipment, contacts, parked = [load(work / f"{edition}-{name}.json")
                                       for name in ("equipment", "contact", "interception")]
        assert equipment["revision"] == contacts["mapRevision"] == parked["mapRevision"]
        assert contacts["tickRate"] == 60 and len(contacts["rosterAtSpawn"]) == 16
        assert all(x["world"] == CERULEAN.world for x in (equipment, contacts, parked))
        assert len(equipment["routes"]) == 32
        builds[edition] = dict(revision=equipment["revision"], serverSha256=equipment["serverSha256"])
        sources = [{k: v for k, v in data.items() if k not in ("release", "revision", "mapRevision", "serverSha256")}
                   for data in (equipment, contacts, parked)]
        if old is None:
            old = sources
        else:
            assert old == sources
        floor = load(work / f"{edition}-floor.json")
        assert floor == load(work / "before-floor.json")
    series = {}
    for assignment in contacts["assignments"]:
        if assignment["pair"] != "c8-a6":
            continue
        cm = assignment["cyanMark"]
        case = next(a for a in parked["cases"] if a["cyanMark"] == cm)
        samples = assignment["samples"]
        assert len(samples) == len(case["samples"]) == 61
        intercepted = [s["tick"] for s in samples if s["occupied"]["cyanRecipient"] == "a3"]
        assert intercepted == [28, 36, 37, 38]
        values = []
        for tick in TICKS:
            row, control = samples[tick], case["samples"][tick]
            assert row["tick"] == control["tick"] == tick
            full, reduced = row["occupied"], row["omittedSeats"]["a3"]
            assert reduced["cyanRecipient"] == "a6" and full["amberRecipient"] == reduced["amberRecipient"] == "c8"
            contacts_m = {b["body"]: b["entryM"] for b in row["cyanAimBodies"] if b["body"] in ("a3", "a6")}
            assert min(contacts_m, key=contacts_m.get) == full["cyanRecipient"]
            parked_ray = control["aimedAtParkedA3"]
            assert control["aimedAtA6"]["reachableEnemy"]
            assert parked_ray["torsoSight"] == (tick != 28)
            if tick == 28:
                assert [b["index"] for b in parked_ray["centreHit"]["faces"]] == [78]
            values.append(dict(tick=tick, full=full["cyanRecipient"], withoutA3=reduced["cyanRecipient"],
                               reverse=full["amberRecipient"], entryM=contacts_m,
                               directToParkedA3=parked_ray["torsoSight"]))
        series[cm] = values
    assert series["A"] == series["B"]
    return builds, dict(walks=len(equipment["routes"]), feet=floor, parked=parked["parked"],
                        bothMarks=series, equipment=archived(out, "walks.json.gz", old[0]))


def detail(work, mode):
    a, b = [load(work / e / mode / "controls.json") for e in ("before", "after")]
    assert {**b["geometry"], "markerFaces": 0} == a["geometry"]
    old, current = a["variants"], b["variants"]
    assert old["actual"] == old["original"] == current["original"]
    for stage in ("bare", "shaft", "collision"):
        assert old[stage] == current[stage]
    actual = current["actual"]
    assert all(v["bodyHash"] == current["shaft"][k]["bodyHash"] for k, v in old["actual"].items())
    comparison = {}
    for stage, rows in current.items():
        assert len(rows) == 120
        for k, row in rows.items():
            mirror = k.replace("c8A-a6B", "c8B-a6A").replace("c8A-a3B", "c8B-a3A")
            assert rows[mirror] == row
        comparison[stage] = sum(v["bodyHash"] != rows[k]["bodyHash"] for k, v in old["actual"].items())
    series = {}
    for key in actual:
        if not key.startswith("c8A-"):
            continue
        path = key.rsplit("/", 1)[0]
        if path not in series:
            series[path] = {stage: [rows[f"{path}/{t}"]["body"] for t in TICKS] for stage, rows in current.items()}
    for name in RACES:
        for t in TICKS:
            key = f"{name}/c8/occupied/a3/{t}"
            assert actual[key]["onBody"]
            if t == 28:
                assert actual[key]["body"] > current["collision"][key]["body"]
            if t != 28:
                assert not actual[f"{name}/a6/occupied/c8/{t}"]["body"]
                assert actual[f"{name}/a6/without-a3/c8/{t}"]["onBody"]
    return b["geometry"], dict(samples=120, changedFromBaseline=comparison, bodyPixels=series), current


def gallery(work, out):
    dest = out / "photos"
    dest.mkdir(exist_ok=True)
    links = {}
    for variant in ("actual", "bare", "shaft", "collision"):
        for tag in ("c8-occupied-a3-28", "c8-occupied-a3-38", "c8-occupied-a6-39", "c8-without-a3-a6-28",
                    "a6-occupied-c8-36", "a6-without-a3-c8-36"):
            if variant != "actual" and tag not in ("c8-occupied-a3-28", "a6-without-a3-c8-36"):
                continue
            filename = f"{variant}-{tag}.png"
            name = variant + "/" + tag
            links[name] = {}
            for edition in (("before", "after") if variant == "actual" else ("before",)):
                source = work / edition / "800-off" / filename
                target = dest / (edition + "-" + filename)
                shutil.copyfile(source, target)
                links[name][edition] = "photos/" + target.name
    return links


def seal(work):
    out = work / "sealed"
    out.mkdir(exist_ok=True)
    builds, native_check = ledgers(work, out)
    total = Counter()
    modes, controls, paired, lost = {}, {}, {}, []
    for mode in MODES:
        a, b = [load(work / e / mode / "readings.json") for e in builds]
        assert a["labels"] == b["labels"] and a["rows"].keys() == b["rows"].keys() == b["labels"].keys()
        assert a["revision"] == builds["before"]["revision"] and b["revision"] == builds["after"]["revision"]
        geo, summary, controls[mode] = detail(work, mode)
        categories = {}
        records = {}
        for k, label in b["labels"].items():
            x, y = a["rows"][k], b["rows"][k]
            assert x["unobstructed"] == y["unobstructed"] and x["box"] == y["box"]
            assert (k in b["changes"]) == (x != y)
            records[k] = dict(before=x, label=label)
            if x != y:
                records[k]["after"] = y
            if k in controls[mode]["actual"]:
                assert controls[mode]["actual"][k] == y and controls[mode]["original"][k] == x
            g = categories.setdefault(label["site"], Counter())
            g["pairs"] += 1
            g["visibleBefore"] += bool(x["onBody"])
            g["visibleAfter"] += bool(y["onBody"])
            g["maskChanges"] += x["bodyHash"] != y["bodyHash"]
            g["changedReadings"] += x != y
            g["newlyVisible"] += not x["onBody"] and bool(y["onBody"])
            g["fewerPixels"] += y["body"] < x["body"]
            removed = (x["body"] and not y["body"]) or (x["onBody"] and not y["onBody"])
            if removed:
                lost.append(dict(key=k, mode=mode, old=x["body"], new=y["body"]))
        for category in categories.values():
            total.update(category)
        modes[mode] = dict(categories=categories, markerReplay=len(b["changes"]), controls=summary)
        paired[mode] = records
    report = dict(world=CERULEAN.world, builds=builds, native=native_check, modeSizes=MODES, ticks=TICKS,
                  total=total, geometry=geo, modes=modes, lost=lost, gallery=gallery(work, out),
                  paired=archived(out, "pairs.json.gz", paired), controls=archived(out, "controls.json.gz", controls),
                  method=[
                      "Both mark assignments at 60 Hz. Use the same native poses for both builds. The moving "
                      "duel measures the exact target pose and the interpolated 20 Hz model, each with native "
                      "travel yaw and centred aim. The stance controls vary presentation only.",
                      "For each changed reading hide and restore only the added marker. Require both earlier and "
                      "current hashes, colour support and counts to replay. An omitted after field means identical "
                      "readings. Body counts include equipment and exclude cast shadows.",
                      "The detailed matrix overlaps regular shots and adds alternate targets. Actual is the new "
                      "release. Original removes the new marker. Bare removes the marker and the linked lamp. "
                      "Shaft substitutes the 0.105 m post, collision the full 0.44 m box. Each summary uses "
                      "the first mark assignment after checking identical measurements on the other.",
                      "The occupied roster contains 15 actors plus the camera. Without-a3 removes only parked "
                      "A3 while preserving aim at the runner. Recipient-alone draws parked A3 in isolation. "
                      "The separate direct native ray to parked A3 uses a different bearing.",
                      "Hash compact key-sorted floor JSON per camera and actor, plus the 61 by 61 lantern grid "
                      "in 2 cm steps from the southwest. All matched in both builds."
                  ])
    write(out / "wickglass-sight.json", report)
    print(total, "lost", lost[:8], "marker faces", geo["markerFaces"])
    assert total["pairs"] == 11178 and not lost and not total["changedReadings"]
    assert all(not m["controls"]["changedFromBaseline"]["actual"] for m in modes.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    for name in ("before_publication", "after_publication", "ledgers", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage in (edition, "all"):
            run(getattr(args, edition + "_url"), getattr(args, edition + "_publication"), args.ledgers, work, edition)
    if args.stage in ("seal", "all"):
        seal(work)


if __name__ == "__main__":
    main()
