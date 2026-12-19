"""Replay Dyer's Cut approach races and resolve the screen and sloping terrace at player height."""
import json
from math import hypot
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "ArrivalReplay"))
from receipts import Study, base, run_suite, verify_focus


def edge(cyan, amber, block, side):
    slope = (amber["x"] - cyan["x"]) / (amber["z"] - cyan["z"])
    xs = [cyan["x"] + (block["z"] + sign * block["d"]/2 - cyan["z"]) * slope for sign in (-1, 1)]
    if side == "east":
        return min(xs) - (block["x"] + block["w"]/2)
    return (block["x"] - block["w"]/2) - max(xs)


def entry_distance(source, target, block):
    """Distance to the first edge of the horizontal slice, in the shooting direction."""
    enter, leave = 0.0, 1.0
    for axis, size in (("x","w"), ("z","d")):
        origin = source[axis]
        delta = target[axis] - origin
        low, high = block[axis] - block[size]/2, block[axis] + block[size]/2
        if abs(delta) < 1e-12:
            base.check(low <= origin <= high, "ray beside the tested slice")
            continue
        a, b = sorted(((low-origin)/delta, (high-origin)/delta))
        enter, leave = max(enter, a), min(leave, b)
    base.check(enter <= leave, "ray misses tested slice")
    return enter * hypot(target["x"]-source["x"], target["z"]-source["z"])


def terrace_slice(surfaces, height):
    spans = []
    widths = set()
    for panel in surfaces:
        if not panel.get("blocksPulse"):
            continue
        base.check(panel["axis"] == "z", "terrace slope follows Z")
        widths.add((panel["x"], panel["width"]))
        floor, roof = panel["startY"], panel["endY"]
        low, high = panel["z"] - panel["depth"]/2, panel["z"] + panel["depth"]/2
        if floor < height <= roof:
            low += panel["depth"] * (height - floor) / (roof - floor)
        elif roof < height <= floor:
            high = low + panel["depth"] * (height - floor) / (roof - floor)
        else:
            base.check(min(floor, roof) >= height, "terrace cross-section")
        spans.append((low, high))
    spans.sort()
    base.check(len(spans) == 3 and all(abs(l[1]-r[0]) < 1e-10 for l,r in zip(spans,spans[1:])), "continuous terrace")
    first, last = spans[0][0], spans[-1][1]
    base.check(len(widths) == 1, "aligned terrace edges")
    x, width = widths.pop()
    return dict(x=x, z=(first+last)/2, w=width, d=last-first, eyeY=height)


def prepare(focus, surfaces):
    if "pairScreens" in focus:
        return False
    screens = {}
    for case in focus["assignments"]:
        frames = case["samples"]
        c, a = case["pair"].split("-")
        pen = frames[0]["cyanToAmber"]["centreHit"]
        initial = pen["faces"][0]["block"]
        if c == "c6":
            block, side, label = initial, "east", "cover east edge"
        else:
            block, side, label = terrace_slice(surfaces, pen["y"]), "west", "terrace at torso height"
        case["openingScreen"] = screens[case["pair"]] = dict(block=block, side=side, label=label, firstCover=initial)
        for f in frames:
            for variant, cyan, amber in [(f,f["cyan"],f["amber"]), (f["cyanMovesAlone"],f["cyan"],focus["rosterAtSpawn"][a]),
                                         (f["amberMovesAlone"],focus["rosterAtSpawn"][c],f["amber"])]:
                base.check(cyan["y"] == amber["y"] == 0, "level ray for the terrace slice")
                variant.pop("clearanceEastM")
                variant["clearanceM"] = edge(cyan, amber, block, side)
            f["firstCoverClearanceM"] = edge(f["cyan"], f["amber"], initial, side)
    focus["pairScreens"] = screens
    focus["focusScreen"] = dict(byPair=screens, clearance="Positive when the line clears the selected horizontal edge at standing torso height.")
    return True


def windows(case):
    if case["pair"] == "c6-a6":
        return [[11,34],[456,763]]
    return ([[23,36],[389,473],[824,1089]] if case["cyanMark"]=="A" else [[47,118],[408,510],[823,982]])


def describe(case):
    frames = case["samples"]
    first, last = windows(case)[0]
    base.check(case["cyanWindows"] == case["amberWindows"] == windows(case), "signed reciprocal sight windows")
    base.check(frames[first-1]["clearanceM"] < 0 < frames[first]["clearanceM"], "opening at the physical edge")
    blocked = frames[first-1]
    for key, source, target in (("cyanToAmber","cyan","amber"), ("amberToCyan","amber","cyan")):
        measured = entry_distance(blocked[source], blocked[target], case["openingScreen"]["block"])
        for ray in ("centreHit","pulseHit"):
            base.check(abs(measured - blocked[key][ray]["distance"]) < 1e-7, "native first blocker and computed edge disagree")
    ticks = {0, first-1, first, min(last,60), min(last+1,60), 60}
    if case["pair"] == "c5-a5":
        cover_tick = 19 if case["cyanMark"] == "A" else 44
        ticks.update((cover_tick-1, cover_tick))
        base.check(frames[cover_tick-1]["firstCoverClearanceM"] < 0 < frames[cover_tick]["firstCoverClearanceM"], "near cover before terrace")
        for key in ("cyanToAmber","amberToCyan"):
            for ray in ("centreHit","pulseHit"):
                hit = frames[first-1][key][ray]
                base.check(hit and not hit["faces"] and abs(hit["y"]-1.21)<1e-10, "native sloped terrace trace")
        if last < 60:
            for key in ("cyanToAmber","amberToCyan"):
                base.check(any(v["block"]["x"]==0.2 and v["block"]["z"]==-6 for v in frames[last+1][key]["centreHit"]["faces"]), "building closes at tick 37")
    else:
        base.check(frames[34]["clearanceM"]>0>frames[35]["clearanceM"], "same cover closes the line")
    return dict(openingScreen=case["openingScreen"], removalsChangingRecipient=[], selectedTicks=[
        dict(tick=t, clearanceMm=1000*frames[t]["clearanceM"], firstCoverClearanceMm=1000*frames[t]["firstCoverClearanceM"],
             cyanOnlyClearanceMm=1000*frames[t]["cyanMovesAlone"]["clearanceM"],
             amberOnlyClearanceMm=1000*frames[t]["amberMovesAlone"]["clearanceM"]) for t in sorted(ticks)])


def sight(opening, focus, poses):
    base.check({(c["pair"],c["cyanMark"]) for c in focus["assignments"]} ==
               {(p,m) for p in ("c6-a6","c5-a5") for m in ("A","B")}, "both pairs and marks")
    def recipient(case, tick, aim, mode, omitted):
        return aim if any(start <= tick <= end for start,end in windows(case)) else None
    return verify_focus(opening, focus, poses, recipient, describe)


if __name__ == "__main__":
    study = Study("Dyer\u2019s Cut", "dyer", "watchglass/canopy-races.json", "indigo/dyer-return.json",
                  ("protections","doorReturns","trips","bots"))
    def prepare_focus(focus):
        path = Path(sys.argv[2]) / "wwwroot/assets/maps/marrakesh.json"
        return prepare(focus, json.loads(path.read_bytes())["walkSurfaces"])
    run_suite(HERE / "Dyer.csproj", study, sight, prepare_focus)
