from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ArrivalReplay"))
from receipts import Study, base, run_suite, verify_focus


def signed_recipient(case, tick, aim, mode, omitted):
    cyan = case["pair"].split("-")[0]
    start, end = (5, 17) if cyan == "c4" else (6, 11)
    if tick < start or tick > end:
        return None
    if aim == "c7" and mode != "duel" and omitted != "c4":
        return "c4"
    return aim


def describe(case):
    frames = case["samples"]
    moving_c4 = case["pair"] == "c4-a2"
    first, last = (5, 17) if moving_c4 else (6, 11)
    if moving_c4:
        windows = [[5, 17], [255 if case["cyanMark"] == "A" else 253, 531]]
    else:
        windows = [[6, 11], [87, 88], [226, 759]]
    base.check(case["first"] == first and case["cyanWindows"] == case["amberWindows"] == windows,
               "signed reciprocal windows through both deck accesses")

    def corner(tick):
        frame = frames[tick]
        cyan, amber = frame["cyan"], frame["amber"]
        slope = (amber["x"] - cyan["x"]) / (amber["z"] - cyan["z"])
        x_values = [cyan["x"] + (z - cyan["z"]) * slope for z in (-7.875, -7.125)]
        return dict(tick=tick, openingEastClearanceMm=1000*frame["clearanceEastM"],
                    closingWestClearanceMm=1000*(24.6-max(x_values)),
                    cyanOnlyOpeningClearanceMm=1000*frame["cyanMovesAlone"]["clearanceEastM"],
                    amberOnlyOpeningClearanceMm=1000*frame["amberMovesAlone"]["clearanceEastM"],
                    amberAimBodies=[{k:body[k] for k in ("body","signedOffsetM","entryM","blockerM","reachableEnemy")}
                                    for body in frame["amberAimBodies"] if body["body"] in ("c4","c7")])

    for tick, coords in [(first-1, (22,2.25)), (last+1, (26.5,-7.5))]:
        for direction in ("cyanToAmber", "amberToCyan"):
            for ray in ("centreHit", "pulseHit"):
                faces = frames[tick][direction][ray]["faces"]
                base.check(any((face["block"]["x"],face["block"]["z"]) == coords for face in faces),
                           "incorrect blocking face at the sight transition")
    base.check(corner(first-1)["openingEastClearanceMm"] < 0 < corner(first)["openingEastClearanceMm"] and
               corner(last+1)["closingWestClearanceMm"] < 0 < corner(last)["closingWestClearanceMm"],
               "native opening and closing edges")
    changed = {seat for f in frames for seat,result in f["omittedSeats"].items()
               if (result["cyanRecipient"], result["amberRecipient"]) !=
                  (f["occupied"]["cyanRecipient"], f["occupied"]["amberRecipient"])}
    base.check(changed == (set() if moving_c4 else {"c4"}), "changed recipient in a single removal")
    ticks = sorted({0, first-1, first, first+1, last-1, last, last+1, 60})
    return dict(selectedTicks=[corner(t) for t in ticks], removalsChangingRecipient=sorted(changed))


def sight(opening, focus, poses):
    keys = {(case["pair"], case["cyanMark"]) for case in focus["assignments"]}
    base.check(len(focus["assignments"]) == 4 and
               keys == {(p,m) for p in ("c4-a2", "c7-a2") for m in ("A", "B")}, "both pairs and marks")
    return verify_focus(opening, focus, poses, signed_recipient, describe)


if __name__ == "__main__":
    study = Study("Salt Archive", "salt", "splice/sightlines-races.json", "counterfoil/salt-return.json",
                  ("views", "protections", "doorReturns", "trips", "bots"))
    run_suite(HERE / "Salt.csproj", study, sight)
