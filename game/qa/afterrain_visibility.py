"""Measure the Rain Gardens reverse angle in a published build.

These are frozen views from an occupied room. All omissions, offsets and the
steel bevel are browser-local counterfactuals. Only the native ledgers establish
who took damage. The source and published world remain intact.
"""
import argparse
import hashlib
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from highbeam_visibility import archived
from lampline_check import OPEN, load, probe_path
from rainfold_visibility import character, write


ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds"
DAMAGE = ROOT / "rainfold/native/damage.json"
ARCHIVE = ROOT / "dripline/edges.json"
SIZES = {360: 204, 800: 450}
SIX = {"a7>c6/SC/101", "a7>c6/SC/105", "a7>c6/CC/16", "a7>c6/CC/101", "a7>c6/CC/104", "a7>c6/CC/105"}
EXAMPLES = ("a6>c4/SS/0", "a6>c4/SC/18", "a6>c4/CS/28", "a6>c4/CC/107")


def questions():
    ledger, old = load(DAMAGE), load(ARCHIVE)
    seats = old["editions"]["after"]["seats"]
    expected, shots = {}, {}
    for row in ledger["after"]["damage"]:
        pose = row["pose"]
        if (pose["shooter"], pose["target"]) not in (("a6", "c4"), ("a7", "c6")):
            continue
        assert row["victim"] == pose["target"] and pose["shooterModel"] == pose["targetModel"]
        stance = "".join("C" if pose[name + "Crouched"] else "S" for name in ("shooter", "target"))
        for i in row["aimIndices"]:
            expected.setdefault(pose["shooterModel"], set()).add(f"{pose['shooter']}>{pose['target']}/{stance}/{i}")
    assert expected["wayfinder"] == expected["fitter"] and len(expected["wayfinder"]) == 132
    keys = sorted(expected["wayfinder"])
    keys.extend(f"{pair}/{stance}/{i}" for pair, i in (("a3>c4", 0), ("c4>a6", 15))
                for stance in ("SS", "SC", "CS", "CC"))
    archived = {}
    for key in keys:
        pair, pose, index = key.split("/")
        shooter, target = pair.split(">")
        aim = ledger["aims"][int(index)]
        dx, dz = (seats[target][axis] - seats[shooter][axis] for axis in ("x", "z"))
        r = math.hypot(dx, dz)
        bias = math.asin(aim["metres"]/r) if aim["sweep"] == "chord" else math.atan2(aim["metres"], r)
        yaw = math.atan2(dx, dz) + bias
        hit = old["editions"]["after"]["denseHits"].get(key)
        if hit:
            assert hit["receiver"] == target and abs(yaw - hit["yaw"]) < 1e-12
            yaw = hit["yaw"]
            archived[key] = [old["maskAtlas"][old["masks"]["after"]["dense"][str(w)][key][target]]["visible"]
                             for w in SIZES]
        else:
            assert pair == "c4>a6"
        roster = {k: character(k, **p) for k, p in seats.items()}
        camera = roster.pop(shooter)
        camera.update(yaw=yaw, crouching=pose[0] == "C")
        roster[target]["crouching"] = pose[1] == "C"
        shots[key] = dict(camera=camera, actors=list(roster.values()), target=target, timeMs=4500)
    assert {k for k, v in archived.items() if k.startswith("a7>") and not v[0]} == SIX
    return shots, archived, ledger["after"]["mapRevision"]


def isolate(route):
    """Remove only the target's attached prop triangles, retaining all joints and vertices."""
    response = route.fetch()
    src = response.text()
    key = "const key=[id,rival.team,rival.activeSlot"
    rig = "const rig=compileRig({...model,materials});"
    assert src.count(key) == src.count(rig) == 1
    src = src.replace(key, "const bare = rival.id===window.omitProp; const key=[bare,id,rival.team,rival.activeSlot")
    src = src.replace(rig, """const propId=selectedProp(rival.activeSlot,skinId)?.parent;
        const parts=bare?model.parts.map(p=>p.id!==propId?p:{...p,mesh:{...p.mesh,
          faces:p.mesh.faces.filter(f=>!f.material.startsWith('equipment-'+p.id+'-'))
        }}):model.parts;
        if(bare&&!parts.some((p,i)=>p.mesh.faces.length<model.parts[i].mesh.faces.length))
          throw Error('Missing prop');
        const rig=compileRig({...model,materials,parts});""")
    route.fulfill(response=response, body=src)


SCENE = """mode=>{
  window.source??=view.scene;
  let scene=source;
  if(mode==='bevel'){
    let changed=0;
    const meshes=source.meshes.map(m=>m.id!=='frontline-screen-3'?m:{...m,vertices:m.vertices.map(([x,y,z])=>{
      if(Math.abs(x+.495)>1e-6||Math.abs(z+.478)>1e-6)return [x,y,z];
      changed++;return [x+.010/4.494,y,z];
    })});
    if(changed!==2)throw Error('Corner no longer matches');
    scene={...source,meshes};
  }else if(mode!=='original'){
    const instances=source.instances.filter(i=>i.mesh!=='frontline-screen-'+(Number(mode)-14));
    if(source.instances.length-instances.length!==1)throw Error('Screen count');
    scene={...source,instances};
  }
  view.scene=scene;view.software=null;
  if(view.depot)view.depot.setScene(scene,view.world);
}"""


def init(page, width, gpu):
    dims = dict(width=width, height=SIZES[width], smooth=False)
    page.set_viewport_size(dict(width=width, height=dims["height"]))
    src = probe_path().read_text("utf-8-sig")
    src = src.replace("[camera,target,timeMs]", "[camera,target,timeMs,window.omitProp]")
    src = src.replace("window.stepPhoto", """window.visible=q=>{
      const {control,mask}=alphaAt(q);
      let n=0;for(let i=3;i<mask.length;i+=4)n+=mask[i]!==0;
      return [n,control.count];
    };
    window.stepPhoto""")
    page.evaluate(src, dims)
    page.evaluate("""gpu=>{
      if(gpu)return;
      view.depot=null;
      window.visible=q=>{
        const draw=actors=>{
          view.movement.reset();
          view.render(q.camera,actors,q.camera.yaw,q.timeMs,false);
        };
        draw(q.actors.filter(a=>a.id!==q.target));
        const sw=view.software,depth=sw.depth.slice(),rgb=sw.image.data.slice();
        draw(q.actors);
        let n=0,pixels=0;
        for(let i=0;i<depth.length;i++)n+=sw.depth[i]>depth[i];
        const out=sw.image.data;
        for(let i=0;i<rgb.length;i+=4)pixels+=rgb[i]!==out[i]||rgb[i+1]!==out[i+1]||rgb[i+2]!==out[i+2];
        return [n,pixels];
      };
    }""", gpu)


BATCH = """([poses,variants])=>poses.map(q=>{
  const row={};
  for(const mode of variants){
    window.omitProp=mode.endsWith('Body')?q.target:null;
    let actors=q.actors;
    if(mode.startsWith('without'))actors=actors.filter(a=>a.id!=='a3');
    if(mode==='duel')actors=actors.filter(a=>a.id===q.target);
    if(mode.startsWith('z'))actors=actors.map(a=>a.id!=='a3'?a:{...a,z:18+Number(mode.slice(1))/1000});
    row[mode]=visible({...q,actors});
  }
  return row;
})"""


def run(url, output, revision, width, gpu):
    shots, _, _ = questions()
    renderer = "webgl" if gpu else "canvas"
    filename = f"{renderer}-{width}"
    data = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport=dict(width=width, height=SIZES[width]))
        page.route("**/world-renderer.js*", isolate)
        page.goto(url.rstrip("/") + "/health")
        assert page.evaluate(OPEN.replace("gyumri", "rain-gardens")) == revision
        init(page, width, gpu)
        eyes = page.evaluate("()=>[boardingEyeHeight({y:0}),boardingEyeHeight({y:0,crouching:true})]")
        assert eyes == [1.33, 1.33 - .38]

        def record(layer, model, ids, variants):
            output_rows = data.setdefault(model, {}).setdefault(layer, {})
            for idx in range(0, len(ids), 16):
                labels = ids[idx:idx+16]
                poses = [shots[k] for k in labels]
                for q in poses:
                    for actor in [q["camera"], *q["actors"]]:
                        actor["modelId"] = model
                result = page.evaluate(BATCH, [poses, variants])
                for key, row in zip(labels, result, strict=True):
                    output_rows.setdefault(key, {}).update(row)

        a6 = [k for k in shots if k.startswith("a6>")]
        a7 = [k for k in shots if k.startswith("a7>")]
        for model in ("wayfinder", "fitter"):
            record("original", model, list(shots), ["full", "fullBody"])
            print(filename, model, "primary", flush=True)
        record("original", "wayfinder", a6, ["withoutA3", "withoutA3Body"])
        record("original", "wayfinder", a7, ["duel"])
        record("original", "wayfinder", list(EXAMPLES), ["duel", "z-300", "z-100", "z100", "z300"])
        print(filename, "peer", flush=True)
        page.evaluate(SCENE, "16")
        record("no16", "wayfinder", a6, ["full", "withoutA3"])
        page.evaluate(SCENE, "17")
        record("no17", "wayfinder", sorted(SIX), ["full"])
        page.evaluate(SCENE, "bevel")
        record("bevel", "wayfinder", a7, ["full", "fullBody"])
        write(output / f"{filename}.json", data)
        print(filename, "done", flush=True)
    return data


def verify(url, work, revision):
    """Independent original-browser replay and additional Fitter edge tests."""
    shots, _, _ = questions()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport=dict(width=800, height=450))
        page.goto(url.rstrip("/") + "/health")
        assert page.evaluate(OPEN.replace("gyumri", "rain-gardens")) == revision
        cases = [k for k in shots if k.startswith(("a6>", "a7>"))]
        for width in SIZES:
            init(page, width, True)
            page.evaluate(SCENE, "original")
            results = {}
            for model in ("wayfinder", "fitter"):
                for q in shots.values():
                    for actor in [q["camera"], *q["actors"]]:
                        actor["modelId"] = model
                natural = {}
                for idx in range(0, len(cases), 16):
                    subset = cases[idx:idx+16]
                    values = page.evaluate("""qs=>qs.map(q=>{
                        const r=stepSample(q);
                        return [r.v.length,r.c,r.onBody,r.totalRGB];
                    })""", [shots[k] for k in subset])
                    natural.update(zip(subset, values, strict=True))
                results[model] = natural
            a6 = [k for k in cases if k.startswith("a6>")]
            a7 = [k for k in cases if k.startswith("a7>")]
            for name, layer, ids, methods in [
                ("peer", "original", a6, ["withoutA3"]),
                ("trim", "bevel", a7, ["full"]),
                ("corner", "17", a7, ["full"]),
            ]:
                page.evaluate(SCENE, layer)
                values = page.evaluate(BATCH, [[shots[k] for k in ids], methods])
                results[name] = dict(zip(ids, values, strict=True))
            write(work / f"natural-{width}.json", results)
            print("Natural", width, flush=True)


def lateral(url, work, pulses):
    """Use the room's real attack origins after stepping around A3 or post 17."""
    poses, _, _ = questions()
    native = load(pulses)
    revision = native["mapRevision"]
    selected = {}
    for key, row in native["rows"].items():
        pair, stance, model, index, mm = key.split("/")
        if model != "wayfinder" or (pair, index) not in (("a6>c4", "35"), ("a7>c6", "101")):
            continue
        base = poses[f"{pair}/{stance}/{index}"]
        camera = {**base["camera"], **row["source"]}
        assert camera["activeSlot"] == 19
        selected[key] = dict(camera=camera, actors=base["actors"], target=base["target"], timeMs=4500)
    assert len(selected) == 40
    result = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for width in SIZES:
            for gpu in (True, False):
                page = browser.new_page(viewport=dict(width=width, height=SIZES[width]))
                page.goto(url.rstrip("/") + "/health")
                assert page.evaluate(OPEN.replace("gyumri", "rain-gardens")) == revision
                init(page, width, gpu)
                values = page.evaluate(BATCH, [list(selected.values()), ["full", "withoutA3"]])
                tag = ("webgl" if gpu else "canvas") + f"-{width}"
                result[tag] = dict(zip(selected, values, strict=True))
                page.close()
    write(work / "lateral.json", result)


def campaign(url, work, revision):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(run, url, work, revision, w, gpu) for w in SIZES for gpu in (True, False)]
        for job in jobs:
            job.result()


def count(rows, key="full"):
    return sum(row[key][0] > 0 for row in rows.values())


def seal(work, pulses):
    poses, old, historical = questions()
    native = load(pulses)
    revision = native["mapRevision"]
    result, sections = {}, {}
    stored = {"lateral": load(work / "lateral.json")}
    for model in ("wayfinder", "fitter"):
        for key, q in poses.items():
            if not key.startswith(("a6>", "a7>")):
                continue
            pair, stance, index = key.split("/")
            row = native["rows"][f"{pair}/{stance}/{model}/{index}/0"]
            for kind, observed in (("source", q["camera"]), ("target", next(a for a in q["actors"] if a["id"] == q["target"]))):
                assert all(row[kind][s] == observed[s] for s in ("x", "y", "z", "id", "activeSlot", "crouching"))
                assert abs(row[kind]["yaw"] - observed["yaw"]) < 1e-10
            assert row["victim"] == row["noA3Victim"] == row["duelVictim"] == q["target"]

    for width in SIZES:
        clean = load(work / f"natural-{width}.json")
        stored[f"natural-{width}"] = clean
        for kind in ("webgl", "canvas"):
            name = f"{kind}-{width}"
            gpu = kind == "webgl"
            source = load(work / f"{name}.json")
            stored[name] = source
            sections[name] = {}
            for model, tables in source.items():
                r = tables["original"]
                a6 = {k: v for k, v in r.items() if k.startswith("a6>")}
                a7 = {k: v for k, v in r.items() if k.startswith("a7>")}
                assert len(a6) == 92 and len(a7) == 40 and len(r) == 140
                assert not count(a6) and not count(a6, "fullBody")
                assert all(v["full"][0] == v["fullBody"][0] for v in a7.values())
                if gpu:
                    for k, natural in clean[model].items():
                        assert r[k]["full"] == natural[:2] and natural[0] == natural[2] and natural[1] > 0
                summary = dict(a6Visible=count(a6), a7Visible=count(a7),
                               a7Missed=[k for k, v in a7.items() if not v["full"][0]],
                               a3Positive=sum(v["full"][0] > 0 for k, v in r.items() if k.startswith("a3>")),
                               c4BlockedBody=sum(v["fullBody"][0] > 0 for k, v in r.items() if k.startswith("c4>")),
                               c4BlockedEquipped=sum(v["full"][0] > 0 for k, v in r.items() if k.startswith("c4>")))
                if model == "wayfinder":
                    if gpu:
                        assert all(v["full"][0] == old[k][int(width == 800)] for k, v in {**a6, **a7}.items())
                    assert count(a6, "withoutA3") == count(a6, "withoutA3Body") == 92
                    assert count(tables["no16"]) == count(tables["no16"], "withoutA3") == 92
                    assert count(tables["no17"]) == 6
                    assert all(v["full"] == v["duel"] for v in a7.values())
                    assert all(v["full"][0] >= a7[k]["full"][0] for k, v in tables["bevel"].items())
                    assert all(a6[k]["duel"] == a6[k]["withoutA3"] and a6[k]["z-300"][0] for k in EXAMPLES)
                    if gpu:
                        assert all(v["withoutA3"][0] == v["withoutA3"][1] for v in tables["no16"].values())
                    summary.update(a6NoPeer=92, a6NoPeerBody=92, a6No16=92, a6NoPeerAndNo16=92,
                                   a7No17OfSix=6, a7Bevel=count(tables["bevel"]),
                                   a7BevelOfSix=sum(tables["bevel"][k]["full"][0] > 0 for k in SIX))
                elif gpu:
                    assert count(clean["peer"], "withoutA3") == 92 and count(clean["corner"]) == 40
                    summary.update(a6NoPeer=92, a7No17=40, a7Bevel=count(clean["trim"]))
                sections[name][model] = summary
    moves = {}
    for mode, samples in stored["lateral"].items():
        directions = {}
        for key, view in samples.items():
            pair, _, _, _, mm = key.split("/")
            state = directions.setdefault(f"{pair}/{mm}", dict(count=0, seen=0, hit=0, both=0))
            seen = view["full"][0] > 0
            hit = native["rows"][key]["victim"] == pair.split(">")[1]
            state["count"] += 1
            state["seen"] += int(seen)
            state["hit"] += int(hit)
            state["both"] += int(hit and seen)
        moves[mode] = directions

    root = work / "sealed"
    root.mkdir(parents=True, exist_ok=True)
    result.update(revision=revision, archiveRevision=historical, renderers=sections, lateral=moves,
                  inputs={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (DAMAGE, ARCHIVE, pulses)},
                  details=archived(root, "afterrain-samples.json.gz", stored),
                  method=[
        "Use Rainfold's 92 A6 shots and 40 A7 shots per uniform roster. Match pulse origin, aim, posture, target "
        "and room recipient against the supplied native tape. Dripline provides seat locations and Wayfinder masks.",
        "Every renderer tests all standing and crouched combinations. Eye 1.33 or 0.95 m, remote slot 19, "
        "4500 ms, full detail. Unheld camera, no extra small-screen smoothing.",
        "WebGL pairs store visible alpha pixels against static and peer depth, then pixels with all occlusion cleared. "
        "Natural includes RGB support on the silhouette and summed peak-channel deltas from the pristine renderer.",
        "Canvas pairs store count of nearer target depth samples and changed RGB pixels in the resolved software raster. "
        "At 360×204 the raster matches the viewport. At 800×450 it is capped to 640×360. RGB includes boot shadows.",
        "Body suffix omits only the target prop faces. Keep hands, vest, all other players and pose unchanged.",
        "A3 is a teammate. Browser-only z variants displace that teammate in mm. Lateral views use a different control "
        "in which the shooter moves. Their native tests supply the actual hits.",
        "Omit only screen 16 or 17 for visual diagnosis. Ten mm bevel moves two northwest steel vertices south. "
        "Collision is unchanged. These omissions and the bevel are never applied to the game.",
    ])
    write(root / "afterrain-sight.json", result)
    print(revision, {k: [v[m]["a7Visible"] for m in ("wayfinder", "fitter")] for k, v in sections.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("pulses", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    revision = load(args.pulses)["mapRevision"]
    campaign(args.url, args.work, revision)
    verify(args.url, args.work, revision)
    lateral(args.url, args.work, args.pulses)
    seal(args.work, args.pulses)


if __name__ == "__main__":
    main()
