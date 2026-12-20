"""Check measured distances and the offline five-pair Rimshift gallery."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/rimshift"


def series(routes):
    report = json.loads((ROOT / "views/comparison.json").read_bytes())
    data = [{"tick": int(t)} for t in report["rows"]]
    for side, edition in report["editions"].items():
        path = routes / f"{side}-trace.json.gz"
        raw = gzip.decompress(path.read_bytes()) if path.exists() else path.with_suffix("").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == edition["traceSha256"]
        case = json.loads(raw)
        assert case["server"] == edition["server"] and case["goal"] == edition["goal"]
        goal = case["goal"]
        for row in data:
            tick = row["tick"]
            pose = case["trace"][tick]
            view = report["rows"][str(tick)][side]
            assert pose["isReplayHold"] == view["held"]
            assert all(pose[k] == view["actor"][k] for k in ("x", "y", "z", "yaw"))
            photo = ROOT / f"views/{side}/{tick}.webp"
            assert hashlib.sha256(photo.read_bytes()).hexdigest() == view["sha256"]
            row[side] = round(math.hypot(pose["x"] - goal["x"], pose["z"] - goal["z"]), 5)
    return ("const shots = " + json.dumps(data, separators=(",", ":")) + ";\n").encode()


def verify(screens):
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        for width in (1120, 320):
            page = browser.new_page(viewport=dict(width=width, height=850))
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto((ROOT / "index.html").as_uri())
            if screens:
                screens.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=screens / f"{width}.png", full_page=True)
            for i, tick in enumerate((39, 60, 90, 126, 145)):
                btn = page.locator("nav button").nth(i)
                btn.press("Enter")
                assert btn.get_attribute("aria-pressed") == "true"
                page.evaluate("Promise.all([...document.images].map(im => im.decode()))")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                for side in ("before", "after"):
                    assert page.locator("#" + side).get_attribute("src") == f"views/{side}/{tick}.webp"
            assert page.locator("#afterM").inner_text() == "0,06 մ"
            assert page.locator("#beforeM").inner_text() == "4,51 մ"
            assert not errors, errors
            page.close()
    print("Verified two traces, 10 WebGL photos and offline controls at both widths")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--routes", type=Path, default=ROOT / "routes")
    parser.add_argument("--screens", type=Path)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    path = ROOT / "frames.js"
    data = series(args.routes)
    if args.refresh:
        path.write_bytes(data)
    assert path.read_bytes() == data
    verify(args.screens)
