"""Certify Rosevault's routes, reciprocal centre lines, actual recipients, and signed visits."""

import argparse
from collections import Counter
import hashlib
import importlib.util
from pathlib import Path
from statistics import median
import subprocess
import sys


HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("ink_arrival_suite",HERE.parent/"InkArrivals/run.py")
ink=importlib.util.module_from_spec(spec)
previous=sys.dont_write_bytecode
try:
    sys.dont_write_bytecode=True
    spec.loader.exec_module(ink)
finally:
    sys.dont_write_bytecode=previous
shared=ink.shared
base=ink.base
ROSTERS=("duel","occupied","withoutA3","withoutOtherCyan")


def segments(frames,field):
    result=[]
    for f in frames:
        shot=f[field]
        victims=(shot["cyanRecipient"],shot["amberRecipient"])
        if result and result[-1]["recipients"]==victims:
            result[-1]["end"]=f["tick"]
        else:
            result.append(dict(start=f["tick"],end=f["tick"],recipients=victims))
    return result


def friendly_screen(frames):
    """Measure C1's position on each outgoing C5 ray that actually damaged A3."""
    observed = []
    for frame in frames:
        if frame["occupied"]["cyanRecipient"] != "a3":
            continue
        bodies = {b["body"]: b for b in frame["cyanAimBodies"]}
        ally, enemy = bodies["c1"], bodies["a3"]
        base.check(ally["sameTeam"] and ally["intersects"] and ally["entryM"] < enemy["entryM"],
                   "C1 must physically precede A3 on the C5 ray")
        base.check(frame["withoutOtherCyan"]["cyanRecipient"] == "a3", "C1 changes outgoing recipient")
        observed.append(dict(tick=frame["tick"], allyEntryM=ally["entryM"], enemyEntryM=enemy["entryM"],
                             allyOffsetM=ally["signedOffsetM"]))
    base.check([row["tick"] for row in observed] == list(range(21)), "C5/A3 interception interval")
    return dict(ticksChecked=len(observed), first=observed[0], last=observed[-1],
                maxAbsAllyOffsetM=max(abs(row["allyOffsetM"]) for row in observed),
                allRecipientsIdenticalWithoutC1=True)


def sight(opening,focus,poses):
    pairs=opening["contacts"]
    base.check(len(pairs)==128,"all 128 pairings")
    for p in pairs:
        matrix=next(s for s in opening["race"]["legs"] if s["cyanMark"]==p["cyanMark"])
        base.check(matrix["contactTicksByStartingSeat"][p["cyan"]-1][p["amber"]-1]==p["first"],"signed first sight")
        for direction in ("cyanToAmber","amberToCyan"):
            windows=p[direction]
            base.check(all(0<=a<=b<=p["throughTick"] for a,b in windows) and
                       all(a[1]+1<b[0] for a,b in zip(windows,windows[1:])),"contact windows")
    counters={mode:Counter() for mode in ROSTERS}
    cases=[]
    roster=focus["rosterAtSpawn"]
    base.check(len(roster)==16 and all(p["spawnSequence"]>0 and not p["crouching"] for p in roster.values()),"standing roster")
    for case in focus["assignments"]:
        frames=case["samples"]
        c=f"c{case['cyanSeat']}"
        other="c5" if c=="c1" else "c1"
        base.check(case["pair"]==c+"-a7" and len(frames)==61 and case["first"]==1,"focused pair")
        for t,frame in enumerate(frames):
            for team,identifier in (("cyan",c),("amber","a7")):
                body=frame[team]
                recorded=poses[identifier+"-"+case[team+"Mark"]][t]
                base.check(body["id"]==identifier and all(body[k]==recorded[k] for k in ("x","y","z")) and
                           body["yaw"]==recorded["yawRad"], "room and race pose")
            for direction,key,aim,chords in (("cyanToAmber","cyanRecipient","a7","cyanAimBodies"),
                                            ("amberToCyan","amberRecipient",c,"amberAimBodies")):
                ray=frame[direction]
                base.check(ray["torsoSight"]==(ray["centreHit"] is None) and ray["pulseReaches"]==(ray["pulseHit"] is None),
                           "ray geometry")
                base.check(ray["pulseReaches"]==(frame["duel"][key]==aim),"duel receiver vs production ray")
                if t==0:
                    for hit in ("pulseHit","centreHit"):
                        base.check(any(f["block"]==focus["focusScreen"]["block"] for f in ray[hit]["faces"]),
                                   "initial ray must hit northern screen")
                if t==1:
                    base.check(ray["pulseReaches"] and ray["torsoSight"],"tick one opening")
                for mode in ROSTERS:
                    shot=frame[mode]
                    base.check(shot["acceptedShots"]==2,"unaccepted native command")
                    victim=shot[key]
                    eligible=[v for v in frame[chords] if v["reachableEnemy"] and
                              (mode!="duel" or v["body"]==aim) and (mode!="withoutA3" or v["body"]!="a3") and
                              (mode!="withoutOtherCyan" or v["body"]!=other)]
                    # FindDeviceTarget orders eligible opponents by their projected centres.
                    predicted=min(eligible,key=lambda r:r["centreAlongM"])["body"] if eligible else None
                    base.check(victim==predicted,"room damage disagrees with nearest eligible enemy")
                    typ="miss" if victim is None else "intendedHit" if victim==aim else "interception"
                    counters[mode]["accepted"]+=1
                    counters[mode][typ]+=1
                    if typ=="interception":
                        base.check(shot["otherRecipientPoses"][victim]==roster[victim],"intercepted bystander moved")
        def selected(t):
            frame=frames[t]
            return dict(tick=t,clearanceXmm=1000*frame["clearanceXAtNorthFaceM"],
                        cyanOnlyClearanceXmm=1000*frame["cyanMovesAlone"]["clearanceXAtNorthFaceM"],
                        amberOnlyClearanceXmm=1000*frame["amberMovesAlone"]["clearanceXAtNorthFaceM"],
                        cyanToA3ChordMarginMm=1000*next(r["radiusMinusAbsOffsetM"] for r in frame["cyanAimBodies"] if r["body"]=="a3"),
                        amberToOtherCyanChordMarginMm=1000*next(r["radiusMinusAbsOffsetM"] for r in frame["amberAimBodies"] if r["body"]==other))
        cases.append(dict(pair=case["pair"],cyanMark=case["cyanMark"],amberMark=case["amberMark"],first=case["first"],
                          cyanToAmber=case["cyanWindows"],amberToCyan=case["amberWindows"],
                          cyanMovesAloneThrough60=ink.held_windows(frames,"cyanMovesAlone"),
                          amberMovesAloneThrough60=ink.held_windows(frames,"amberMovesAlone"),
                          roomReceivers={mode:segments(frames,mode) for mode in ROSTERS},
                          selectedTicks=[selected(t) for t in (0,1,2,19,20,21,28,60)]))
        if c == "c5":
            cases[-1]["c1OnC5RayToA3"] = friendly_screen(frames)
    base.check(len(cases)==4,"both marks on both focused pairs")
    return dict(trials=128,withContact=sum(p["first"] is not None for p in pairs),
                medianFirstTick=median(p["first"] for p in pairs if p["first"] is not None),
                windowCount={k:sum(len(p[k]) for p in pairs) for k in ("cyanToAmber","amberToCyan")},
                focusScreen=focus["focusScreen"],cases=cases,roomShots=counters)


def certify(pub,out,phase,release,return_control):
    sealed=out/"sealed"
    get=lambda suffix:base.read(sealed/f"{phase}-rosevault-{suffix}")
    chart,opening,focus,physical=map(get,("tracks.json.gz","openings.json","contact.json","returns.json"))
    base.check(chart["release"]==release and chart["mapRevision"]==opening["mapRevision"]==focus["mapRevision"]==physical["revision"],
               "edition")
    base.check(chart["serverSha256"]==hashlib.sha256((pub/"PrismYard.Server.dll").read_bytes()).hexdigest(),"own DLL")
    signed=next(r for r in base.read(base.ARCHIVE/"broadsheet/races.json")["candidate"]["sectors"] if r["name"]=="Rosevault")
    base.check(all(signed[k]==opening["race"][k] for k in ("summary","legs","sides","name")),"Broadsheet opening archive")
    sections=("views","contacts","protections","doorReturns","trips","bots")
    historical=base.read(base.ARCHIVE/"postbell/rosevault-return.json")
    base.check(all(physical[k]==historical[k] for k in sections),"Postbell signed physical archive")
    if return_control is not None:
        warm=base.read(return_control)
        base.check(all(physical[k]==warm[k] for k in sections),"warm Broadsheet return control")
    walks,poses=shared.measure_walks(chart,base.read(out/f"{phase}-xyz.json"),signed)
    split=shared.compare_marks(walks,opening["contacts"])
    timing=shared.median_times(walks)
    exposure=sight(opening,focus,poses)
    hashes=dict(walks=base.digest(chart["paths"]),openings=base.digest(opening["contacts"]),
                focus=base.digest(focus["assignments"]),roster=base.digest(focus["rosterAtSpawn"]),
                signedReturns=base.digest({k:physical[k] for k in sections}))
    report=dict(release=release,world=chart["world"],mapRevision=chart["mapRevision"],serverSha256=chart["serverSha256"],
                geometrySha256=chart["geometrySha256"],tickRate=60,walkSpeedMps=chart["walkSpeed"],routeCount=32,
                samples=sum(len(v) for v in poses.values()),arrivalFirsts=signed["summary"],
                walks=list(walks.values()),split=split,timing=timing,exposure=exposure,
                physical={k:len(physical[k]) for k in sections},patrolLegs={b["team"]:len(b["turns"]) for b in physical["bots"]},
                equalities=hashes,scope="128 paired standing races. Each focused tick includes fresh native shots in a duel, full room, and two otherwise occupied omission controls. Bystanders keep their original spawn positions.")
    base.write(sealed/f"{phase}-rosevault.json",report)
    if phase=="after":
        prior=base.read(sealed/"before-rosevault.json")
        base.check(prior["equalities"]==hashes,"native release comparison")
        base.write(sealed/"comparison.json",dict(publications=[{k:v[k] for k in ("release","world","mapRevision","serverSha256","geometrySha256")}
            for v in (prior,report)],split={k:v for k,v in split.items() if k!="pairs"},
            **{k:report[k] for k in ("routeCount","samples","arrivalFirsts","timing","exposure","physical","patrolLegs","equalities","scope")}))
    print(f"PASS {release}: {report['samples']} signed positions, 128 pairings, 1952 accepted native shots")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition",choices=("before","after"))
    parser.add_argument("publication",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("name")
    parser.add_argument("--return-control",type=Path,help="Also compare this independently recorded RosevaultReturn receipt")
    parser.add_argument("--seal-existing",action="store_true")
    args=parser.parse_args()
    pub,out=args.publication.resolve(),args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    phase=args.edition
    if not args.seal_existing:
        binary=out/f"bin-{phase}"
        subprocess.run(["dotnet","build",str(HERE/"Rosevault.csproj"),"-c","Release","--artifacts-path",
                        str(out/f"compiler-{phase}"),"-o",str(binary),f"-p:GameDir={pub}","-v:q"],check=True)
        subprocess.run(["dotnet",str(binary/"BotNavigationChecks.dll"),str(pub),str(out/"sealed"/phase),args.name],check=True)
    certify(pub,out,phase,args.name,args.return_control)


if __name__=="__main__":
    main()
