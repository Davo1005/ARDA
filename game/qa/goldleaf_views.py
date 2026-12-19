"""Compare the Glaze Circuit opening pairs and the two-sided bowl, sorting and kiln stops."""

import shutil

from lampline_check import ArrivalScenario, load, main, original, read_query, write


def kiln_corner(page, scenario, inputs, photo_dir):
    """Compare the two authored meshes against the physical collision boxes at A2's first impact."""
    slots = {"shuttle": 6, "clasp": 7}
    geometry = page.evaluate(
        """async slots => {
        const {mesh,box,instance}=await import('/assets/depot/geometry.js');
        const scene=view.scene, pieces={}, bounds={};
        for(const [name,slot] of Object.entries(slots)){
            const id="frontline-screen-"+(slot-2), b=scene.frontline.cover[slot];
            const asset=scene.meshes.find(m=>m.id===id), items=scene.instances.filter(i=>i.mesh===id);
            if(!asset||items.length!==1)throw Error("Expected a single physical counterpart for "+id);
            const inst=items[0], a=inst.rotationY??0, scale=inst.scale??[1,1,1], origin=inst.position;
            const points=asset.vertices.map(([vx,vy,vz])=>{
                const x=vx*scale[0],z=vz*scale[2];
                return [origin[0]+x*Math.cos(a)+z*Math.sin(a),origin[1]+vy*scale[1],origin[2]-x*Math.sin(a)+z*Math.cos(a)];
            });
            const low=[b.x-b.w/2,0,b.z-b.d/2], high=[b.x+b.w/2,b.h,b.z+b.d/2];
            const min=low.map((_,i)=>Math.min(...points.map(v=>v[i]))), max=high.map((_,i)=>Math.max(...points.map(v=>v[i])));
            bounds[name]={mesh:id,slot,low,high,renderMin:min,renderMax:max,
                          maxOutsideM:Math.max(0,...low.map((v,i)=>v-min[i]),...high.map((v,i)=>max[i]-v))};
            const proxy=mesh("goldleaf-qa-box-"+slot);
            box(proxy,asset.faces[0].material,b.x,b.h/2,b.z,b.w,b.h,b.d);
            pieces[name]={id,proxy,item:instance(proxy.id,0,0,0)};
        }
        window.setGoldleafBoxes=states=>{
            if(!Object.keys(states).length){view.depot.setScene(scene,'seoul');return;}
            const ids=new Set(), meshes=[], items=[];
            for(const [name,action] of Object.entries(states)){
                const p=pieces[name];ids.add(p.id);
                if(action==="box"){meshes.push(p.proxy);items.push(p.item);}
            }
            view.depot.setScene({...scene,meshes:scene.meshes.filter(m=>!ids.has(m.id)).concat(meshes),
                instances:scene.instances.filter(i=>!ids.has(i.mesh)).concat(items)},'seoul');
        };
        return bounds;}""",
        slots,
    )
    keys = [
        f"{group}/c1/{roster}/{target}/{tick}"
        for group in ("c1A-a6B", "c1B-a6A")
        for roster, target in (("occupied", "a2"), ("recipient-alone", "a2"), ("occupied", "a6"))
        for tick in range(29, 33)
    ]
    queries = [inputs[k] for k in keys]
    baseline = read_query(page, queries)
    states = {
        "original": {},
        "withoutShuttle": {"shuttle": "omit"},
        "withoutClasp": {"clasp": "omit"},
        "neither": {"shuttle": "omit", "clasp": "omit"},
        "shuttleBox": {"shuttle": "box"},
        "claspBox": {"clasp": "box"},
        "bothBoxes": {"shuttle": "box", "clasp": "box"},
    }
    rows = {k: {} for k in keys}
    photo = dict(key=keys[0], actualBodyBounds=baseline[0]["box"])
    try:
        for name, state in states.items():
            if name != "original":
                page.evaluate("s=>setGoldleafBoxes(s)", state)
            samples = baseline if name == "original" else read_query(page, queries)
            for k, r in zip(keys, samples, strict=True):
                rows[k][name] = [r["body"], r["onBody"], r["unobstructed"]]
            if photo_dir and name in ("original", "withoutShuttle", "withoutClasp", "neither", "bothBoxes"):
                filename = f"kiln-corner-{name}.png"
                original(page, queries[0]).save(photo_dir / filename)
                photo[name] = filename
    finally:
        page.evaluate("()=>setGoldleafBoxes({})")
    restored = read_query(page, queries)
    if any(x["bodyHash"] != y["bodyHash"] for x, y in zip(baseline, restored, strict=True)):
        raise ValueError("Restoring the cabinet and clasp changed target alpha.")
    result = dict(geometry=geometry, fields=["body", "onBody", "unobstructed"], rows=rows, restoredAlpha=True)
    if photo_dir:
        result["photo"] = photo
    return result


GLAZE = ArrivalScenario(
    world="seoul",
    release="goldleaf",
    contact_name="glaze",
    cyan_id="c1",
    amber_id="a6",
    additional_pairs=(("c1", "a7"),),
    photo_ticks=frozenset((0, 28, 29, 30, 60)),
    equipment_description="the growers’ bowl, machine sorting line and kiln vents",
    guide_stops=("crewView", "machineLog", "coverView"),
    entry_point="goldleaf_views.py",
    posture_control_ticks=frozenset((0, 28, 29, 30, 34, 38, 39, 40)),
    compact_gallery=True,
    photograph_presentation_delay=True,
    occlusion_experiment=kiln_corner,
)

if __name__ == "__main__":
    args = main(GLAZE)
    if args.stage in ("all", "seal"):
        root = args.work / "sealed"
        report_path = root / "goldleaf-sight.json"
        report = load(report_path)
        traces = {}
        for edition, revision in report["revisions"].items():
            source = args.contact_dir / f"{edition}-glaze-interception.json"
            trace = load(source)
            if trace["mapRevision"] != revision or trace["parked"]["id"] != "a2":
                raise ValueError(f"Wrong {edition} native interception fixture")
            destination = root / "inputs" / source.name
            if source.resolve() != destination.resolve():
                shutil.copyfile(source, destination)
            traces[edition] = destination.relative_to(root).as_posix()
        report["nativeInterception"] = {
            "files": traces,
            "description": "Per-tick server traces from C1 aimed at A6 and directly at parked A2.",
        }
        write(report_path, report)
