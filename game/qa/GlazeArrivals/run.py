"""Check both opening lanes of Glaze Circuit and the Amber 2 interception."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "ArrivalReplay"))
sys.path.insert(0, str(HERE.parent))
from receipts import Study, base, run_suite, verify_focus
from DyerArrivals.run import edge, entry_distance


def windows(case):
    mark_a = case["cyanMark"] == "A"
    if case["pair"] == "c1-a6":
        return [[29,40], [725,918] if mark_a else [709,1022]]
    return [[30,34],[122,175],[791,951 if mark_a else 1012]]


def prepare(focus):
    if "pairScreens" in focus:
        return False
    screens = {}
    for case in focus["assignments"]:
        cyan, amber = case["pair"].split("-")
        first, last = windows(case)[0]
        frames = case["samples"]
        start_block = frames[first-1]["cyanToAmber"]["centreHit"]["faces"][0]["block"]
        end_block = frames[last+1]["cyanToAmber"]["centreHit"]["faces"][0]["block"]
        case["openingScreen"] = screens[case["pair"]] = dict(block=start_block, side="west", closingBlock=end_block, closingSide="east")
        for frame in frames:
            for result, c, a in [(frame,frame["cyan"],frame["amber"]),
                                 (frame["cyanMovesAlone"],frame["cyan"],focus["rosterAtSpawn"][amber]),
                                 (frame["amberMovesAlone"],focus["rosterAtSpawn"][cyan],frame["amber"])]:
                result.pop("clearanceEastM")
                result["clearanceM"] = edge(c,a,start_block,"west")
                result["closingClearanceM"] = edge(c,a,end_block,"east")
    focus["pairScreens"] = screens
    focus["focusScreen"] = dict(byPair=screens,clearance="Positive clears the selected edge at both Z faces.")
    return True


def sight(opening, focus, poses):
    base.check(len(focus["assignments"]) == 4 and {(c["pair"],c["cyanMark"]) for c in focus["assignments"]} ==
               {(p,m) for p in ("c1-a6","c1-a7") for m in ("A","B")}, "both pairs and marks")

    def describe(case):
        frames = case["samples"]
        six = case["pair"] == "c1-a6"
        first,last = windows(case)[0]
        screen=case["openingScreen"]
        start,end=screen["block"],screen["closingBlock"]
        base.check((start["x"],start["z"]) == ((-2.97,.05) if six else (-.4,-4)) and
                   (end["x"],end["z"]) == ((-4.75,-17) if six else (-2.125,-.25)), "signed physical edges")
        base.check(case["cyanWindows"] == case["amberWindows"] == windows(case), "signed reciprocal windows")
        for frame, block in [(frames[first-1], start),(frames[last+1], end)]:
            for direction, source, target in (("cyanToAmber","cyan","amber"),("amberToCyan","amber","cyan")):
                expected = entry_distance(frame[source],frame[target],block)
                for name in ("centreHit","pulseHit"):
                    hit=frame[direction][name]
                    base.check(any(v["block"]==block for v in hit["faces"]) and abs(expected-hit["distance"])<1e-7,
                               "actual ray entry disagrees with measured screen")
        base.check(frames[first-1]["clearanceM"]<0<frames[first]["clearanceM"] and
                   frames[last]["closingClearanceM"]>0>frames[last+1]["closingClearanceM"], "edge crossing")
        changed = {seat for f in frames for seat,s in f["omittedSeats"].items()
                   if any(s[k] != f["occupied"][k] for k in ("cyanRecipient","amberRecipient"))}
        base.check(changed == ({"a2"} if six else set()), "individual removal control")
        def sample(t):
            f=frames[t]
            return dict(tick=t, openingClearanceMm=1000*f["clearanceM"], closingClearanceMm=1000*f["closingClearanceM"],
                        cyanOnlyClearanceMm=1000*f["cyanMovesAlone"]["clearanceM"],
                        amberOnlyClearanceMm=1000*f["amberMovesAlone"]["clearanceM"],
                        cyanAimBodies=[{k:b[k] for k in ("body","centreAlongM","signedOffsetM","reachableEnemy")}
                                       for b in f["cyanAimBodies"]])
        selected = {0, first-1,first,last,last+1,60}
        if six:
            selected.update((17,18,38,39))
        return dict(openingScreen=screen,removalsChangingRecipient=sorted(changed),selectedTicks=[sample(t) for t in sorted(selected)])

    def recipient(case,tick,aim,mode,omitted):
        first,last=windows(case)[0]
        if not first<=tick<=last:
            return None
        if aim=="a6" and tick<=38 and mode!="duel" and omitted!="a2":
            return "a2"
        return aim
    findings=verify_focus(opening,focus,poses,recipient,describe)
    nearby=[v for v in opening["contacts"] if (v["cyan"],v["amber"])==(1,2)]
    base.check(len(nearby)==2 and all(v["first"]==31 and v["cyanToAmber"][0]==v["amberToCyan"][0]==[31,41] for v in nearby),
               "independent C1/A2 opening race")
    findings["nearbyPair"]=dict(pair="c1-a2",first=31,firstWindow=[31,41],
                                scope="Both players walk in this separate pairing. In the focused rooms Amber 2 is parked at spawn.")
    return findings


def verify_interception(phase, output):
    folder=output/"sealed"
    record=base.read(folder/f"{phase}-glaze-interception.json")
    focus=base.read(folder/f"{phase}-glaze-contact.json")
    base.check(record["mapRevision"]==focus["mapRevision"] and record["parked"]["x"]==-2 and record["parked"]["z"]==23, "parked Amber 2")
    for case in record["cases"]:
        original=next(a for a in focus["assignments"] if a["pair"]=="c1-a6" and a["cyanMark"]==case["cyanMark"])
        base.check(len(case["samples"])==61, "parked target samples")
        for f,source in zip(case["samples"],original["samples"]):
            tick=f["tick"]
            base.check(all(f[k][axis]==source[k][axis] for k in ("cyan","amber") for axis in ("x","y","z","yaw")), "replayed actor poses")
            direct=f["aimedAtParkedA2"]
            base.check(direct["torsoSight"] == direct["pulseReaches"] == (37<=tick<=41 or 57<=tick<=60), "parked A2 centre line")
            chord=f["aimedAtA6"]
            base.check(chord["reachableEnemy"] == (29<=tick<=38), "signed A6 aim crossing parked A2")
            if 29<=tick<=31:
                base.check(chord["radiusMinusAbsOffsetM"]>0 and chord["entryM"] is not None and chord["blockerM"] is None and
                           any(q["index"]==55 for q in direct["centreHit"]["faces"]), "A2 chord versus direct screen")
    if phase=="after":
        previous=base.read(folder/"before-glaze-interception.json")
        base.check(previous["cases"]==record["cases"] and previous["parked"]==record["parked"], "parked A2 control changed")
        path=folder/"comparison.json"
        result=base.read(path)
        result["parkedAmber2"]=dict(posesPerMark=61, marks=2, directSight=[[37,41],[57,60]],
                                    reachedByC1AimingAtA6=[[29,38]], samplesSha256=base.digest(record["cases"]))
        base.write(path,result)


if __name__ == "__main__":
    study=Study("Glaze Circuit","glaze","downbeat/sightlines-races.json","seedling/glaze-return.json",("trips","bots","studioTurns"))
    run_suite(HERE/"Glaze.csproj",study,sight,prepare)
    verify_interception(sys.argv[1],Path(sys.argv[3]))
