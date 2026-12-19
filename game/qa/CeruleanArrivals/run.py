"""Replay both Cerulean Lift first-sight lanes and the four Amber 3 interceptions."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "ArrivalReplay"))
sys.path.insert(0, str(HERE.parent))
from receipts import Study, base, run_suite, verify_focus
from DyerArrivals.run import edge, entry_distance


def windows(case):
    if case["pair"] == "c8-a3":
        return [[27,27],[34,764]]
    return [[28,28],[36,837 if case["cyanMark"]=="A" else 751]]


def prepare(focus):
    if "pairScreens" in focus:
        return False
    screens={}
    for case in focus["assignments"]:
        frames=case["samples"]
        first=case["first"]
        opening=frames[first-1]["cyanToAmber"]["centreHit"]["faces"][0]["block"]
        post=frames[first+1]["cyanToAmber"]["centreHit"]["faces"][0]["block"]
        case["openingScreen"]=screens[case["pair"]]=dict(wall=opening,post=post)
        cyan,amber=case["pair"].split("-")
        for f in frames:
            for record,c,a in [(f,f["cyan"],f["amber"]),(f["cyanMovesAlone"],f["cyan"],focus["rosterAtSpawn"][amber]),
                               (f["amberMovesAlone"],focus["rosterAtSpawn"][cyan],f["amber"])]:
                record.pop("clearanceEastM")
                record["clearanceM"]=edge(c,a,opening,"east")
                record["postWestM"]=edge(c,a,post,"west")
                record["postEastM"]=edge(c,a,post,"east")
    focus["pairScreens"]=screens
    focus["focusScreen"]=dict(byPair=screens,clearance="Positive means the ray clears that edge across the full depth.")
    return True


def sight(opening, focus, poses):
    base.check(len(focus["assignments"])==4 and {(a["pair"],a["cyanMark"]) for a in focus["assignments"]}==
               {(p,m) for p in ("c8-a3","c8-a6") for m in ("A","B")},"both pairs and marks")

    def describe(case):
        frames=case["samples"]
        periods=windows(case)
        first,reopen=periods[0][0],periods[1][0]
        wall=case["openingScreen"]["wall"]
        post=case["openingScreen"]["post"]
        base.check(case["cyanWindows"]==case["amberWindows"]==periods,"signed reciprocal sight")
        base.check((wall["x"],wall["z"],post["x"],post["z"])==(6,-17.225,6.55,-20.1),"signed corner and post")
        for tick,block in ((first-1,wall),(first+1,post),(reopen-1,post)):
            f=frames[tick]
            for direction,source,target in (("cyanToAmber","cyan","amber"),("amberToCyan","amber","cyan")):
                expected=entry_distance(f[source],f[target],block)
                for ray in ("centreHit","pulseHit"):
                    hit=f[direction][ray]
                    base.check(any(v["block"]==block for v in hit["faces"]) and abs(hit["distance"]-expected)<1e-7,
                               "native ray and independent box intersection")
        base.check(frames[first-1]["clearanceM"]<0<frames[first]["clearanceM"] and
                   frames[first]["postWestM"]>0>frames[first+1]["postWestM"] and
                   frames[reopen-1]["postEastM"]<0<frames[reopen]["postEastM"],"three signed edge crossings")
        changed={id for f in frames for id,v in f["omittedSeats"].items()
                 if any(v[k]!=f["occupied"][k] for k in ("cyanRecipient","amberRecipient"))}
        base.check(changed==({"a3"} if case["pair"]=="c8-a6" else set()),"single seat removals")
        ticks={0,first-1,first,first+1,reopen-1,reopen,60}
        if changed:
            ticks.update((37,38,39,40))
            for t in range(36,40):
                f=frames[t]
                ally=next(b for b in f["amberAimBodies"] if b["body"]=="a3")
                base.check(ally["sameTeam"] and ally["intersects"] and ally["entryM"]==0 and not ally["reachableEnemy"]
                           and f["occupied"]["amberRecipient"]==f["omittedSeats"]["a3"]["amberRecipient"]=="c8",
                           "reverse aim begins inside ally disk but reaches C8")
        return dict(openingScreen=case["openingScreen"],removalsChangingRecipient=sorted(changed),selectedTicks=[
            dict(tick=t,wallEastMm=1000*frames[t]["clearanceM"],postWestMm=1000*frames[t]["postWestM"],
                 postEastMm=1000*frames[t]["postEastM"],cyanAimBodies=frames[t]["cyanAimBodies"],amberAimBodies=frames[t]["amberAimBodies"]) for t in sorted(ticks)])

    def recipient(case,tick,aim,mode,omitted):
        if not any(start<=tick<=end for start,end in windows(case)):
            return None
        if aim=="a6" and tick in (28,36,37,38) and mode!="duel" and omitted!="a3":
            return "a3"
        return aim

    result=verify_focus(opening,focus,poses,recipient,describe)
    nearby=[r for r in opening["contacts"] if (r["cyan"],r["amber"])==(8,8)]
    base.check(len(nearby)==2 and all(r["first"]==29 and r["cyanToAmber"]==r["amberToCyan"]==[[29,29],[37,827 if r["cyanMark"]=="A" else 828]] for r in nearby),"C8/A8 context")
    result["nearbyPair"]=dict(pair="c8-a8",first=29,reopens=37,scope="Independent moving pair; sight only.")
    return result


def verify_interception(phase, output):
    folder=output/"sealed"
    control=base.read(folder/f"{phase}-cerulean-interception.json")
    focus=base.read(folder/f"{phase}-cerulean-contact.json")
    parked=control["parked"]
    base.check(control["mapRevision"]==focus["mapRevision"] and parked["id"]=="a3" and
               all(parked[k]==focus["rosterAtSpawn"]["a3"][k] for k in parked if k!="spawnSequence"),
               "same parked Amber 3 pose and equipment")
    for case in control["cases"]:
        source=next(a for a in focus["assignments"] if a["pair"]=="c8-a6" and a["cyanMark"]==case["cyanMark"])
        base.check(len(case["samples"])==61,"parked target trial length")
        for f,r in zip(case["samples"],source["samples"]):
            base.check(all(f[k][axis]==r[k][axis] for k in ("cyan","amber") for axis in ("x","y","z","yaw")), "replayed poses")
            direct=f["aimedAtParkedA3"]
            tick=f["tick"]
            base.check(direct["torsoSight"]==direct["pulseReaches"]==(tick==27 or tick>=35), "direct shot to parked A3")
            if tick==28:
                base.check(any(b["index"]==78 for b in direct["centreHit"]["faces"]), "post intercepts direct aim at parked A3")
            chord=f["aimedAtA6"]
            seen=next((b for b in r["cyanAimBodies"] if b["body"]=="a3"), None)
            base.check(seen==chord if chord["intersects"] else seen is None,"actual off-centre disk")
        margins=[]
        for t in (38,39):
            bodies={b["body"]:b for b in source["samples"][t]["cyanAimBodies"]}
            base.check(bodies["a3"]["reachableEnemy"] and bodies["a6"]["reachableEnemy"],"both bodies remain available")
            margins.append(bodies["a3"]["centreAlongM"]-bodies["a6"]["centreAlongM"])
        base.check(margins[0]<0<margins[1],"recipient changes because the aimed runner passes the parked player")
    if phase=="after":
        before=base.read(folder/"before-cerulean-interception.json")
        base.check(before["cases"]==control["cases"] and before["parked"]==control["parked"],"parked A3 control changed")
        path=folder/"comparison.json"
        result=base.read(path)
        result["parkedAmber3"]=dict(posesPerMark=61,marks=2,interceptTicks=[28,36,37,38],directSight=[[27,27],[35,60]],samplesSha256=base.digest(control["cases"]))
        base.write(path,result)


if __name__=="__main__":
    study=Study("Cerulean Lift","cerulean","goldleaf/signal-races.json","hoist/cerulean-return.json",("trips","bots"))
    run_suite(HERE/"Cerulean.csproj",study,sight,prepare)
    verify_interception(sys.argv[1],Path(sys.argv[3]))
