"""Certify Ink Junction's actual deck walks, first sight, room shots, and returns."""

import argparse
from collections import Counter
import hashlib
import importlib.util
from pathlib import Path
from statistics import median
import subprocess
import sys


HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("kestrel_arrival_suite",HERE.parent/"KestrelArrivals/run.py")
shared=importlib.util.module_from_spec(spec)
previous=sys.dont_write_bytecode
try:
    sys.dont_write_bytecode=True
    spec.loader.exec_module(shared)
finally:
    sys.dont_write_bytecode=previous
base=shared.base


def held_windows(samples, actor):
    result=[]
    for frame in samples:
        if frame[actor]["cyanToAmber"] or frame[actor]["amberToCyan"]:
            tick=frame["tick"]
            if result and result[-1][1]+1==tick:
                result[-1][1]=tick
            else:
                result.append([tick,tick])
    return result


def certify_sight(opening,focus,poses):
    pairs=opening["contacts"]
    base.check(len(pairs)==128, "all opening assignments")
    for p in pairs:
        leg=next(v for v in opening["race"]["legs"] if v["cyanMark"]==p["cyanMark"])
        base.check(p["first"]==leg["contactTicksByStartingSeat"][p["cyan"]-1][p["amber"]-1],"first contact regression")
        for direction in ("cyanToAmber","amberToCyan"):
            windows=p[direction]
            base.check(all(0<=lo<=hi<=p["throughTick"] for lo,hi in windows)
                       and all(a[1]+1<b[0] for a,b in zip(windows,windows[1:])),"native sight windows")
    outcomes={"duel":Counter(),"occupied":Counter()}
    focus_cases=[]
    for assignment in focus["assignments"]:
        frames=assignment["samples"]
        base.check(len(frames)==61 and assignment["first"]==2,"two-seat exposure onset")
        for tick,f in enumerate(frames):
            for team,seat in (("cyan","c5"),("amber","a7")):
                ref=poses[seat+"-"+assignment[team+"Mark"]][tick]
                actor=f[team]
                base.check(all(actor[k]==ref[k] for k in ("x","y","z")) and actor["yaw"]==ref["yawRad"],"camera vs native walk")
            for direction,shooter,victim in (("cyanToAmber","cyanRecipient","a7"),("amberToCyan","amberRecipient","c5")):
                ray=f[direction]
                base.check(ray["torsoSight"]==(ray["centreHit"] is None) and ray["pulseReaches"]==(ray["pulseHit"] is None),
                           "native ray closure")
                base.check(ray["pulseReaches"]==(f["duel"][shooter]==victim),"geometry vs native duel recipient")
                for name in outcomes:
                    base.check(f[name]["acceptedShots"]==2,"room rejected a shot")
                    recipient=f[name][shooter]
                    outcomes[name]["accepted"]+=1
                    outcomes[name]["miss" if recipient is None else "intendedHit" if recipient==victim else "interception"]+=1
            base.check(f["duel"]==f["occupied"],"intervening occupied actor changed an actual shot")
        for direction in ("cyanToAmber","amberToCyan"):
            for hit in ("centreHit","pulseHit"):
                base.check(any(v["block"]==focus["focusScreen"]["block"] for v in frames[1][direction][hit]["faces"])
                           and frames[2][direction][hit] is None,"exact gallery corner transition")
        def event(t):
            f=frames[t]
            return dict(tick=t,clearanceXmm=1000*f["clearanceXAtNorthFaceM"],
                        cyanOnlyClearanceXmm=1000*f["cyanMovesAlone"]["clearanceXAtNorthFaceM"],
                        amberOnlyClearanceXmm=1000*f["amberMovesAlone"]["clearanceXAtNorthFaceM"],
                        **{k:{v:f[k][v] for v in ("x","y","z","yaw")} for k in ("cyan","amber")},
                        duel=f["duel"],occupied=f["occupied"])
        focus_cases.append(dict(cyanMark=assignment["cyanMark"],amberMark=assignment["amberMark"],first=assignment["first"],
                                cyanToAmber=assignment["cyanWindows"],amberToCyan=assignment["amberWindows"],
                                cyanMovesAloneThrough60=held_windows(frames,"cyanMovesAlone"),
                                amberMovesAloneThrough60=held_windows(frames,"amberMovesAlone"),
                                selectedTicks=[event(i) for i in (0,1,2,3,21,22,60)]))
    return dict(trials=len(pairs),withContact=sum(p["first"] is not None for p in pairs),
                medianFirstTick=median(p["first"] for p in pairs if p["first"] is not None),
                windowCount={k:sum(len(p[k]) for p in pairs) for k in ("cyanToAmber","amberToCyan")},
                cyan5Amber7=focus_cases,focusScreen=focus["focusScreen"],roomShots=outcomes)


def certify(pub,out,phase,release):
    files=out/"sealed"
    get=lambda suffix:base.read(files/f"{phase}-ink-{suffix}")
    chart,opening,focus,physical=map(get,("tracks.json.gz","openings.json","contact.json","returns.json"))
    base.check(release==chart["release"] and chart["mapRevision"]==opening["mapRevision"]==focus["mapRevision"]==physical["revision"],
               "publication identity")
    base.check(chart["serverSha256"]==hashlib.sha256((pub/"PrismYard.Server.dll").read_bytes()).hexdigest(),"own assembly")
    historical=next(s for s in base.read(base.ARCHIVE/"lampline/signal-races.json")["candidate"]["sectors"] if s["name"]=="Ink Junction")
    base.check(all(historical[k]==opening["race"][k] for k in ("name","sides","legs","summary")), "Lampline signed opening archive")
    doors=base.read(base.ARCHIVE/"carbonleaf/ink-return.json")
    base.check(doors["trips"]==physical["trips"],"Carbonleaf signed accessibility archive")
    walks,poses=shared.measure_walks(chart,base.read(out/f"{phase}-xyz.json"),historical)
    split=shared.compare_marks(walks,opening["contacts"])
    timing=shared.median_times(walks)
    contacts=certify_sight(opening,focus,poses)
    patr={}
    for team in opening["patrols"]:
        legs=team["legs"]
        base.check(len(legs)==10 and legs[-1]["name"]=="Original spawn" and all(v["contacts"]==0 and v["errorMetres"]<.45
                   for v in legs),"native bot return")
        patr[team["team"]]=dict(legs=len(legs),totalTicks=sum(v["ticks"] for v in legs),
                               wallContacts=sum(v["contacts"] for v in legs),replans=sum(v["replans"] for v in legs),
                               spawnErrorMetres=legs[-1]["errorMetres"])
    receipts=dict(nativePosesInputsAndBudgets=base.digest(chart["paths"]),pairings=base.digest(opening["contacts"]),
                  focusedEyesAndShots=base.digest(focus["assignments"]),signedReturns=base.digest(physical["trips"]),
                  patrols=base.digest(opening["patrols"]))
    report=dict(release=release,world=chart["world"],mapRevision=chart["mapRevision"],serverSha256=chart["serverSha256"],
                geometrySha256=chart["geometrySha256"],tickRate=60,walkSpeedMps=chart["walkSpeed"],routeCount=32,
                samples=sum(len(w) for w in poses.values()),arrivalFirsts=historical["summary"],walks=list(walks.values()),
                split=split,timing=timing,exposure=contacts,signedPhysical=dict(teamStanceTrips=len(physical["trips"]),
                targetsPerTrip=[p["name"] for p in physical["trips"][0]["visits"]]),patrols=patr,equalities=receipts,
                scope="Reciprocal standing automatic geometry through both entries; independent Fitter slot-19 room shots on each moving frame through tick 60, in duels and full rooms with the other 14 players standing at spawn.")
    base.write(files/f"{phase}-ink.json",report)
    if phase=="after":
        prior=base.read(files/"before-ink.json")
        base.check(prior["equalities"]==receipts,"native release behavior changed")
        base.write(files/"comparison.json",dict(publications=[{k:r[k] for k in ("release","world","mapRevision","serverSha256","geometrySha256")}
            for r in (prior,report)],split={k:v for k,v in split.items() if k!="pairs"},
            **{k:report[k] for k in ("routeCount","samples","arrivalFirsts","timing","exposure","signedPhysical","patrols","equalities","scope")}))
    print(f"PASS {release}: {report['samples']} signed positions, 128 pairs, 488 actual shots, 20 patrol legs")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition",choices=("before","after"))
    parser.add_argument("publication",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("name")
    parser.add_argument("--seal-existing",action="store_true")
    args=parser.parse_args()
    pub,out=args.publication.resolve(),args.output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    phase=args.edition
    if not args.seal_existing:
        binary=out/f"bin-{phase}"
        subprocess.run(["dotnet","build",str(HERE/"Ink.csproj"),"-c","Release","--artifacts-path",
                        str(out/f"compiler-{phase}"),"-o",str(binary),f"-p:GameDir={pub}","-v:q"],check=True)
        subprocess.run(["dotnet",str(binary/"BotNavigationChecks.dll"),str(pub),str(out/"sealed"/phase),args.name],check=True)
    certify(pub,out,phase,args.name)


if __name__=="__main__":
    main()
