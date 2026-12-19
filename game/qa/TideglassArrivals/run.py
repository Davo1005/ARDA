"""Certify both published Tideglass races at 60 Hz and preserve the native replay."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import subprocess


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "verification/arda-worlds"
BUDGET = ("distanceS","startS","throttleS","steeringS","terrainS","collisionS")


def read(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(path.read_bytes())


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def check(value, message):
    if not value:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",",":")).encode()).hexdigest()


def metrics(rows):
    return dict(ticks=len(rows), metres=math.fsum(r["stepM"] for r in rows),
                turns15=sum(r["turnDeg"]>=15 for r in rows), turnDegrees=math.fsum(r["turnDeg"] for r in rows),
                slowTicks=sum(r["stepM"]<.02 for r in rows), stoppedTicks=sum(r["stepM"]<1e-6 for r in rows),
                waitingTicks=sum(r["phase"]=="no-input" for r in rows), wallTicks=sum(r["wallEvent"] for r in rows),
                replanTicks=sum(r["replan"] for r in rows), targetChanges=sum(r["targetChanged"] for r in rows),
                reducedInputTicks=sum(math.hypot(r["forward"],r["strafe"])<1-1e-10 for r in rows),
                minimumInputTicks=sum(math.hypot(r["forward"],r["strafe"])<=.15+1e-10 for r in rows),
                phases=Counter(r["phase"] for r in rows),budget={k:math.fsum(r[k] for r in rows) for k in BUDGET})


def routes(chart, xyz, signed):
    measured, keyed = [], {}
    sample_count = 0
    for w in chart["paths"]:
        name, values = w["name"], w["samples"]
        check([r[1:4] for r in values] == xyz[name], name+" independent native XYZ")
        check(w["maxFlatError"] == w["maxTerrainError"] == 0 and w["maxBudgetError"]<1e-12
              and w["plans"]==1, name+" controls")
        sample_count += len(values)
        rows = [dict(zip(chart["fields"],v,strict=True)) for v in values]
        expected = next(s for s in signed["sides"] if s["team"]==w["team"])["seats"][w["slot"]-1]
        check(expected[f"mark{w['mark']}DeckTicks"]==w["arrivalTick"]==len(rows)-1
              and abs(expected[f"mark{w['mark']}DeckMetres"]-w["metresToDeck"])<=.00050001,name+" archived arrival")
        for r in rows[1:]:
            check(r["grounded"] and abs(r["groundY"]-r["y"])<1e-7,name+" footing")
            req=math.hypot(r["forward"],r["strafe"])
            check(abs(req-max(.15,min(1,r["targetDistanceM"]/.95)))<1e-12,name+" native waypoint response")
        ramp=next(r["tick"] for r in rows if r["surface"].endswith("-ramp"))
        check(all(r["surface"]=="ground" for r in rows[:ramp])
              and all(r["surface"]=="north-ramp" for r in rows[ramp:-1]) and rows[-1]["surface"]=="deck",
              name+" surface sequence")
        total=metrics(rows[1:])
        waypoint_legs=Counter()
        for a,b in zip(rows[1:],rows[2:]):
            if b["targetChanged"]:
                spacing=math.hypot(b["targetX"]-a["targetX"],b["targetZ"]-a["targetZ"])
                waypoint_legs[str(round(spacing,3))]+=1
        trace=dict(name=name,team=w["team"],slot=w["slot"],mark=w["mark"],arrivalTick=w["arrivalTick"],
                   firstRampTick=ramp,metresToDeck=total["metres"],total=total,approach=metrics(rows[1:ramp+1]),
                   climb=metrics(rows[ramp+1:]),steeringTargetSpacingMetres=waypoint_legs,
                   maxFlatXzDifferenceM=w["maxFlatError"],
                   maxUnblockedXzDifferenceM=w["maxTerrainError"])
        measured.append(trace)
        keyed[name]=rows
    check(len(measured)==len(xyz)==32,"32 routes")
    return measured,keyed,sample_count


def attribution(walks,rows):
    central={}
    middle={}
    for team in ("cyan","amber"):
        ranked=sorted((r for r in walks if r["team"]==team),key=lambda r:r["arrivalTick"])
        pair=ranked[7:9]
        middle[team]=[r["name"] for r in pair]
        mean=lambda fn: math.fsum(fn(r) for r in pair)/2
        central[team]=dict(names=middle[team],arrivalTicks=mean(lambda r:r["arrivalTick"]),
                           firstRampTicks=mean(lambda r:r["firstRampTick"]),
                           climbTicks=mean(lambda r:r["climb"]["ticks"]),metres=mean(lambda r:r["metresToDeck"]),
                           turns15=mean(lambda r:r["total"]["turns15"]),slowTicks=mean(lambda r:r["total"]["slowTicks"]),
                           targetChanges=mean(lambda r:r["total"]["targetChanges"]),
                           consecutiveTargets04m=mean(lambda r:r["steeringTargetSpacingMetres"].get("0.4",0)),
                           consecutiveTargets08m=mean(lambda r:r["steeringTargetSpacingMetres"].get("0.8",0)),
                           reducedInputTicks=mean(lambda r:r["total"]["reducedInputTicks"]),
                           **{k:mean(lambda r:r["total"]["budget"][k]) for k in BUDGET})
    check(middle=={"cyan":["c6-B","c4-A"],"amber":["a4-B","a6-A"]},"median ranking changed")
    c,a=central.values()
    delta={k:c[k]-a[k] for k in c if k!="names"}
    check(abs(sum(delta[k] for k in BUDGET)-delta["arrivalTicks"]/60)<1e-10,"tick budget identity")
    # Fixed 5 m horizontal distance intervals compare the same progress along each recorded route.
    bands=[]
    for lo in range(0,45,5):
        records={}
        for team,names in middle.items():
            group=[r for n in names for r in rows[n][1:] if lo<=r["metres"]<lo+5]
            records[team]=dict(ticks=len(group)/2,throttleS=math.fsum(r["throttleS"] for r in group)/2,
                               steeringS=math.fsum(r["steeringS"] for r in group)/2)
        bands.append(dict(fromMetres=lo,toMetres=lo+5,**records))
    # Geographical cells use a fixed world origin, independent of each team's
    # spawn. Count end positions of movement intervals, matching the chart.
    tiles={}
    for team,names in middle.items():
        for name in names:
            for r in rows[name][1:]:
                key=(5*math.floor(r["x"]/5),5*math.floor(r["z"]/5))
                sides=tiles.setdefault(key,{"cyan":Counter(),"amber":Counter()})
                sides[team].update({"ticks":.5, "targetChanges":r["targetChanged"]*.5,
                                    "reducedInputTicks":.5*(math.hypot(r["forward"],r["strafe"])<1-1e-10),
                                    "throttleS":r["throttleS"]*.5})
    spatial=[dict(minX=x,minZ=z,**sides,deltaThrottleS=sides["cyan"]["throttleS"]-sides["amber"]["throttleS"])
             for (x,z),sides in sorted(tiles.items())]
    return dict(centralWalks=central,cyanMinusAmber=delta,elapsedGapSeconds=delta["arrivalTicks"]/60,
                approachGapSeconds=delta["firstRampTicks"]/60,climbGapSeconds=delta["climbTicks"]/60,
                pathBands=bands, mapTileSizeMetres=5, mapTiles=spatial)


def inspect_contacts(openings,focus,rows):
    matrix=openings["race"]["legs"]
    pairs=openings["contacts"]
    check(len(pairs)==128,"128 paired contacts")
    for p in pairs:
        official=next(z for z in matrix if z["cyanMark"]==p["cyanMark"])
        check(p["first"]==official["contactTicksByStartingSeat"][p["cyan"]-1][p["amber"]-1],
              "contact does not match signed race")
        for team,k in (("cyan","c"),("amber","a")):
            key=f"{k}{p[team]}-{p[team+'Mark']}"
            check(len(rows[key])-1==p[team+"DeckTick"],"paired path changed")
        for windows in (p["cyanToAmber"],p["amberToCyan"]):
            check(all(0<=lo<=hi<=p["throughTick"] for lo,hi in windows)
                  and all(a[1]+1<b[0] for a,b in zip(windows,windows[1:])),"window order/limits")
    case=[]
    for record in focus["assignments"]:
        samples=record["samples"]
        check(len(samples)==61 and record["first"]==14,"two-seat first shot window")
        for t,r in enumerate(samples):
            for team,stem in (("cyan","c2"),("amber","a6")):
                native=r[team]
                z=rows[f"{stem}-{record[team+'Mark']}"][t]
                check(native["x"]==z["x"] and native["y"]==z["y"] and native["z"]==z["z"]
                      and native["yaw"]==z["yawRad"],"contact pose vs true arrival walk")
            for direction in ("cyanToAmber","amberToCyan"):
                native=r[direction]
                check(native["torsoSight"]==(native["centreHit"] is None)
                      and native["pulseReaches"]==(native["pulseHit"] is None),"authoritative contact")
        for d in ("cyanToAmber","amberToCyan"):
            check(not samples[13][d]["pulseReaches"] and samples[14][d]["pulseReaches"] and samples[14][d]["torsoSight"],
                  "one-tick contact transition")
        alone={who:next((s["tick"] for s in samples if s[who]["cyanToAmber"] or s[who]["amberToCyan"]),None)
               for who in ("cyanMovesAlone","amberMovesAlone")}
        case.append(dict(cyanMark=record["cyanMark"],amberMark=record["amberMark"],first=record["first"],
                         cyanToAmber=record["cyanWindows"],amberToCyan=record["amberWindows"],
                         firstTicksWithOtherHeldThrough60=alone,
                         tick13ClearanceZmm=1000*samples[13]["clearanceZAtWestFaceM"],
                         tick14ClearanceZmm=1000*samples[14]["clearanceZAtWestFaceM"]))
    return dict(trials=len(pairs), withContact=sum(p["first"] is not None for p in pairs),
                firstTickDistribution=dict(Counter(p["first"] for p in pairs)),
                medianFirstContactTick=median(p["first"] for p in pairs if p["first"] is not None),
                directionWindows={"cyanToAmber":sum(len(p["cyanToAmber"]) for p in pairs),
                                  "amberToCyan":sum(len(p["amberToCyan"]) for p in pairs)},
                cyan2Amber6=case)


def certify(pub,out,phase,label):
    files=out/"sealed"
    get=lambda suffix: read(files/f"{phase}-tideglass-{suffix}")
    chart,openings,focus,physical=map(get,["tracks.json.gz","openings.json","contact.json","returns.json"])
    check(chart["release"]==label and chart["serverSha256"]==hashlib.sha256((pub/"PrismYard.Server.dll").read_bytes()).hexdigest(),
          "publication DLL")
    check(chart["mapRevision"]==openings["mapRevision"]==focus["mapRevision"]==physical["revision"],"edition")
    signed=read(ARCHIVE/"eastwind/exposed-approaches-races.json")["candidate"]["sectors"][0]
    check(all(signed[k]==openings["race"][k] for k in ("name","summary","sides","legs")),"Eastwind race archive")
    old=read(ARCHIVE/"reed/tideglass-return.json")
    sections=("views","protections","contacts","doorReturns","trips","bots")
    check(all(physical[k]==old[k] for k in sections),"Reed visits and patrol archive")
    walks,rows,sample_count=routes(chart,read(out/f"{phase}-xyz.json"),signed)
    timing=attribution(walks,rows)
    exposure=inspect_contacts(openings,focus,rows)
    summary=dict(release=label,world=chart["world"],mapRevision=chart["mapRevision"],serverSha256=chart["serverSha256"],
                 geometrySha256=chart["geometrySha256"],chart=f"{phase}-tideglass-tracks.json.gz",tickRate=60,
                 routeCount=len(walks),samples=sample_count,walkSpeedMps=chart["walkSpeed"],
                 arrivalFirsts=signed["summary"],timing=timing,exposure=exposure,walks=walks,
                 physical={k:len(physical[k]) for k in sections},patrolLegs={v["team"]:len(v["turns"]) for v in physical["bots"]},
                 equalities={"coordinatesInputsBudgets":digest(chart["paths"]),"contacts":digest(openings["contacts"]),
                             "focusedGeometry":digest(focus["assignments"]),
                             "returns":digest({k:physical[k] for k in sections})},
                 scope="Standing deterministic movement and centre-aim opportunity. Windows include both entrants' movement through the later arrival. The pair has no bystanders, live firing, human reaction or network delay.")
    write(files/f"{phase}-tideglass.json",summary)
    if phase=="after":
        before=read(files/"before-tideglass.json")
        check(before["equalities"]==summary["equalities"],"different native release behavior")
        write(files/"comparison.json",dict(publications=[{k:v[k] for k in ("release","world","mapRevision","serverSha256","geometrySha256")}
            for v in (before,summary)],**{k:summary[k] for k in (
                "samples","tickRate","routeCount","arrivalFirsts","timing","exposure","physical","patrolLegs","equalities","scope")}))
    print("PASS",label,sample_count,"positions;",timing["elapsedGapSeconds"],"s median gap;",exposure["trials"],"contact windows trials")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=("before","after"))
    parser.add_argument("publication",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("name")
    parser.add_argument("--seal-existing",action="store_true")
    args=parser.parse_args()
    pub,out=args.publication.resolve(),args.output.resolve()
    phase=args.phase
    out.mkdir(parents=True,exist_ok=True)
    if not args.seal_existing:
        binary=out/f"bin-{phase}"
        subprocess.run(["dotnet","build",str(HERE/"Tideglass.csproj"),"-c","Release","--artifacts-path",
                        str(out/f"compiler-{phase}"),"-o",str(binary),f"-p:GameDir={pub}","-v:q"],check=True)
        subprocess.run(["dotnet",str(binary/"BotNavigationChecks.dll"),str(pub),str(out/"sealed"/phase),args.name],check=True)
    certify(pub,out,phase,args.name)


if __name__=="__main__":
    main()
