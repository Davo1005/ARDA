"""Compare one Rosevault 8v8 recording on two Windows player packages.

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


def take(browser, origin, path):
    if not path.exists():
        page=browser.new_page(viewport={"width":1040,"height":760})
        try:
            register(page,origin)
            captured,distance=record(page,origin,"yerevan")
        finally:
            page.close()
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(gzip.compress(encode({"capture":captured,"distance":round(distance,2)}),mtime=0))
    raw=gzip.decompress(path.read_bytes())
    doc=json.loads(raw)
    tape=doc["capture"]
    frames=tape["frames"]
    if len(frames)<45 or any(f["count"]!=16 or f["bots"]!=15 for f in frames):
        raise ValueError("Expected a moving full-room capture")
    return tape,{"sha256":sha(raw),"frames":len(frames),"seconds":round((frames[-1]["now"]-frames[0]["now"])/1000,2),
                 "distanceM":doc["distance"],"hostSeats":1,"botSeats":15,"framebuffer":tape["size"],
                 "captureHighFrameIntervalMs":summarize(tape["intervals"]),
                 "captureHighSubmissionMs":summarize(tape["cpu"]),
                 "sourceMapRevision":tape["revision"]}


def run(browser,origin,tape,tier,profile,folder):
    page=browser.new_page(viewport={"width":1040,"height":760})
    # Sample the same 12 positions on every build, including early and late cameras.
    selected=np.linspace(0,len(tape["frames"])-1,12,dtype=int).tolist() if profile else []
    try:
        page.goto(origin+"/health")
        result=page.evaluate(PROBE,{"tape":tape,"tier":TIERS[tier],"profile":profile,"sampleIndices":selected})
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
        result["passes"]={name:{key:summarize([r[name][key] for r in measured])
                                 for key in ("cpuMs","gpuMs","draws","vertices")}
                           for name in ("static","actors")}
        result["actorIdsEveryFrameSha256"]=sha(encode([r["ids"] for r in rows]))
        result["admittedActorRange"]=[min(len(r["ids"]) for r in measured),max(len(r["ids"]) for r in measured)]
        result["sampleIndices"]=selected
    return result,[r["ms"] for r in measured]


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


def masks_equal(comparison):
    return all(comparison[k]==0 for k in ("staticAlphaMismatch","actorDepthMaskMismatch","actorUncoveredMaskMismatch"))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline",type=Path)
    parser.add_argument("--candidate",type=Path)
    parser.add_argument("--scratch",type=Path,default=Path(".local-check/approaches-bench"))
    parser.add_argument("--tape",type=Path,help="Reuse this gzip JSON capture, or create it from the baseline")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--rounds",type=int,choices=range(1,7),default=2)
    parser.add_argument("--tier",choices=TIERS,action="append")
    parser.add_argument("--channel",default="chrome")
    opts=parser.parse_args()
    tiers=opts.tier or list(TIERS)
    packages={"before":opts.baseline}
    if opts.candidate:
        packages["after"]=opts.candidate
    with sync_playwright() as pw, ExitStack() as stack:
        origins={label:stack.enter_context(local_build(pkg)) for label,pkg in packages.items()}
        browser=stack.enter_context(pw.chromium.launch(channel=opts.channel))
        tape,source=take(browser,origins["before"],opts.tape or opts.scratch/"rosevault.json.gz")
        editions={}
        for name,pkg in packages.items():
            root=pkg/"wwwroot"
            editions[name]={"dllSha256":sha((pkg/"PrismYard.Server.dll").read_bytes()),
                "frontlinesSha256":sha((root/"assets/frontlines.json").read_bytes()),
                "rendererSha256":{f:sha((root/f).read_bytes()) for f in ("arena.js","depot-renderer.js","world-renderer.js")},
                "tiers":{tier:{"rounds":[]} for tier in tiers}}
        timings={(name,tier):[] for name in packages for tier in tiers}
        for replay in range(opts.rounds+1):
            profile=replay==opts.rounds
            for i,tier in enumerate(tiers if replay%2==0 else tiers[::-1]):
                order=list(packages)
                if (i+replay)%2:
                    order.reverse()
                for name in order:
                    edition=editions[name]
                    folder=opts.scratch/name/tier
                    meta,values=run(browser,origins[name],tape,tier,profile,folder)
                    if name=="before" and meta["mapRevision"]!=source["sourceMapRevision"]:
                        raise ValueError("Tape does not belong to this baseline")
                    edition["layoutSha256"]=meta["layoutSha256"]
                    edition["mapRevision"]=meta["mapRevision"]
                    edition["driver"]=meta["driver"]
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
        report={"method":"One immutable 16-seat recording, chronological timestamps, same 800 × 450 framebuffer. Whole frames use CPU wall time through WebGL finish, without pass hooks. Fresh renderers for each tier, edition and round. The first recorded second warms the renderer. Editions alternate order. A separate diagnostic replay measures static and actor CPU submission and nonoverlapping GPU elapsed-time queries. Counters include TRIANGLES submitted between world setup and first dynamic effects, and between actor pass entry and exit. Twelve untimed native world images, static images and paired actor-only renders with and without real world depth verify covered silhouettes. Color mismatch counts use at least four channel levels. Cross-tier color changes reflect environmental settings.",
                "tape":source,"browser":browser.version,"editions":editions}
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
            report["rosevaultLayoutMatches"]=editions["before"]["layoutSha256"]==editions["after"]["layoutSha256"]
        opts.output.parent.mkdir(parents=True,exist_ok=True)
        opts.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
        for edition in editions.values():
            for tier in edition["tiers"].values():
                assert tier["actorIdsMatchReferenceTier"] and masks_equal(tier["tierMaskVerification"]), "Cross-tier visibility mismatch"
                assert any(tier["visibleActorPixels"]) and any(tier["occludedActorPixels"]), "Tape needs visible and occluded examples"
                assert all(p["gpuMs"]["p95"]>0 and p["draws"]["p95"]>0 for p in tier["passes"].values()), "Missing pass timing"
        if comparisons:
            assert report["rosevaultLayoutMatches"],"Rosevault layout changed"
            assert all(masks_equal(c) for c in comparisons.values()),"Before/after visibility differs"
            assert all(c["worldPixelsOver3"]==0 and c["staticPixelsOver3"]==0 for c in comparisons.values()),"Before/after scene color differs"


if __name__=="__main__":
    main()
