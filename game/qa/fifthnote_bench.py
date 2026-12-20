"""Check visual occlusion at the rehearsal bench in both directions."""
import argparse
import gzip
import json
from math import atan2, pi
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import save
from frontline_render_check import OPEN
from prismline_art import FRAME, LOAD

PROOF = Path(__file__).resolve().parents[1] / "verification/arda-worlds/fifthnote"


def capture(browser, url, folder, expected, contacts):
    page = browser.new_page()
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), "rio-de-janeiro")
    assert revision == expected
    folder.mkdir(exist_ok=True, parents=True)
    masks = {}
    for mode in ("webgl", "canvas"):
        for contact in contacts:
            for clear in (False, True):
                a, b = contact["start"], contact["end"]
                if clear:
                    b = dict(x=a["x"], z=1.03 if contact["reverse"] else 4.45)
                for pos in (a, b):
                    assert page.evaluate("""p=>!view.layout.blocks.some(b=>
                      Math.abs(b.x-p.x)<b.w/2+.45 && Math.abs(b.z-p.z)<b.d/2+.45)""", pos)
                yaw = atan2(b["x"] - a["x"], b["z"] - a["z"])
                team = contact["team"]
                low = contact["crouch"]
                eye = dict(id="observer", team=team, **a, y=0, yaw=yaw, crouching=low)
                actor = dict(id="peer", team="amber" if team == "cyan" else "cyan", **b,
                             y=0, yaw=yaw+pi, crouching=low, grounded=True, isMoving=False,
                             modelId="fitter", activeSlot=19, spawnSequence=1, walkAmount=0, walkPhase=0)
                q = dict(camera=eye, actors=[actor], active=False, timeMs=4500)
                frame = page.evaluate(FRAME, dict(q=q, gpu=mode == "webgl"))
                face = "rehearsal" if contact["reverse"] else "maker"
                name = "-".join([mode, face, team, "low" if low else "high", "same" if clear else "across"])
                rec = masks[name] = dict(camera=a, target=b, changed=len(frame["support"]),
                                         strong=len(frame["salient"]), clearControl=clear)
                if team == "cyan" and not clear:
                    save(folder, name, frame["pixels"], rec)
                assert (rec["strong"] > 0 if clear else rec["changed"] == 0), (name, rec)
    page.close()
    return masks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    routes = json.loads((PROOF / "routes/results.json").read_bytes())
    workshop = json.loads(gzip.decompress((PROOF / "routes/workshop.json.gz").read_bytes()))
    contacts = [w for w in workshop["sight"] if w["key"] == "bench cross"]
    assert len(contacts) == 8 and {c["team"] for c in contacts} == {"cyan", "amber"}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        report = {name: capture(browser, getattr(args, name), args.out / name,
                                build["revision"], contacts)
                  for name, build in zip(("before", "after"), routes["builds"], strict=True)}
    for key in report["before"]:
        print(key, *(report[s][key]["changed"] for s in ("before", "after")))
    (args.out / "occlusion.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
