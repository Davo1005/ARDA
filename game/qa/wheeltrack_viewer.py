"""Make and test the offline east-deck comparison from measured C1 movement."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path

PROOF = Path(__file__).resolve().parents[1] / "verification/arda-worlds/wheeltrack"
TARGET = (17.6, -8.0)


def track_data():
    comparison = json.loads((PROOF / "views/comparison.json").read_bytes())
    tracks = {}
    for side, meta in comparison["editions"].items():
        source = gzip.decompress((PROOF / f"routes/{side}-seats.json.gz").read_bytes())
        assert hashlib.sha256(source).hexdigest() == meta["traceSha256"]
        data = json.loads(source)
        assert all(data[k] == meta[k] for k in ("server", "mapRevision"))
        seat, = (t for t in data["trials"] if t["team"] == "cyan" and t["slot"] == 1)
        assert seat["from"] == meta["start"] and seat["at"] == meta["arrival"]
        assert seat["contacts"] == meta["contacts"]
        frames = seat["trace"]
        assert [f["tick"] for f in frames] == list(range(seat["at"] + 1))
        for key, row in comparison["rows"].items():
            pose = frames[int(key)]
            assert all(pose[k] == row[side]["actor"][k] for k in ("x", "y", "z", "yaw"))
            assert all(pose[k] == row[side][k] for k in ("contacts", "cursor"))
            photo = PROOF / f"views/{side}/{key}.webp"
            assert hashlib.sha256(photo.read_bytes()).hexdigest() == row[side]["sha256"]
        distances = [round(math.dist((p["x"], p["z"]), TARGET), 5) for p in [seat["from"], *frames]]
        # The cursor advances before movement. Each trace row captures the resulting pose.
        assert min(distances[:-2]) > 0.075 > max(distances[-2:])
        assert frames[-2]["cursor"] == 16 and frames[-1]["cursor"] == 17
        tracks[side] = distances
    assert len(tracks["before"]) == 110 and len(tracks["after"]) == 97
    return "const track = " + json.dumps(tracks, separators=(",", ":")) + ";\n"


def test_browser(screens):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for width in (1120, 320):
            page = browser.new_page(viewport={"width": width, "height": 830},
                                    reduced_motion="reduce" if width == 320 else "no-preference")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto((PROOF / "index.html").as_uri())
            assert page.locator("#after").get_attribute("src").endswith("/78.webp")
            assert page.locator("#play").is_visible() == (width == 1120)
            if screens:
                screens.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=screens / f"{width}.png", full_page=True)
            buttons = page.locator("nav button")
            for i, tick in enumerate((18, 48, 78, 95)):
                buttons.nth(i).click()
                assert page.locator("#time").input_value() == str(tick + 1)
                assert buttons.nth(i).get_attribute("aria-pressed") == "true"
                page.evaluate("Promise.all([...document.images].map(im => im.decode()))")
                assert page.evaluate("[...document.images].every(im => im.naturalWidth === 640)")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                for side in ("before", "after"):
                    assert page.locator("#" + side).get_attribute("src") == f"views/{side}/{tick}.webp"
            page.locator("#time").press("Home")
            assert page.locator("#clock").inner_text() == "0,00 վ"
            if width == 1120:
                page.locator("#play").click()
                page.wait_for_function("document.getElementById('time').valueAsNumber > 0")
                page.locator("#play").click()
                page.locator("#time").press("End")
            else:
                page.locator("#time").press("End")
            assert page.locator("#clock").inner_text() == "1,82 վ"
            assert page.locator("#afterM").inner_text() == "0,05 մ"
            assert not errors, errors
            page.close()
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--screens", type=Path)
    args = parser.parse_args()
    data = track_data().encode()
    path = PROOF / "track.js"
    if args.refresh:
        path.write_bytes(data)
    assert path.read_bytes() == data
    test_browser(args.screens)
    print("C1 traces, 8 photos, desktop and narrow offline controls verified.")
