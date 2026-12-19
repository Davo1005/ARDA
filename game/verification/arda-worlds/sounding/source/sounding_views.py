"""Measure Breakwater cabinet, bystander and physical-box effects in both opening views."""

import json

from lampline_check import ArrivalScenario, load, main, original, read_query, write


def cabinet_controls(page, scenario, inputs, photo_dir):
    cabinet = page.evaluate("""async () => {
        const {mesh,box,instance} = await import('/assets/depot/geometry.js');
        const scene=view.scene, id='frontline-screen-4', block=scene.frontline.cover[6];
        const items=scene.instances.filter(i=>i.mesh===id);
        if(items.length!==1) throw Error('Missing unique cabinet instance');
        const shape=mesh('qa-cabinet-box');
        box(shape,'iron',block.x,block.h/2,block.z,block.w,block.h,block.d);
        const slot=items[0], asset=scene.meshes.find(m=>m.id===id);
        const [sx,sy,sz]=slot.scale??[1,1,1], yaw=slot.rotationY??0;
        const pts=asset.vertices.map(([x,y,z])=>[slot.position[0]+sx*x*Math.cos(yaw)+sz*z*Math.sin(yaw),
            slot.position[1]+sy*y,slot.position[2]-sx*x*Math.sin(yaw)+sz*z*Math.cos(yaw)]);
        const axis=[0,1,2];
        window.soundingScene=(mode,names=[])=>{
            if(mode==='original'){view.depot.setScene(scene,'harbor');return;}
            const ids=new Set(names), instances=scene.instances.filter(i=>i!==slot &&
              (mode==='only'?ids.has(i.mesh):!ids.has(i.mesh)));
            view.depot.setScene({...scene,instances:mode==='box'?[...instances,instance(shape.id,0,0,0)]:instances,
                meshes:mode==='box'?[...scene.meshes,shape]:scene.meshes},'harbor');
        };
        return {mesh:id,coverIndex:6,block,instance:slot,renderMin:axis.map(i=>Math.min(...pts.map(v=>v[i]))),
            renderMax:axis.map(i=>Math.max(...pts.map(v=>v[i])))};
        }""")
    ticks = (4, 5, 6, 10, 11, *range(28, 35), 60)
    observations = {}
    for group in ("c2A-a3B", "c2B-a3A"):
        for tick in ticks:
            for shooter, rival in (("a3", "c2"), ("c2", "a3")):
                full = inputs[f"{group}/{shooter}/occupied/{rival}/{tick}"]
                configurations = [("occupied", rival), ("without-c1", rival)]
                if shooter == "a3":
                    configurations += [("occupied", "c1"), ("c1-alone", "c1")]
                for roster, target in configurations:
                    actors = full["actors"]
                    if roster == "without-c1":
                        actors = [a for a in actors if a["id"] != "c1"]
                    elif roster == "c1-alone":
                        actors = [a for a in actors if a["id"] == "c1"]
                    observations[f"{group}/{shooter}/{roster}/{target}/{tick}"] = {
                        **full,
                        "actors": actors,
                        "target": target,
                    }

    groups = {}
    for k, q in observations.items():
        groups.setdefault(json.dumps(q, sort_keys=True, separators=(",", ":")), []).append(k)
    batches = list(groups.values())
    rows = {k: {} for k in observations}
    photo_key = "c2A-a3B/a3/occupied/c1/5"
    photos = dict(key=photo_key)
    edge_pixels = {}
    subjects = {
        "tick6": "c2A-a3B/a3/occupied/c1/6",
        "reverse": "c2A-a3B/c2/occupied/a3/29",
        "reverseWithoutC1": "c2A-a3B/c2/without-c1/a3/29",
    }
    verification = [observations[photo_key], observations["c2A-a3B/c2/occupied/a3/33"]]
    originals = read_query(page, verification)
    photos["actualBodyBounds"] = originals[0]["box"]
    experiment = {}
    try:
        for variant in ("original", "removed", "box"):
            page.evaluate("s=>soundingScene(s)", variant)
            if variant != "removed":
                edge_pixels[variant] = page.evaluate(
                    """q=>{
                    const sample=stepSample(q), width=view.canvas.width;
                    const rgb=new Map(sample.rgb.map(n=>[Math.floor(n/256),n%256]));
                    return sample.v.map(n=>{const i=Math.floor(n/256);
                        return [i%width,Math.floor(i/width),n%256,rgb.get(i)??0];});
                    }""",
                    observations[subjects["tick6"]],
                )
            for start in range(0, len(batches), 16):
                batch = batches[start : start + 16]
                measured = read_query(page, [observations[g[0]] for g in batch])
                for group, v in zip(batch, measured, strict=True):
                    for k in group:
                        rows[k][variant] = [v["body"], v["onBody"], v["unobstructed"]]
            if photo_dir:
                name = f"cabinet-{variant}.png"
                original(page, verification[0]).save(photo_dir / name)
                photos[variant] = name
                for alias, key in subjects.items():
                    name = f"cabinet-{alias}-{variant}.png"
                    original(page, observations[key]).save(photo_dir / name)
                    photos[f"{alias}-{variant}"] = name
        if photo_dir:
            experiment = residual_meshes(page, observations["c2A-a3B/a3/c1-alone/c1/5"], cabinet["mesh"])
    finally:
        page.evaluate("()=>soundingScene('original')")
    if [r["bodyHash"] for r in read_query(page, verification)] != [r["bodyHash"] for r in originals]:
        raise ValueError("Restoring the cabinet did not restore the two actor masks.")
    result = dict(geometry=cabinet, fields=["body", "onBody", "unobstructed"], rows=rows, restoredAlpha=True)
    result["tick6Pixels"] = {
        "key": subjects["tick6"],
        "fields": ["x", "y", "alpha", "maxRgbDelta"],
        **edge_pixels,
    }
    result["renderer"] = page.evaluate(
        """()=>{const gl=view.depot.gl, info=gl.getExtension('WEBGL_debug_renderer_info');
        return {version:gl.getParameter(gl.VERSION),renderer:gl.getParameter(info?info.UNMASKED_RENDERER_WEBGL:gl.RENDERER),
            userAgent:navigator.userAgent};}"""
    )
    if photo_dir:
        result.update(photo=photos, photoSubjects=subjects, residual=experiment)
    return result


def residual_meshes(page, witness, cabinet_id):
    """Identify individual static meshes that still hide any C1 pixels after removing the cabinet."""

    def measure(mode, meshes):
        page.evaluate("([m,ids])=>soundingScene(m,ids)", [mode, meshes])
        return read_query(page, [witness])[0]

    ids = page.evaluate("()=>Array.from(new Set(view.scene.instances.map(i=>i.mesh))).sort()")
    ids.remove(cabinet_id)
    empty = measure("only", [])
    names = {}

    def isolate(group):
        sample = measure("only", group)
        if sample["bodyHash"] == empty["bodyHash"]:
            return
        if len(group) > 1:
            middle = len(group) // 2
            isolate(group[:middle])
            isolate(group[middle:])
        else:
            names[group[0]] = {"aloneAlpha": sample["body"]}

    isolate(ids)
    for name, row in names.items():
        row["allExceptCabinetAndMeshAlpha"] = measure("removed", [name])["body"]
    recovered = measure("removed", list(names))
    return dict(
        key="c2A-a3B/a3/c1-alone/c1/5",
        testedMeshes=len(ids),
        occluders=names,
        emptySceneAlpha=empty["body"],
        alphaAfterRemovingIdentifiedMeshes=recovered["body"],
        matchesEmptyScene=recovered["bodyHash"] == empty["bodyHash"],
    )


BREAKWATER = ArrivalScenario(
    world="harbor",
    release="sounding",
    contact_name="breakwater",
    cyan_id="c2",
    amber_id="a3",
    additional_pairs=(("c3", "a2"),),
    photo_ticks=frozenset((0, 4, 5, 6, 11, 29, 30, 31, 32, 33, 60)),
    equipment_description="the tug crew, charge bank and life ring locker",
    guide_stops=("crewView", "machineLog", "coverView"),
    entry_point="sounding_views.py",
    compact_gallery=True,
    photograph_presentation_delay=True,
    occupied_photo_ticks=frozenset((5, 6, 11, 29, 33)),
    posture_control_ticks=frozenset((4, 5, 6, 11, 29, 30, 31, 32, 33, 60)),
    occlusion_experiment=cabinet_controls,
)


if __name__ == "__main__":
    args = main(BREAKWATER)
    if args.stage in ("seal", "all"):
        sealed = args.work / "sealed"
        report_file = sealed / "sounding-sight.json"
        report = load(report_file)
        evidence = {}
        apertures = {}
        for edition, revision in report["revisions"].items():
            filename = f"{edition}-breakwater-interception.json"
            trace = load(args.contact_dir / filename)
            if trace["mapRevision"] != revision or trace["parked"]["id"] != "c1":
                raise ValueError(f"Wrong native C1 witness for {edition}")
            for control in report["occlusionControls"].values():
                if control[edition]["geometry"]["block"] != trace["cabinet"]:
                    raise ValueError(
                        f"The rendered comparison box differs from the native {edition} cabinet."
                    )
            evidence[edition] = f"inputs/{filename}"
            write(sealed / evidence[edition], trace)
            angle_file = f"{edition}-breakwater-cabinet.json"
            angle = load(args.contact_dir / angle_file)
            if angle["mapRevision"] != revision or angle["cabinet"] != trace["cabinet"]:
                raise ValueError(f"Wrong native cabinet aperture for {edition}")
            apertures[edition] = f"inputs/{angle_file}"
            write(sealed / apertures[edition], angle)
        report["nativeInterception"] = dict(
            files=evidence, apertureFiles=apertures, observer="a3", aimed="c2", parked="c1"
        )
        report["methods"].append(
            "Cabinet controls change only the selected render instance. The box uses the server cabinet's exact "
            "dimensions and orientation. Removing parked C1 changes only the rendered roster; the signed native "
            "omission controls independently report who received each shot. The tick 6 pixel list gives top-left "
            "viewport coordinates, target alpha and peak natural RGB change with the target shadow preserved."
        )
        write(report_file, report)
