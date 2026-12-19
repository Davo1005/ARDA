from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ArrivalReplay"))
from receipts import Study, base, run_suite, verify_focus

def describe(case):
    frames = case["samples"]
    windows = [[4,45],[93,103],[319,989]]
    base.check(case["first"] == 4 and case["cyanWindows"] == case["amberWindows"] == windows, "signed focused openings")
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
    return dict(selectedTicks=[corner(t) for t in (0,1,2,3,4,5,44,45,46,47,60)])


def sight(opening, focus, poses):
    base.check(len(focus["assignments"]) == 2, "both marks")
    def recipient(case, t, aim, mode, omitted):
        return aim if 4 <= t <= 45 else None
    return verify_focus(opening, focus, poses, recipient, describe)


if __name__ == "__main__":
    study = Study("Opal Viaduct", "opal", "fourfold/dispatch-races.json", "winch/opal-return.json",
                  ("views", "lanes", "crossings", "vanApproaches", "protections", "doorReturns", "trips", "bots"))
    run_suite(HERE / "Opal.csproj", study, sight)
