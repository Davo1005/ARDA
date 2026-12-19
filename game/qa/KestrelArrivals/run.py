"""Run Kestrel's signed opening and physical fixtures with the selected publication."""

import argparse
from collections import Counter
import hashlib
import importlib.util
import math
from pathlib import Path
from statistics import median
import subprocess
import sys


HERE = Path(__file__).resolve().parent
# Share the chart decoder's movement definitions without making this fixture
# sensitive to the working directory or writing a cache into the sibling project.
spec = importlib.util.spec_from_file_location("tideglass_arrival_metrics", HERE.parent / "TideglassArrivals/run.py")
base = importlib.util.module_from_spec(spec)
previous = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    spec.loader.exec_module(base)
finally:
    sys.dont_write_bytecode = previous


def measure_walks(chart, xyz, archive):
    walks, poses = {}, {}
    for w in chart["paths"]:
        name = w["name"]
        rows = [dict(zip(chart["fields"], a, strict=True)) for a in w["samples"]]
        base.check([a[1:4] for a in w["samples"]] == xyz[name], name + " independent native replay")
        seat = next(s for s in archive["sides"] if s["team"] == w["team"])["seats"][w["slot"] - 1]
        base.check(seat[f"mark{w['mark']}DeckTicks"] == w["arrivalTick"] == len(rows)-1 and
                   abs(seat[f"mark{w['mark']}DeckMetres"]-w["metresToDeck"]) <= .00050001, name + " archived arrival")
        base.check(w["plans"] == 1 and w["maxFlatError"] == w["maxTerrainError"] == 0 and
                   w["maxBudgetError"] < 1e-12, name + " input/geometry control")
        for a in rows[1:]:
            base.check(a["grounded"] and abs(a["groundY"] - a["y"]) < 1e-7 and
                       abs(math.hypot(a["forward"], a["strafe"]) - min(1,max(.15,a["targetDistanceM"]/.95))) < 1e-12,
                       name + " footing or waypoint response")
        ramp = next(a["tick"] for a in rows if a["surface"].endswith("-ramp"))
        side = rows[ramp]["surface"]
        base.check(all(a["surface"]=="ground" for a in rows[:ramp]) and
                   all(a["surface"]==side for a in rows[ramp:-1]) and rows[-1]["surface"]=="deck", name+" ramp sequence")
        spacing = Counter()
        for a,b in zip(rows[1:],rows[2:]):
            if b["targetChanged"]:
                spacing[str(round(math.hypot(b["targetX"]-a["targetX"], b["targetZ"]-a["targetZ"]),3))] += 1
        walks[name] = dict(name=name,team=w["team"],slot=w["slot"],mark=w["mark"],arrivalTick=w["arrivalTick"],
                           firstRampTick=ramp, ramp=side, metresToDeck=w["metresToDeck"], total=base.metrics(rows[1:]),
                           approach=base.metrics(rows[1:ramp+1]), climb=base.metrics(rows[ramp+1:]),
                           steeringTargetSpacingMetres=spacing, maxFlatError=w["maxFlatError"],
                           maxTerrainError=w["maxTerrainError"],maxBudgetError=w["maxBudgetError"])
        poses[name] = rows
    base.check(len(walks) == len(xyz) == 32, "all starts and marks")
    return walks, poses


def compare_marks(walks, pairings):
    # All counterfactuals use the actual horizontal polylines. Native input and
    # heading controls progressively restore the measured travel times.
    counts = {k:Counter() for k in ("distanceOnly","withMagnitude","native")}
    by_mark = {m:Counter() for m in ("A","B")}
    seat_wins = {team: [0]*8 for team in ("cyan","amber")}
    transitions = Counter()
    magnitude_to_native = Counter()
    assignment = {}
    cases = []
    for p in pairings:
        c,a = [walks[f"{t[0]}{p[t]}-{p[t+'Mark']}"] for t in ("cyan","amber")]
        base.check(c["arrivalTick"] == p["cyanDeckTick"] and a["arrivalTick"] == p["amberDeckTick"], "paired timing")
        def sign(delta):
            return "cyan" if delta < -1e-10 else "amber" if delta > 1e-10 else "tie"
        budget_c,budget_a = c["total"]["budget"],a["total"]["budget"]
        delta = {k:budget_c[k]-budget_a[k] for k in base.BUDGET}
        expected = sign(delta["distanceS"])
        magnitude = sign(sum(delta[k] for k in ("distanceS","startS","throttleS")))
        actual = sign(c["arrivalTick"]-a["arrivalTick"])
        base.check(actual == sign(sum(delta.values())), "pairwise budget closure")
        counts["distanceOnly"][expected] += 1
        counts["withMagnitude"][magnitude] += 1
        counts["native"][actual] += 1
        transitions[expected+"To"+actual.capitalize()] += 1
        magnitude_to_native[magnitude+"To"+actual.capitalize()] += 1
        by_mark[p["cyanMark"]][actual] += 1
        assignment[p["cyan"],p["amber"],p["cyanMark"]]=(actual,c["arrivalTick"]-a["arrivalTick"])
        if actual != "tie":
            seat_wins[actual][p[actual]-1] += 1
        cases.append(dict(cyan=c["name"],amber=a["name"],native=actual,distanceOnly=expected,withMagnitude=magnitude,
                          cyanMinusAmberTicks=c["arrivalTick"]-a["arrivalTick"],cyanMinusAmberBudgetS=delta))
    flipped=[]
    for cyan,amber,mark in assignment:
        if mark!="A":
            continue
        wa,da=assignment[cyan,amber,"A"]
        wb,db=assignment[cyan,amber,"B"]
        if wa!=wb:
            flipped.append(dict(cyan=cyan,amber=amber,cyanMarkA=dict(winner=wa,cyanMinusAmberTicks=da),
                                cyanMarkB=dict(winner=wb,cyanMinusAmberTicks=db)))
    return dict(winnersByControl=counts,distanceToNative=transitions,magnitudeToNative=magnitude_to_native,
                byCyanMark=by_mark,firstEntriesPerSeat=seat_wins,markSwapReversals=flipped,pairs=cases)


def median_times(walks):
    groups = {}
    for team in ("cyan","amber"):
        ranked=sorted((w for w in walks.values() if w["team"]==team),key=lambda w:w["arrivalTick"])
        pair=ranked[7:9]
        mean=lambda fn: math.fsum(fn(w) for w in pair)/2
        groups[team]=dict(names=[w["name"] for w in pair], arrivalTicks=mean(lambda w:w["arrivalTick"]),
                          rampTicks=mean(lambda w:w["firstRampTick"]),climbTicks=mean(lambda w:w["climb"]["ticks"]),
                          metres=mean(lambda w:w["metresToDeck"]), turns15=mean(lambda w:w["total"]["turns15"]),
                          slowTicks=mean(lambda w:w["total"]["slowTicks"]),
                          reducedInputTicks=mean(lambda w:w["total"]["reducedInputTicks"]),
                          **{k:mean(lambda w:w["total"]["budget"][k]) for k in base.BUDGET})
    c,a=groups.values()
    delta={k:c[k]-a[k] for k in c if k!="names"}
    base.check(abs(sum(delta[k] for k in base.BUDGET)-delta["arrivalTicks"]/60)<1e-10, "median timing")
    return dict(centralWalks=groups,cyanMinusAmber=delta,elapsedGapSeconds=delta["arrivalTicks"]/60,
                approachGapSeconds=delta["rampTicks"]/60,climbGapSeconds=delta["climbTicks"]/60)


def verify_contact(opening, focus, poses):
    cases=[]
    pairs=opening["contacts"]
    for p in pairs:
        leg=next(r for r in opening["race"]["legs"] if r["cyanMark"]==p["cyanMark"])
        base.check(leg["contactTicksByStartingSeat"][p["cyan"]-1][p["amber"]-1]==p["first"],"historic contact")
        for d in ("cyanToAmber","amberToCyan"):
            windows=p[d]
            base.check(all(0<=lo<=hi<=p["throughTick"] for lo,hi in windows)
                       and all(i[1]+1<j[0] for i,j in zip(windows,windows[1:])),"window continuity")
    for assignment in focus["assignments"]:
        s=assignment["samples"]
        base.check(len(s)==61 and assignment["first"]==7, "focused timing")
        for i,r in enumerate(s):
            for who,stem in (("cyan","c7"),("amber","a6")):
                ref=poses[f"{stem}-{assignment[who+'Mark']}"][i]
                actor=r[who]
                base.check(all(actor[k]==ref[k] for k in ("x","y","z")) and actor["yaw"]==ref["yawRad"],"focused pose")
            for d in ("cyanToAmber","amberToCyan"):
                ray=r[d]
                base.check(ray["torsoSight"]==(ray["centreHit"] is None)
                           and ray["pulseReaches"]==(ray["pulseHit"] is None),"native ray")
        for d in ("cyanToAmber","amberToCyan"):
            for typ in ("pulseHit","centreHit"):
                hit=s[6][d][typ]
                base.check(any(f["block"]==focus["focusScreen"]["block"] for f in hit["faces"])
                           and s[7][d][typ] is None, "blocking face at transition")
        def windows(who):
            ticks=[]
            for f in s:
                if f[who]["cyanToAmber"] or f[who]["amberToCyan"]:
                    t=f["tick"]
                    if ticks and ticks[-1][1]==t-1:
                        ticks[-1][1]=t
                    else:
                        ticks.append([t,t])
            return ticks
        event={}
        for t in (0,5,6,7,8,39,40,60):
            event[str(t)]={"clearanceZmm":1000*s[t]["clearanceZAtEastFaceM"],
                           "ifOnlyCyanMovesZmm":1000*s[t]["cyanMovesAlone"]["clearanceZAtEastFaceM"],
                           "ifOnlyAmberMovesZmm":1000*s[t]["amberMovesAlone"]["clearanceZAtEastFaceM"],
                           **{actor:{k:s[t][actor][k] for k in ("x","y","z","yaw")} for actor in ("cyan","amber")}}
        cases.append(dict(cyanMark=assignment["cyanMark"],amberMark=assignment["amberMark"],first=7,
                          cyanToAmber=assignment["cyanWindows"],amberToCyan=assignment["amberWindows"],
                          cyanMovesAloneThrough60=windows("cyanMovesAlone"),amberMovesAloneThrough60=windows("amberMovesAlone"),
                          selectedTicks=event))
    return dict(trials=len(pairs),withContact=sum(p["first"] is not None for p in pairs),
                medianFirstTick=median(p["first"] for p in pairs if p["first"] is not None),
                reciprocalWindowCounts={k:sum(len(p[k]) for p in pairs) for k in ("cyanToAmber","amberToCyan")},
                cyan7Amber6=cases,focusScreen=focus["focusScreen"])


def certify(publication,out,phase,release):
    files=out/"sealed"
    get=lambda suffix:base.read(files/f"{phase}-kestrel-{suffix}")
    chart,opening,focus,physical=map(get,("tracks.json.gz","openings.json","contact.json","returns.json"))
    base.check(release==chart["release"] and chart["mapRevision"]==opening["mapRevision"]==focus["mapRevision"]==physical["revision"],"publication")
    base.check(chart["serverSha256"]==hashlib.sha256((publication/"PrismYard.Server.dll").read_bytes()).hexdigest(),"loaded DLL")
    archive=next(s for s in base.read(base.ARCHIVE/"flaskline/relay-races.json")["candidate"]["sectors"] if s["name"]=="Kestrel Cableway")
    base.check(all(archive[k]==opening["race"][k] for k in ("name","sides","legs","summary")),"Flaskline opening archive")
    historic=base.read(base.ARCHIVE/"windbreak/kestrel-return.json")
    sections=("protections","doorReturns","trips","bots")
    base.check(all(physical[k]==historic[k] for k in sections),"signed physical archive")
    walks,poses=measure_walks(chart,base.read(out/f"{phase}-xyz.json"),archive)
    timing=median_times(walks)
    split=compare_marks(walks,opening["contacts"])
    contacts=verify_contact(opening,focus,poses)
    receipts=dict(nativePosesInputsAndBudgets=base.digest(chart["paths"]),pairings=base.digest(opening["contacts"]),
                  focus=base.digest(focus["assignments"]),physical=base.digest({k:physical[k] for k in sections}))
    report=dict(release=release,world=chart["world"],mapRevision=chart["mapRevision"],serverSha256=chart["serverSha256"],
                geometrySha256=chart["geometrySha256"],tickRate=60,walkSpeedMps=chart["walkSpeed"],routeCount=32,
                samples=sum(len(rows) for rows in poses.values()),arrivalFirsts=archive["summary"],walks=list(walks.values()),
                split=split,timing=timing,exposure=contacts,physical={k:len(physical[k]) for k in sections},
                patrolLegs={v["team"]:len(v["turns"]) for v in physical["bots"]},equalities=receipts,
                scope="Native standing paired walkthroughs, no combat or third actors. Windows include both players' first access. Held-actor controls cover ticks 0–60.")
    base.write(files/f"{phase}-kestrel.json",report)
    if phase=="after":
        prior=base.read(files/"before-kestrel.json")
        base.check(prior["equalities"]==receipts,"native outcome changed")
        base.write(files/"comparison.json",dict(publications=[{k:r[k] for k in ("release","world","mapRevision","serverSha256","geometrySha256")}
            for r in (prior,report)],split={k:v for k,v in split.items() if k!="pairs"},
            **{k:report[k] for k in ("routeCount","samples","arrivalFirsts","timing","exposure","physical","patrolLegs","equalities","scope")}))
    print(f"PASS {release}: {report['samples']} independently reproduced positions; 128 pairings; 2 focused reciprocal runs")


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
        subprocess.run(["dotnet","build",str(HERE/"Kestrel.csproj"),"-c","Release","--artifacts-path",
                        str(out/f"compiler-{phase}"),"-o",str(binary),f"-p:GameDir={pub}","-v:q"],check=True)
        subprocess.run(["dotnet",str(binary/"BotNavigationChecks.dll"),str(pub),str(out/"sealed"/phase),args.name],check=True)
    certify(pub,out,phase,args.name)


if __name__=="__main__":
    main()
