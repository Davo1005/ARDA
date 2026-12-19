"""Compare the two Breakwater opening lanes using the released game rooms and map."""

import argparse
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ArrivalReplay"))
from receipts import Study, base, run_suite, verify_focus
from interception import seal_interception


def clearance(cyan, amber, block, side):
    """Horizontal clearance from a box over the two Z faces, in metres."""
    slope = (amber["x"] - cyan["x"]) / (amber["z"] - cyan["z"])
    extremes = [cyan["x"] + (block["z"] + sign*block["d"]/2 - cyan["z"])*slope
                for sign in (-1, 1)]
    if side == "west":
        return block["x"] - block["w"]/2 - max(extremes)
    return min(extremes) - (block["x"] + block["w"]/2)


def prepare_focus(focus):
    """Annotate each pair with its own native blocking face and matching sign."""
    if "pairScreens" in focus:
        return False
    screens = {}
    for case in focus["assignments"]:
        frames = case["samples"]
        cyan_id, amber_id = case["pair"].split("-")
        side = "west" if cyan_id == "c2" else "east"
        block = frames[4]["cyanToAmber"]["centreHit"]["faces"][0]["block"]
        screens[case["pair"]] = dict(block=block, side=side)
        case["openingScreen"] = screens[case["pair"]]
        for frame in frames:
            variants = [(frame, frame["cyan"], frame["amber"]),
                        (frame["cyanMovesAlone"], frame["cyan"], focus["rosterAtSpawn"][amber_id]),
                        (frame["amberMovesAlone"], focus["rosterAtSpawn"][cyan_id], frame["amber"])]
            for record, cyan, amber in variants:
                del record["clearanceEastM"]
                record["clearanceM"] = clearance(cyan, amber, block, side)
    focus["pairScreens"] = screens
    focus["focusScreen"] = dict(byPair=screens, clearance="Positive clears the nominated side of the solid.")
    return True


def recipient(case, tick, aim, mode, omitted):
    if case["pair"] == "c3-a2":
        return aim if 5 <= tick <= 16 else None
    if not (5 <= tick <= 29 or 33 <= tick <= 60):
        return None
    if aim == "c2" and mode != "duel" and omitted != "c1":
        return "c1"
    return aim


def describe(case):
    frames = case["samples"]
    first_lane = case["pair"] == "c2-a3"
    if first_lane:
        windows = [[5,29], [33, 355 if case["cyanMark"] == "A" else 354]]
        transitions = [4, 5, 29, 30, 32, 33]
        corners = [(4,(2.36,4.6)), (30,(2.36,4.6))]
    else:
        windows = [[5,16], [166, 428 if case["cyanMark"] == "A" else 409]]
        transitions = [4, 5, 16, 17]
        corners = [(4,(3.44,-10.5)), (17,(2.407,-4.168))]
    base.check(case["first"] == 5 and case["cyanWindows"] == case["amberWindows"] == windows,
               "signed reciprocal openings through both deck accesses")
    for tick, coords in corners:
        for direction in ("cyanToAmber", "amberToCyan"):
            for ray in ("centreHit", "pulseHit"):
                faces = frames[tick][direction][ray]["faces"]
                base.check(any((v["block"]["x"],v["block"]["z"]) == coords for v in faces), "wrong closing solid")
    base.check(frames[4]["clearanceM"] < 0 < frames[5]["clearanceM"], "opening edge transition")
    closing = frames[corners[-1][0]]["cyanToAmber"]["centreHit"]["faces"][0]["block"]
    def sample(tick):
        f = frames[tick]
        return dict(tick=tick, openingEdgeClearanceMm=1000*f["clearanceM"],
                    closingWestClearanceMm=1000*clearance(f["cyan"], f["amber"], closing, "west"),
                    cyanOnlyOpeningClearanceMm=1000*f["cyanMovesAlone"]["clearanceM"],
                    amberOnlyOpeningClearanceMm=1000*f["amberMovesAlone"]["clearanceM"],
                    amberAimBodies=[{k:b[k] for k in ("body","signedOffsetM","entryM","blockerM","reachableEnemy")}
                                    for b in f["amberAimBodies"]])
    before, after = (29,30) if first_lane else (16,17)
    base.check(sample(before)["closingWestClearanceMm"] > 0 > sample(after)["closingWestClearanceMm"],
               "signed closing edge")
    changed = {seat for frame in frames for seat, shot in frame["omittedSeats"].items()
               if (shot["cyanRecipient"],shot["amberRecipient"]) !=
                  (frame["occupied"]["cyanRecipient"],frame["occupied"]["amberRecipient"])}
    base.check(changed == ({"c1"} if first_lane else set()), "unexpected individual omission")
    return dict(openingScreen=case["openingScreen"], closingScreen=closing,
                selectedTicks=[sample(t) for t in (0, *transitions, 60)],
                removalsChangingRecipient=sorted(changed))


def sight(opening, focus, poses):
    keys = {(case["pair"], case["cyanMark"]) for case in focus["assignments"]}
    base.check(len(focus["assignments"]) == 4 and
               keys == {(p,m) for p in ("c2-a3","c3-a2") for m in ("A","B")}, "both pairs and marks")
    return verify_focus(opening, focus, poses, recipient, describe)


if __name__ == "__main__":
    study = Study("Breakwater", "breakwater", "watermark/exposed-approaches-races.json",
                  "fenders/breakwater-return.json", ("trips","bots"))
    run_suite(HERE / "Breakwater.csproj", study, sight, prepare_focus)
    # The shared runner already validated the full CLI, including optional flags in any position.
    options = argparse.ArgumentParser(add_help=False)
    options.add_argument("--return-control")
    options.add_argument("--seal-existing", action="store_true")
    supplied, (phase, _, output, release) = options.parse_known_args()
    historic = supplied.seal_existing and release in ("Watermark", "Watchglass")
    seal_interception(Path(output) / "sealed", phase, legacy=historic)
