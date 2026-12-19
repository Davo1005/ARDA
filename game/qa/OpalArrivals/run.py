"""Certify Opal Viaduct's routes, reciprocal centre lines, actual recipients, and signed visits."""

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


def sight(opening, focus, poses):
    pairs = opening["contacts"]
    base.check(len(pairs) == 128, "all start pairings on both marks")
    for pair in pairs:
        matrix = next(m for m in opening["race"]["legs"] if m["cyanMark"] == pair["cyanMark"])
        expected = matrix["contactTicksByStartingSeat"][pair["cyan"]-1][pair["amber"]-1]
        base.check(pair["first"] == expected, "archived first contact")
        for direction in ("cyanToAmber", "amberToCyan"):
            windows = pair[direction]
            base.check(all(0 <= a <= b <= pair["throughTick"] for a,b in windows) and
                       all(a[1]+1 < b[0] for a,b in zip(windows, windows[1:])), "invalid contact interval")

    roster = focus["rosterAtSpawn"]
    bystanders = set(roster) - {"c8", "a1"}
    base.check(len(roster) == 16 and len(bystanders) == 14, "occupied game roster")
    counters = {name: Counter() for name in ("duel", "occupied", "singleOmission")}
    windows = [[4,45],[93,103],[319,989]]
    cases = []
    for case in focus["assignments"]:
        frames = case["samples"]
        base.check(len(frames) == 61 and case["first"] == 4 and
                   case["cyanWindows"] == case["amberWindows"] == windows, "signed focused openings")
        for t, frame in enumerate(frames):
            for team, seat in (("cyan","c8"), ("amber","a1")):
                person = frame[team]
                room_pose = frame["occupiedMovers"][seat]
                base.check(room_pose["spawnSequence"] == roster[seat]["spawnSequence"] and
                           all(room_pose[k] == v for k, v in person.items() if k != "spawnSequence"),
                           "occupied walking pose and spawn identity")
                origin = poses[seat+"-"+case[team+"Mark"]][t]
                base.check(person["id"] == seat and all(person[k] == origin[k] for k in ("x","y","z")) and
                           person["yaw"] == origin["yawRad"], "replayed walking pose")
            base.check(set(frame["omittedSeats"]) == bystanders, "individual bystander controls")
            for direction, key, aim, chord_key in (
                ("cyanToAmber", "cyanRecipient", "a1", "cyanAimBodies"),
                ("amberToCyan", "amberRecipient", "c8", "amberAimBodies")):
                ray = frame[direction]
                base.check(ray["torsoSight"] == (ray["centreHit"] is None) and
                           ray["pulseReaches"] == (ray["pulseHit"] is None) == (frame["duel"][key] == aim),
                           "native ray and actual duel recipient")
                for mode, omitted, shot in [("duel", None, frame["duel"]), ("occupied", None, frame["occupied"]),
                        *(("singleOmission", id, result) for id, result in frame["omittedSeats"].items())]:
                    base.check(shot["acceptedShots"] == 2, "unaccepted shot")
                    eligible = [b for b in frame[chord_key] if b["reachableEnemy"] and b["body"] != omitted and
                                (mode != "duel" or b["body"] == aim)]
                    nearest = min(eligible, key=lambda b:b["centreAlongM"])["body"] if eligible else None
                    victim = shot[key]
                    base.check(victim == nearest, "actual victim differs from published targeting order")
                    base.check(victim == (aim if 4 <= t <= 45 else None), "signed occupied and duel recipient")
                    kind = "miss" if victim is None else "intendedHit" if victim == aim else "interception"
                    counters[mode][kind] += 1
                    counters[mode]["accepted"] += 1

        def corner(t):
            f = frames[t]
            c, a = f["cyan"], f["amber"]
            x_at_z = lambda z: c["x"] + (z-c["z"])*(a["x"]-c["x"])/(a["z"]-c["z"])
            return dict(tick=t, openingEastClearanceMm=1000*f["clearanceEastM"],
                        closingWestClearanceMm=1000*(.65-max(x_at_z(-6.4), x_at_z(-5.6))),
                        cyanOnlyOpeningClearanceMm=1000*f["cyanMovesAlone"]["clearanceEastM"],
                        amberOnlyOpeningClearanceMm=1000*f["amberMovesAlone"]["clearanceEastM"])
        for t, coords in [(3,(-.375,-27.625)), (46,(.9,-6))]:
            for d in ("cyanToAmber", "amberToCyan"):
                for hit in ("centreHit", "pulseHit"):
                    faces = frames[t][d][hit]["faces"]
                    base.check(any((b["block"]["x"],b["block"]["z"]) == coords for b in faces), "blocking cabinet")
        base.check(corner(3)["openingEastClearanceMm"] < 0 < corner(4)["openingEastClearanceMm"] and
                   corner(46)["closingWestClearanceMm"] < 0 < corner(45)["closingWestClearanceMm"], "corner transition")
        cases.append(dict(pair=case["pair"], cyanMark=case["cyanMark"], amberMark=case["amberMark"], first=case["first"],
                          cyanToAmber=case["cyanWindows"], amberToCyan=case["amberWindows"],
                          cyanMovesAloneThrough60=ink.held_windows(frames,"cyanMovesAlone"),
                          amberMovesAloneThrough60=ink.held_windows(frames,"amberMovesAlone"),
                          roomReceivers={mode:segments(frames,mode) for mode in ("occupied","duel")},
                          selectedTicks=[corner(t) for t in (0,1,2,3,4,5,44,45,46,47,60)],
                          omittedSeatsChecked=sorted(bystanders),
                          otherRecipients=sorted({p for f in frames for p in f["occupied"]["otherRecipientPoses"]})))
    base.check(len(cases) == 2, "both marks")
    return dict(trials=128,withContact=sum(p["first"] is not None for p in pairs),
                medianFirstTick=median(p["first"] for p in pairs if p["first"] is not None),
                windowCount={k:sum(len(p[k]) for p in pairs) for k in ("cyanToAmber","amberToCyan")},
                focusScreen=focus["focusScreen"],cases=cases,roomShots=counters)

def certify(pub,out,phase,release,return_control):
    sealed=out/"sealed"
    get=lambda suffix:base.read(sealed/f"{phase}-opal-{suffix}")
    chart,opening,focus,physical=map(get,("tracks.json.gz","openings.json","contact.json","returns.json"))
    base.check(chart["release"]==release and chart["mapRevision"]==opening["mapRevision"]==focus["mapRevision"]==physical["revision"],
               "edition")
    base.check(chart["serverSha256"]==hashlib.sha256((pub/"PrismYard.Server.dll").read_bytes()).hexdigest(),"own DLL")
    signed=next(r for r in base.read(base.ARCHIVE/"fourfold/dispatch-races.json")["candidate"]["sectors"] if r["name"]=="Opal Viaduct")
    base.check(all(signed[k]==opening["race"][k] for k in ("summary","legs","sides","name")),"Fourfold opening archive")
    sections=("views","lanes","crossings","vanApproaches","protections","doorReturns","trips","bots")
    historical=base.read(base.ARCHIVE/"winch/opal-return.json")
    base.check(all(physical[k]==historical[k] for k in sections),"Winch signed physical archive")
    if return_control is not None:
        warm=base.read(return_control)
        base.check(all(physical[k]==warm[k] for k in sections),"independent physical control")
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
                equalities=hashes,scope="128 paired standing races. Each focused tick includes fresh native shots in a duel, full room, and all fourteen single-bystander omissions. Bystanders keep their original spawn positions.")
    base.write(sealed/f"{phase}-opal.json",report)
    if phase=="after":
        prior=base.read(sealed/"before-opal.json")
        base.check(prior["equalities"]==hashes,"native release comparison")
        base.write(sealed/"comparison.json",dict(publications=[{k:v[k] for k in ("release","world","mapRevision","serverSha256","geometrySha256")}
            for v in (prior,report)],split={k:v for k,v in split.items() if k!="pairs"},
            **{k:report[k] for k in ("routeCount","samples","arrivalFirsts","timing","exposure","physical","patrolLegs","equalities","scope")}))
    print(f"PASS {release}: {report['samples']} signed positions, 128 pairings, 3904 accepted native shots")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition",choices=("before","after"))
    parser.add_argument("publication",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("name")
    parser.add_argument("--return-control",type=Path,help="Also compare this independently recorded OpalReturn receipt")
    parser.add_argument("--seal-existing",action="store_true")
    args=parser.parse_args()
    pub,out=args.publication.resolve(),args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    phase=args.edition
    if not args.seal_existing:
        binary=out/f"bin-{phase}"
        subprocess.run(["dotnet","build",str(HERE/"Opal.csproj"),"-c","Release","--artifacts-path",
                        str(out/f"compiler-{phase}"),"-o",str(binary),f"-p:GameDir={pub}","-v:q"],check=True)
        subprocess.run(["dotnet",str(binary/"BotNavigationChecks.dll"),str(pub),str(out/"sealed"/phase),args.name],check=True)
    certify(pub,out,phase,args.name,args.return_control)


if __name__=="__main__":
    main()
