"""Compare Cerulean Lift's two opening pairs and approaches to the aid chest and brake drum."""

from lampline_check import ArrivalScenario, load, main, original, read_query, write


def lamp_control(page, scenario, inputs, photo_dir):
    """Measure the linked lamp in isolation at the four occupied intercepts."""
    geometry = page.evaluate(
        """async () => {
        const {mesh,box,instance} = await import('/assets/depot/geometry.js');
        const map = await (await fetch('/assets/maps/lisbon.json')).json();
        const block = map.blocks.find(b => b.id === 'lisbon-lamp-2');
        const scene = view.scene;
        const matches = scene.instances.filter(i => i.mesh === 'lisbon-street-lantern' &&
            Math.abs(i.position[0] - block.x) < 1e-6 && Math.abs(i.position[2] - block.z) < 1e-6);
        if (matches.length !== 1) throw Error('Expected one native street-lamp instance');
        const withoutLamp = scene.instances.filter(i => i !== matches[0]);
        const proxy = mesh('qa-handline-lamp-box');
        box(proxy, 'iron', block.x, block.h/2, block.z, block.w, block.h, block.d);
        window.handlineLamp = mode => {
            if (mode === 'original') view.depot.setScene(scene, 'lisbon');
            else if (mode === 'removed') view.depot.setScene({...scene, instances:withoutLamp}, 'lisbon');
            else view.depot.setScene({...scene, meshes:[...scene.meshes,proxy],
                instances:[...withoutLamp,instance(proxy.id,0,0,0)]}, 'lisbon');
        };
        return {block, mesh:matches[0].mesh};
        }"""
    )
    keys = [
        f"{group}/c8/{roster}/{target}/{tick}"
        for group in ("c8A-a6B", "c8B-a6A")
        for roster, target in (("occupied", "a3"), ("recipient-alone", "a3"), ("occupied", "a6"))
        for tick in (28, 36, 37, 38)
    ]
    queries = [inputs[k] for k in keys]
    baseline = read_query(page, queries)
    rows = {key: {} for key in keys}
    photo = dict(key=keys[0], actualBodyBounds=baseline[0]["box"])
    try:
        for variant in ("original", "removed", "box"):
            if variant != "original":
                page.evaluate("s=>handlineLamp(s)", variant)
            measured = baseline if variant == "original" else read_query(page, queries)
            for key, v in zip(keys, measured, strict=True):
                rows[key][variant] = [v["body"], v["onBody"], v["unobstructed"]]
            if photo_dir:
                filename = f"intercept-lamp-{variant}.png"
                original(page, queries[0]).save(photo_dir / filename)
                photo[variant] = filename
    finally:
        page.evaluate("()=>handlineLamp('original')")
    if any(a["bodyHash"] != b["bodyHash"] for a, b in zip(baseline, read_query(page, queries), strict=True)):
        raise ValueError("Restoring the original street lamp changed target alpha.")
    result = dict(geometry=geometry, fields=["body", "onBody", "unobstructed"], rows=rows, restoredAlpha=True)
    if photo_dir:
        result["photo"] = photo
    return result


CERULEAN = ArrivalScenario(
    world="lisbon",
    release="handline",
    contact_name="cerulean",
    cyan_id="c8",
    amber_id="a3",
    additional_pairs=(("c8", "a6"),),
    photo_ticks=frozenset((0, 27, 28, 36, 37, 38, 39, 60)),
    equipment_description="the aid chest and lift brake on both broad faces",
    guide_stops=("crewView", "machineLog", "coverView"),
    entry_point="handline_views.py",
    posture_control_ticks=frozenset((0, 26, 27, 28, 29, 34, 36, 37, 38, 39, 60)),
    compact_gallery=True,
    occupied_photo_ticks=frozenset((28, 36, 37, 38, 39, 40)),
    photograph_presentation_delay=True,
    occlusion_experiment=lamp_control,
)


if __name__ == "__main__":
    args = main(CERULEAN)
    if args.stage in ("all", "seal"):
        sealed = args.work / "sealed"
        report_file = sealed / "handline-sight.json"
        report = load(report_file)
        evidence = {}
        for edition, revision in report["revisions"].items():
            filename = f"{edition}-cerulean-interception.json"
            trace = load(args.contact_dir / filename)
            if trace["mapRevision"] != revision or trace["parked"]["id"] != "a3":
                raise ValueError(f"Wrong native A3 control for {edition}")
            evidence[edition] = f"inputs/{filename}"
            write(sealed / evidence[edition], trace)
        report["nativeInterception"] = dict(files=evidence, parked="a3", aimed="a6", observer="c8")
        write(report_file, report)
