"""Measure the first reciprocal firing lines around the Radio lane screen."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "ArrivalReplay"))
sys.path.insert(0, str(HERE.parent))
from receipts import Study, base, run_suite, verify_focus
from DyerArrivals.run import edge, entry_distance


def interval(case):
    return (13, 598) if case["pair"] == "c6-a1" else (14, 436)


def sight(opening, focus, poses):
    block = focus["focusScreen"]["block"]
    base.check((block["x"],block["z"],block["w"],block["d"]) == (-3,-11,3.8,.75), "signed screen")
    base.check(len(focus["assignments"]) == 4 and {(c["pair"],c["cyanMark"]) for c in focus["assignments"]} ==
               {(p,m) for p in ("c2-a1","c6-a1") for m in ("A","B")}, "both pairs and marks")

    def describe(case):
        first, last = interval(case)
        frames = case["samples"]
        base.check(case["cyanWindows"] == case["amberWindows"] == [[first,last]], "reciprocal signed window")
        cyan, amber = case["pair"].split("-")
        for frame in frames:
            for result,c,a in [(frame,frame["cyan"],frame["amber"]),
                               (frame["cyanMovesAlone"],frame["cyan"],focus["rosterAtSpawn"][amber]),
                               (frame["amberMovesAlone"],focus["rosterAtSpawn"][cyan],frame["amber"])]:
                margin = edge(c, a, block, "east")
                base.check(abs(margin-result["clearanceEastM"]) < 1e-10, "independent horizontal margin")
            for key, source, target in (("cyanToAmber","cyan","amber"),("amberToCyan","amber","cyan")):
                first_cyan_only = 12 if cyan == "c6" else 14
                base.check(frame["cyanMovesAlone"][key] == (frame["tick"] >= first_cyan_only)
                           and not frame["amberMovesAlone"][key], "single-mover control")
                ray=frame[key]
                if frame["tick"] < first:
                    expected=entry_distance(frame[source], frame[target], block)
                    for k in ("pulseHit","centreHit"):
                        hit=ray[k]
                        base.check(any(face["block"]==block for face in hit["faces"])
                                   and abs(expected-hit["distance"])<1e-7, "native entry on the screen")
                else:
                    base.check(ray["pulseHit"] is None and ray["centreHit"] is None, "clear pulse and torso")
        base.check(frames[first-1]["clearanceEastM"]<0<frames[first]["clearanceEastM"], "east edge crossing")
        def sample(t):
            f=frames[t]
            return dict(tick=t,clearanceMm=f["clearanceEastM"]*1000,
                        cyanOnlyClearanceMm=f["cyanMovesAlone"]["clearanceEastM"]*1000,
                        amberOnlyClearanceMm=f["amberMovesAlone"]["clearanceEastM"]*1000)
        return dict(openingScreen=block,openingSide="east",removalsChangingRecipient=[],
                    selectedTicks=[sample(t) for t in (0, first-1,first,first+1,60)])

    def recipient(case,tick,aim,mode,omitted):
        first,last=interval(case)
        return aim if first<=tick<=last else None
    return verify_focus(opening,focus,poses,recipient,describe)


if __name__ == "__main__":
    study=Study("Resonance","resonance","quill/signal-races.json","tuner/resonance-return.json",("trips","bots"))
    run_suite(HERE/"Resonance.csproj",study,sight)
