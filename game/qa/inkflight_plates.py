"""Stand back from the press to fit each sheet and its brass clamp in the 2× field."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from inkflight_views import ART, OPEN, LOAD, WORLD, cameras


def take(browser, url, output):
    output.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={"width":1440,"height":810})
    issues = []
    page.on("pageerror",lambda error:issues.append(str(error)))
    page.goto(url.rstrip("/")+"/health")
    page.evaluate(OPEN)
    version = page.evaluate(LOAD.replace("view.art.skyline","view.art?.skyline"), WORLD)
    page.evaluate("view.canvas.style.cssText='width:1440px;height:810px;display:block'")
    renderer = ART.replace("width!==640","width!==1440").replace("height!==360","height!==810")
    positions = cameras()
    shots = {str(n):dict(positions["proof"+str(n)],z=7.25) for n in range(1,6)}
    shots["river"] = dict(positions["wall"],z=10.55)
    for name, encoded in page.evaluate(renderer,shots).items():
        path = output/(name+".webp")
        with Image.open(BytesIO(base64.b64decode(encoded))) as picture:
            assert picture.size==(1440,810)
            image = picture.convert("RGB")
            image.save(path,lossless=True,method=2)
            with Image.open(path) as check:
                assert image.tobytes()==check.convert("RGB").tobytes()
        shots[name]["sha256"]=sha256(path.read_bytes()).hexdigest()
    page.close()
    assert not issues, issues
    return dict(revision=version,shots=shots)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome",args=["--mute-audio"]) as browser:
        copies={side:take(browser,url,args.out/side) for side,url in
                [("before",args.before),("after",args.after)]}
    for name in copies["before"]["shots"]:
        earlier, later=(dict(s["shots"][name]) for s in copies.values())
        assert earlier.pop("sha256")!=later.pop("sha256") and earlier==later
    (args.out/"plates.json").write_bytes((json.dumps(copies,indent=2)+"\n").encode())
    print("Five proofs and one panorama at matching 1440 × 810 cameras")
