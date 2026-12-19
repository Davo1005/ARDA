"""Compare one sector's 8v8 recording on two Windows player packages.

Requires Chrome, Playwright, Pillow and NumPy. Run from the repository root with
    python game/qa/frontline_replay_check.py BASELINE --candidate CANDIDATE --output performance.json
The scratch directory retains the exact gzip tape and native PNG samples.
"""
import argparse
import base64
from contextlib import ExitStack
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from frontline_load_check import local_build, record, register, summarize


PROBE = Path(__file__).with_name("frontline_replay_probe.js").read_text(encoding="utf-8")
TIERS = {"high":1, "balanced":.5, "low":0}


def sha(content):
    return hashlib.sha256(content).hexdigest()


def encode(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()


def take(browser, origin, path, world="yerevan"):
    if not path.exists():
        page=browser.new_page(viewport={"width":1040,"height":760})
        try:
            register(page,origin)
            captured,distance=record(page,origin,world)
        finally:
            page.close()
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(gzip.compress(encode({"capture":captured,"distance":round(distance,2)}),mtime=0))
    raw=gzip.decompress(path.read_bytes())
    doc=json.loads(raw)
    tape=doc["capture"]
    if tape.get("world","yerevan")!=world:
        raise ValueError(f"Tape belongs to another sector, expected {world}")
    frames=tape["frames"]
    if len(frames)<45 or any(f["count"]!=16 or f["bots"]!=15 for f in frames):
        raise ValueError("Expected a moving full-room capture")
    route=[]
    for i in np.linspace(0,len(frames)-1,6,dtype=int):
        f=frames[i]
        route.append({"seconds":round((f["now"]-frames[0]["now"])/1000,2),
                      "x":round(f["x"],2),"z":round(f["z"],2),"yawRadians":round(tape["refs"][f["args"][2]],3)})
    return tape,{"world":world,"sha256":sha(raw),"frames":len(frames),"seconds":round((frames[-1]["now"]-frames[0]["now"])/1000,2),
                 "distanceM":doc["distance"],"hostSeats":1,"botSeats":15,"framebuffer":tape["size"],
                 "sampledRoute":route,"hostRespawns":sum(a["spawn"]!=b["spawn"] for a,b in zip(frames,frames[1:])),
                 "captureHighFrameIntervalMs":summarize(tape["intervals"]),
                 "captureHighSubmissionMs":summarize(tape["cpu"]),
                 "sourceMapRevision":tape["revision"]}


def run(browser,origin,tape,tier,profile,folder,force_single=False,focus=(),verify_uploads=False,
        without_basin=False, without_rivet=False):
    page=browser.new_page(viewport={"width":1040,"height":760})
    if without_basin:
        # Isolate the offshore addition in a separate, untimed page.
        def omit_basin(route):
            response=route.fetch()
            source=response.text()
            instance=",instance(water.id,0,0,0)"
            assert source.count(instance)==1
            route.fulfill(response=response,body=source.replace(instance,""))
        page.route("**/assets/worlds/cape-town/tidemark.js*",omit_basin)
    if without_rivet:
        def omit_rivet(route):
            response=route.fetch()
            instance=",instance(m.id,0,0,0)"
            source=response.text()
            assert source.count(instance)==1 and 'mesh("coil-rivet")' in source
            route.fulfill(response=response,body=source.replace(instance,""))
        page.route("**/assets/worlds/tokyo/rivet.js*",omit_rivet)
    # Sample the same 12 positions on every build, including early and late cameras.
    selected=sorted(set(np.linspace(0,len(tape["frames"])-1,12,dtype=int).tolist())|set(focus)) if profile else []
    try:
        page.goto(origin+"/health")
        result=page.evaluate(PROBE,{"tape":tape,"world":tape.get("world","yerevan"),"tier":TIERS[tier],"profile":profile,"sampleIndices":selected,
                                    "forceSingle":force_single,"verifyUploads":verify_uploads and profile})
    finally:
        page.close()
    samples=result.pop("pictures")
    if samples:
        folder.mkdir(parents=True,exist_ok=True)
        for sample in samples:
            index=sample.pop("index")
            for kind,encoded in sample.items():
                (folder/f"{index}-{kind}.png").write_bytes(base64.b64decode(encoded))
    rows=result.pop("rows")
    result["layoutSha256"]=sha(encode(result.pop("geometry")))
    warm=tape["frames"][0]["now"]+1000
    measured=[row for row,f in zip(rows,tape["frames"]) if f["now"]>=warm]
    if profile:
        (folder/"profile.json").write_bytes(encode([{"now":f["now"],**row} for f,row in zip(tape["frames"],rows)]))
        result["passes"]={name:{key:summarize([r[name][key] for r in measured])
                                 for key in ("cpuMs","gpuMs","draws","vertices","ranges","multiDraws")}
                           for name in ("static","actors","effects")}
        result["actorIdsEveryFrameSha256"]=sha(encode([r["ids"] for r in rows]))
        result["admittedActorRange"]=[min(len(r["ids"]) for r in measured),max(len(r["ids"]) for r in measured)]
        result["sampleIndices"]=selected
    return result,[r["ms"] for r in measured]


def paired_blocks(browser,origins,tape,tier,order,block_frames,scratch,round_number,check_load,toggle=False,split_wall=False):
    """Keep both renderers warm and compare adjacent short slices in alternating order."""
    timings={name:[] for name in order}
    metadata={}
    calibration=[]
    with ExitStack() as stack:
        pages={}
        for name in order:
            page=browser.new_page(viewport={"width":1040,"height":760})
            stack.callback(page.close)
            page.goto(origins[name]+"/health")
            meta=page.evaluate(PROBE,{"world":tape.get("world","yerevan"),"tape":tape,"tier":TIERS[tier],
                                      "profile":False,"sampleIndices":[],"blockFrames":block_frames,"splitWall":split_wall,"forceSingle":toggle and name=="before"})
            meta["layoutSha256"]=sha(encode(meta.pop("geometry")))
            metadata[name]=meta
            pages[name]=page
        if check_load:
            control=browser.new_page(viewport={"width":1040,"height":760})
            stack.callback(control.close)
            control.goto(origins["before"]+"/health")
            control.evaluate(PROBE,{"world":tape.get("world","yerevan"),"tape":tape,"tier":TIERS[tier],
                                    "profile":False,"loadControl":True,"sampleIndices":[]})
            control.evaluate("window.frontlineControlLoad()")
        for block,_ in enumerate(range(0,len(tape["frames"]),block_frames)):
            if check_load:
                calibration.append(control.evaluate("window.frontlineControlLoad()"))
            for name in order if block%2==0 else reversed(order):
                timings[name].extend(pages[name].evaluate("window.frontlineReplayBlock()"))
        if check_load:
            calibration.append(control.evaluate("window.frontlineControlLoad()"))
    frames=tape["frames"]
    raw=[]
    for i,f in enumerate(frames):
        row={"now":f["now"]}
        for arm,samples in timings.items():
            if split_wall:
                total,parts=samples[i]["ms"],{k:v for k,v in samples[i].items() if k!="ms"}
                if abs(sum(parts.values())-total)>.00001 or min(parts.values())<-.00001:
                    raise ValueError("Wall-clock intervals disagree with frame time")
                row[arm]=total
                row[arm+"Wall"]=parts
            else:
                row[arm]=samples[i]
        raw.append(row)
    scratch.mkdir(parents=True,exist_ok=True)
    (scratch/f"paired-{tier}-{round_number}.json").write_bytes(encode({"frames":raw,"control":calibration}))
    result={name:(metadata[name],[r[name] for r in raw if r["now"]>=frames[0]["now"]+1000]) for name in order}
    return result,calibration


def read(folder,index,kind):
    with Image.open(folder/f"{index}-{kind}.png") as img:
        return np.asarray(img.convert("RGBA"),dtype=np.int16)


def compare(left,right,indices):
    counts={"staticAlphaMismatch":0,"actorDepthMaskMismatch":0,"actorUncoveredMaskMismatch":0,
            "worldPixelsOver3":0,"staticPixelsOver3":0,"worldMaxChannelDelta":0,"staticMaxChannelDelta":0}
    covered_counts=[]
    hidden_counts=[]
    for index in indices:
        for kind in ("world","static"):
            before,after=read(left,index,kind),read(right,index,kind)
            diff=np.max(np.abs(before-after),axis=2)
            counts[kind+"PixelsOver3"]+=int(np.count_nonzero(diff>3))
            counts[kind+"MaxChannelDelta"]=max(counts[kind+"MaxChannelDelta"],int(np.max(diff)))
            if kind=="static":
                counts["staticAlphaMismatch"]+=int(np.count_nonzero((before[:,:,3]>0)!=(after[:,:,3]>0)))
        visible=read(right,index,"covered")[:,:,3]>0
        potential=read(right,index,"uncovered")[:,:,3]>0
        counts["actorDepthMaskMismatch"]+=int(np.count_nonzero((read(left,index,"covered")[:,:,3]>0)!=visible))
        counts["actorUncoveredMaskMismatch"]+=int(np.count_nonzero((read(left,index,"uncovered")[:,:,3]>0)!=potential))
        covered_counts.append(int(np.count_nonzero(visible)))
        hidden_counts.append(int(np.count_nonzero(potential & ~visible)))
    return {**counts,"visibleActorPixels":covered_counts,"occludedActorPixels":hidden_counts,
            "pixelsCompared":len(indices)*before.shape[0]*before.shape[1]}


def check_waterline(browser,origin,tape,tier,opts,edition,comparison):
    """Only new background coverage attributable to the offshore mesh may differ."""
    folder=opts.scratch/"without-basin"/tier
    meta,_=run(browser,origin,tape,tier,True,folder,focus=opts.focus_frame,without_basin=True)
    expected=edition["tiers"][tier]
    assert meta["layoutSha256"]==edition["layoutSha256"]
    assert meta["actorIdsEveryFrameSha256"]==expected["actorIdsEveryFrameSha256"]
    indices=expected["sampleIndices"]
    assert meta["sampleIndices"]==indices
    control=compare(opts.scratch/"before"/tier,folder,indices)
    assert masks_equal(control), "Non-basin geometry changed the coverage"
    assert comparison["actorDepthMaskMismatch"]==comparison["actorUncoveredMaskMismatch"]==0
    additions=[]
    for index in indices:
        bare=read(folder,index,"static")[:,:,3]>0
        full=read(opts.scratch/"after"/tier,index,"static")[:,:,3]>0
        assert not np.any(bare & ~full), "Lost background coverage"
        y,x=np.nonzero(full & ~bare)
        if len(x):
            additions.append(dict(frame=index,pixels=int(len(x)),
                boundsXYXY=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]))
    assert sum(a["pixels"] for a in additions)==comparison["staticAlphaMismatch"]
    return dict(withoutBasin=control,addedBackground=additions,lostBackground=0)


def check_rivet(browser,origin,tape,tier,opts,edition,comparison):
    """Isolate coverage from the new steel on the original Coil Market recording."""
    folder=opts.scratch/"without-rivet"/tier
    meta,_=run(browser,origin,tape,tier,True,folder,focus=opts.focus_frame,without_rivet=True)
    expected=edition["tiers"][tier]
    indices=expected["sampleIndices"]
    assert meta["sampleIndices"]==indices
    assert meta["layoutSha256"]==edition["layoutSha256"]
    assert meta["actorIdsEveryFrameSha256"]==expected["actorIdsEveryFrameSha256"]
    control=compare(opts.scratch/"before"/tier,folder,indices)
    assert masks_equal(control) and control["staticPixelsOver3"]==control["worldPixelsOver3"]==0
    assert comparison["actorUncoveredMaskMismatch"]==comparison["staticAlphaMismatch"]==0
    changes=[]
    for index in indices:
        full=opts.scratch/"after"/tier
        bare=read(folder,index,"covered")[:,:,3]>0
        visible=read(full,index,"covered")[:,:,3]>0
        assert not np.any(visible & ~bare), "A new plate cannot expose a hidden actor"
        loss=bare & ~visible
        if not loss.any():
            continue
        # Every lost pixel must be occupied by the plate in the static pass.
        diff=np.max(np.abs(read(full,index,"static")-read(folder,index,"static")),axis=2)
        assert np.all(diff[loss]>3), "Actor changed away from the plate"
        y,x=np.nonzero(loss)
        changes.append(dict(frame=index,pixels=len(x),visibleBefore=int(bare.sum()),visibleAfter=int(visible.sum()),
                            boundsXYXY=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]))
    assert comparison["actorDepthMaskMismatch"]==sum(x["pixels"] for x in changes)
    return dict(withoutRivet=control,coveredByRivet=changes)


def masks_equal(comparison):
    return all(comparison[k]==0 for k in ("staticAlphaMismatch","actorDepthMaskMismatch","actorUncoveredMaskMismatch"))


def fixed_ranges(browser,origins,world):
    probe=Path(__file__).with_name("frontline_range_probe.js").read_text(encoding="utf-8")
    data={"method":"Capture every submitted triangle range at the five fixed tour and deck poses, using 480 × 270, the three detail settings and a 3× High lens. An offscreen triangle has all three vertices beyond the same frustum plane with a numeric margin. Other candidate triangles can still be occluded or miss a frustum corner. Pixel hashes cover the entire static RGBA framebuffer.","editions":{}}
    for name,origin in origins.items():
        page=browser.new_page()
        try:
            page.goto(origin+"/health")
            rows=page.evaluate(probe,world)
        finally:
            page.close()
        totals={k:sum(row[k] for row in rows) for k in
                ("calls","ranges","vertices","provablyOffscreenVertices","frustumCandidateVertices")}
        data["editions"][name]={"totals":totals,"poses":rows}
    if "after" in data["editions"]:
        left,right=(data["editions"][k]["poses"] for k in ("before","after"))
        checks={"sameCamera":("x","y","z","yaw","lens","detail"),"samePixels":("rgbaSha256",),
                "sameFrustumCandidateCount":("frustumCandidateVertices",)}
        for name,columns in checks.items():
            data[name]=len(left)==len(right)==20 and all(a[k]==b[k] for a,b in zip(left,right) for k in columns)
    return data


def toggle_diagnostic(report,scratch,focus,prior=None):
    """Relate preselected tape timestamps to native uploads and independent repeated timings."""
    before,after=(report["editions"][arm] for arm in ("before","after"))
    if before["multiDrawEnabled"] or not after["multiDrawEnabled"] or before["rendererSha256"]!=after["rendererSha256"]:
        raise ValueError("Expected fallback and native paths of the same renderer")
    if prior and prior["tapeSha256"]!=report["tape"]["sha256"]:
        raise ValueError("Prior timestamps belong to a different recording")
    details={}
    for tier,state in before["tiers"].items():
        count=len(state["rounds"])
        runs=[json.loads((scratch/f"paired-{tier}-{k}.json").read_bytes())["frames"] for k in range(1,count+1)]
        profiles=[json.loads((scratch/arm/tier/"profile.json").read_bytes()) for arm in ("before","after")]
        off_uploads,on_uploads=([f["effectUploads"] for f in arm] for arm in profiles)
        if off_uploads!=on_uploads or not any(on_uploads):
            raise ValueError(f"{tier} effect uploads differed or were missing")
        prior_frames={r[0]:r[2:] for r in prior["tiers"][tier]} if prior else {}
        captured=[]
        for index in focus:
            row={"index":index,"seconds":round((runs[0][index]["now"]-runs[0][0]["now"])/1000,4),
                 "effectUploadBytes":[size for size,_ in on_uploads[index]]}
            if index in prior_frames:
                row["priorReleaseMediansMs"]={"approaches":prior_frames[index][0],"sightlines":prior_frames[index][1]}
            for arm,profile,label in zip(("before","after"),profiles,("forcedOff","nativeOn")):
                times=[run[index][arm] for run in runs]
                adjacent=[np.median([run[i][arm] for run in runs]) for i in
                          range(max(index-2,0),min(index+3,len(runs[0]))) if i!=index]
                event=profile[index]
                row[label]={"roundMs":[round(v,2) for v in times],"medianMs":round(float(np.median(times)),2),
                            "fourNeighbourMedianMs":round(float(np.median(adjacent)),2),
                            "admittedActors":len(event["ids"]),
                            "profile":{k:{key:round(value,3) for key,value in event[k].items()}
                                       for k in ("static","actors","effects")}}
                phases=[run[index][arm+"Wall"] for run in runs]
                row[label]["wallMs"]={key:[round(sample[key],3) for sample in phases] for key in phases[0]}
            changes=[r[index]["after"]-r[index]["before"] for r in runs]
            row["medianPairedOnMinusOffMs"]=round(float(np.median(changes)),2)
            row["nativeFasterRepetitions"]=sum(c<0 for c in changes)
            captured.append(row)
        details[tier]={"effectUploadProof":{"frames":len(on_uploads),
                     "uploads":sum(len(u) for u in on_uploads),
                     "bytes":sum(size for frame in on_uploads for size,_ in frame),
                     "uploadListSha256":sha(encode(on_uploads))},"frames":captured}
    return {"wallClock":"Focused runs split elapsed time into renderer.draw excluding its surface copy (scene), the WebGL canvas copy into the game canvas (blit), held equipment frame preparation and drawing (hand), the rest of view.render (other) and the trailing gl.finish call (finish). These intervals can include driver waits. Separate GPU pass queries measure device time.",
            "before":"Forced off; shipping single-draw fallback","after":"Native WEBGL_multi_draw",
            "method":"The same sealed package, tape, effect staging and frame order run in both arms. An untimed repeat of every frame checks the size and FNV-1a byte fingerprint of each ordered effect buffer upload. The profile is one separate instrumented observation; frame timing uses the uninstrumented repeats.",
            "tiers":details}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline",type=Path)
    parser.add_argument("--candidate",type=Path)
    parser.add_argument("--check-rivet",action="store_true",
                        help="Recheck Coil Market coverage with and without its new metal corners.")
    parser.add_argument("--check-waterline",action="store_true",
                        help="Verify newly covered Spindle Quay background against a basin-free control.")
    parser.add_argument("--compare-artwork", action="store_true",
                        help="Pair different map revisions. Allow colour changes while requiring identical layout, actor IDs and masks.")
    parser.add_argument("--scratch",type=Path,default=Path(".local-check/approaches-bench"))
    parser.add_argument("--tape",type=Path,help="Reuse this gzip JSON capture, or create it from the baseline")
    parser.add_argument("--world",default="yerevan",help="Sector key, defaults to Rosevault (yerevan)")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--rounds",type=int,choices=range(1,7),default=2)
    parser.add_argument("--block-frames",type=int,default=0,
                        help="Interleave both builds in blocks of N chronological frames; zero replays whole tapes")
    parser.add_argument("--check-load",action="store_true",
                        help="Time a fixed three-camera baseline GPU workload around adjacent block pairs")
    parser.add_argument("--tier",choices=TIERS,action="append")
    parser.add_argument("--toggle-multi-draw",action="store_true",help="Compare the same build using its fallback and native multi-draw paths")
    parser.add_argument("--capture-proof",type=Path,help="Prior receipt binding the input tape to its layout")
    parser.add_argument("--prior-timestamps",type=Path,help="Prior same-tape timing table for focused frame comparisons")
    parser.add_argument("--fixed-range-audit",action="store_true",help="Measure offscreen triangles and pixels at the fixed tour cameras")
    parser.add_argument("--focus-frame",type=int,action="append",default=[],help="Also verify pixels and report timings at this zero-based tape frame")
    parser.add_argument("--channel",default="chrome")
    opts=parser.parse_args()
    if opts.check_rivet and (opts.world!="tokyo" or not opts.compare_artwork):
        parser.error("--check-rivet requires the Coil Market artwork comparison")
    if opts.check_waterline and (opts.world!="cape-town" or not opts.compare_artwork):
        parser.error("--check-waterline requires the Spindle Quay artwork comparison")
    if opts.compare_artwork and (not opts.candidate or opts.fixed_range_audit or opts.toggle_multi_draw):
        parser.error("Artwork comparisons require --candidate without --toggle-multi-draw or --fixed-range-audit")
    if opts.block_frames<0 or (opts.check_load and not opts.block_frames):
        parser.error("Load checks require positive --block-frames; use zero for whole tapes")
    tiers=opts.tier or list(TIERS)
    packages={"before":opts.baseline}
    if opts.toggle_multi_draw:
        if opts.candidate or not opts.block_frames:parser.error("The toggle compares one package using paired blocks")
        packages["after"]=opts.baseline
    if opts.candidate:
        packages["after"]=opts.candidate
    with sync_playwright() as pw, ExitStack() as stack:
        origins={label:stack.enter_context(local_build(pkg)) for label,pkg in packages.items()}
        browser=stack.enter_context(pw.chromium.launch(channel=opts.channel))
        tape_name="rosevault" if opts.world=="yerevan" else opts.world
        if not tape_name or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in tape_name):
            parser.error("The sector key must be a lowercase map identifier")
        tape,source=take(browser,origins["before"],opts.tape or opts.scratch/(tape_name+".json.gz"),opts.world)
        proof=json.loads(opts.capture_proof.read_bytes()) if opts.capture_proof else None
        if proof and proof["tape"]["sha256"]!=source["sha256"]:raise ValueError("Tape disagrees with capture proof")
        if any(i<0 or i>=len(tape["frames"]) for i in opts.focus_frame):parser.error("Focus frame outside tape")
        editions={}
        for name,pkg in packages.items():
            root=pkg/"wwwroot"
            editions[name]={"dllSha256":sha((pkg/"PrismYard.Server.dll").read_bytes()),
                "frontlinesSha256":sha((root/"assets/frontlines.json").read_bytes()),
                "rendererSha256":{f:sha((root/f).read_bytes()) for f in ("arena.js","depot-renderer.js","world-renderer.js")},
                "tiers":{tier:{"rounds":[]} for tier in tiers}}
        timings={(name,tier):[] for name in packages for tier in tiers}
        controls={tier:[] for tier in tiers}
        for replay in range(opts.rounds+1):
            profile=replay==opts.rounds
            for i,tier in enumerate(tiers if replay%2==0 else tiers[::-1]):
                order=list(packages)
                if (i+replay)%2:
                    order.reverse()
                paired={}
                if opts.block_frames and not profile:
                    paired,control=paired_blocks(browser,origins,tape,tier,order,opts.block_frames,
                                                 opts.scratch,replay+1,opts.check_load,opts.toggle_multi_draw,
                                                 bool(opts.toggle_multi_draw and opts.focus_frame))
                    if control:
                        gpu=[s["gpuMs"] for s in control]
                        controls[tier].append({"samples":len(control),"gpuMs":summarize(gpu),
                            "wallMs":summarize([s["wallMs"] for s in control]),
                            "absoluteGpuChangeBetweenPairsMs":summarize([abs(a-b) for a,b in zip(gpu,gpu[1:])])})
                for name in order:
                    edition=editions[name]
                    folder=opts.scratch/name/tier
                    meta,values=paired[name] if paired else run(browser,origins[name],tape,tier,profile,folder,
                        opts.toggle_multi_draw and name=="before",opts.focus_frame,opts.toggle_multi_draw)
                    if name=="before" and meta["mapRevision"]!=source["sourceMapRevision"] and not (
                        proof and meta["layoutSha256"]==proof["editions"]["before"]["layoutSha256"]):
                        raise ValueError("Tape does not belong to this baseline")
                    edition["layoutSha256"]=meta["layoutSha256"]
                    edition["mapRevision"]=meta["mapRevision"]
                    edition["driver"]=meta["driver"]
                    if opts.fixed_range_audit and edition.get("materialTilesSha256",meta["materialTilesSha256"])!=meta["materialTilesSha256"]:
                        raise ValueError("The material tile set changed between replay passes")
                    edition["materialTilesSha256"]=meta["materialTilesSha256"]
                    edition["multiDrawEnabled"]=meta["multiDrawEnabled"]
                    result=edition["tiers"][tier]
                    if profile:
                        for key in ("passes","actorIdsEveryFrameSha256","admittedActorRange","sampleIndices"):
                            result[key]=meta[key]
                        print(name,tier,"pass timings",result["passes"],flush=True)
                    else:
                        summary=summarize(values)
                        result["rounds"].append(summary)
                        timings[name,tier].extend(values)
                        print(name,tier,"total",replay+1,summary,flush=True)
        report={"method":"One immutable 16-seat recording, chronological timestamps, same 800 × 450 framebuffer. Whole frames use CPU wall time through WebGL finish, without pass hooks. Fresh renderers for each tier, edition and round. The first recorded second warms the renderer. Editions alternate order. A separate diagnostic replay measures static, actor and effect CPU submission and nonoverlapping GPU elapsed-time queries. Counters cover TRIANGLES during the static, actor, and opaque and translucent effect passes. One drawArrays or multiDrawArraysWEBGL call counts as one submission. Vertices are summed over its constituent ranges. Untimed native world images, static images and paired actor-only renders with and without real world depth verify covered silhouettes. Color mismatch counts use at least four channel levels. Cross-tier color changes reflect environmental settings.",
                "tape":source,"browser":browser.version,"editions":editions,"pairedBlockFrames":opts.block_frames}
        if opts.check_load:
            report["loadControl"]={"method":"A third renderer runs the same three fixed baseline camera draws around each adjacent pair of edition blocks. GPU elapsed queries report mean milliseconds per control camera. Edition order alternates in each block and each repetition.",
                                   "rounds":controls}
        comparisons={}
        for name,edition in editions.items():
            ref=edition["tiers"][tiers[0]]
            for tier in tiers:
                result=edition["tiers"][tier]
                result["frameMs"]=summarize(timings[name,tier])
                result["framesPerRound"]=len(timings[name,tier])//opts.rounds
                comparison=compare(opts.scratch/name/tiers[0],opts.scratch/name/tier,result["sampleIndices"])
                result["tierMaskVerification"]={k:comparison[k] for k in ("staticAlphaMismatch","actorDepthMaskMismatch","actorUncoveredMaskMismatch")}
                result["visibleActorPixels"]=comparison["visibleActorPixels"]
                result["occludedActorPixels"]=comparison["occludedActorPixels"]
                result["actorIdsMatchReferenceTier"]=result["actorIdsEveryFrameSha256"]==ref["actorIdsEveryFrameSha256"]
                if name=="after":
                    before=editions["before"]["tiers"][tier]
                    pair=compare(opts.scratch/"before"/tier,opts.scratch/"after"/tier,result["sampleIndices"])
                    pair["actorIdsMatchEveryFrame"]=before["actorIdsEveryFrameSha256"]==result["actorIdsEveryFrameSha256"]
                    matched_before=np.median(np.reshape(timings["before",tier],(opts.rounds,-1)),axis=0)
                    matched_after=np.median(np.reshape(timings["after",tier],(opts.rounds,-1)),axis=0)
                    pair["pairedFrameMs"]={"method":"Median of repeated timings at each identical tape timestamp",
                        "before":summarize(matched_before),"after":summarize(matched_after),
                        "afterMinusBefore":summarize(matched_after-matched_before),
                        "fasterFrames":int(np.count_nonzero(matched_after<matched_before)),
                        "frames":len(matched_before)}
                    comparisons[tier]=pair
        if comparisons:
            report["beforeAfterPixels"]=comparisons
            if opts.check_rivet:
                report["rivet"]={
                    tier:check_rivet(browser,origins["after"],tape,tier,opts,editions["after"],pair)
                    for tier,pair in comparisons.items()
                }
            if opts.check_waterline:
                report["waterline"]={
                    tier:check_waterline(browser,origins["after"],tape,tier,opts,editions["after"],pair)
                    for tier,pair in comparisons.items()
                }
            if opts.compare_artwork:
                report["comparisonMode"]="Different artwork on the same layout. Compare actor masks and IDs, report colour changes."
            report["layoutMatches"]=editions["before"]["layoutSha256"]==editions["after"]["layoutSha256"]
            if opts.world=="yerevan":
                report["rosevaultLayoutMatches"]=report["layoutMatches"]
        if opts.toggle_multi_draw:
            prior=json.loads(opts.prior_timestamps.read_bytes()) if opts.prior_timestamps else None
            report["toggleDiagnostic"]=toggle_diagnostic(report,opts.scratch,opts.focus_frame,prior)
        if opts.fixed_range_audit:
            report["fixedRangeAudit"]=fixed_ranges(browser,origins,opts.world)
        opts.output.parent.mkdir(parents=True,exist_ok=True)
        opts.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
        for edition in editions.values():
            for tier in edition["tiers"].values():
                assert tier["actorIdsMatchReferenceTier"] and masks_equal(tier["tierMaskVerification"]), "Cross-tier visibility mismatch"
                assert any(tier["visibleActorPixels"]) and any(tier["occludedActorPixels"]), "Tape needs visible and occluded examples"
                assert all(tier["passes"][name]["gpuMs"]["p95"]>0 and tier["passes"][name]["draws"]["p95"]>0
                           for name in ("static","actors")), "Missing pass timing"
        if comparisons:
            assert report["layoutMatches"],f"{opts.world} layout changed"
            if opts.check_rivet:
                assert report["tape"]["sha256"]=="a51c2c13bc7163812efd56bb49e700b4c23daf572eb64c03d7d7cb3dc5e4b5b7"
                for tier,result in report["rivet"].items():
                    assert tier=="high" and result["coveredByRivet"]==[
                        dict(frame=103,pixels=10,visibleBefore=5700,visibleAfter=5690,boundsXYXY=[414,227,415,234])
                    ], "Unexpected change to locker coverage"
            elif not opts.check_waterline:
                assert all(masks_equal(c) for c in comparisons.values()),"Before/after visibility differs"
            if opts.compare_artwork:
                assert editions["before"]["mapRevision"] != editions["after"]["mapRevision"], "Expected two map revisions"
                assert all(c["actorIdsMatchEveryFrame"] for c in comparisons.values()), "Actor identities differ"
            else:
                assert all(c["worldPixelsOver3"]==0 and c["staticPixelsOver3"]==0 for c in comparisons.values()),"Before/after scene color differs"
            if opts.fixed_range_audit:
                assert editions["before"]["materialTilesSha256"]==editions["after"]["materialTilesSha256"],"Replay materials differ"
                assert all(report["fixedRangeAudit"][k] for k in
                           ("sameCamera","samePixels","sameFrustumCandidateCount")),"Fixed-pose range audit differs"


if __name__=="__main__":
    main()
