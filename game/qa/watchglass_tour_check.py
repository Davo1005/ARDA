"""Trace the five Breakwater timers, then restore the visitor's camera and zoom."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE

STOPS = (
    ("Water tug", -3.529, -7.99, "hourglass"),
    ("Transfer hose", -9.1, -5, "stern window"),
    ("Life ring locker", -6.988, -5.662, "lower bulb"),
    ("Tug reserve", -4.274, 6.463, "sideways"),
    ("Battery feed", 5, -10.1, "orange bar"),
)


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(18000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(url.rstrip("/") + "/?world=harbor", wait_until="domcontentloaded")
    story_id = "inspect-story" if page.locator("#inspect-story").count() else "inspect-sand"
    sand = page.locator("#"+story_id)
    front = page.locator("#inspect-frontline")
    clue = page.locator("#inspect-arrival-text")

    def press(selector):
        button = page.locator("#" + selector)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press("Enter")

    def restore():
        press("inspect-frontline")
        expect(sand).to_have_text("Follow the sand")
        expect(front).to_have_text("Visit front line")
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "harbor", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='harbor' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    # A visitor can return from a partial circuit without advancing the standard front line.
    press(story_id)
    expect(clue).to_contain_text("Water tug · ")
    page.wait_for_function("visit.zoom")
    restore()
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")

    photos = []
    for i, (name, x, z, phrase) in enumerate(STOPS):
        expect(sand).to_have_text(name if i else "Follow the sand")
        press(story_id)
        expect(clue).to_contain_text(name + " · ")
        expect(clue).to_contain_text(phrase)
        expect(front).to_have_text("Return to start")
        for control in ("district", "cover", "crew", "machine", "platform", "reverse"):
            expect(page.locator("#inspect-" + control)).to_be_hidden()
        page.wait_for_function("""([x,z,zoom])=>visit.zoom===zoom &&
          Math.hypot(visit.x-x,visit.z-z)<1e-5""", arg=[x, z, i != 1])
        if i == 1:
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
        camera = page.evaluate("visit")
        assert camera["crouch"] == (i in (0, 3))
        assert abs(camera["y"] - (3.13 if i == 4 else 0)) < 1e-5
        if i == 4:
            assert abs(camera["yaw"] + 1.01) < 1e-6
        frame = page.locator("#inspect-view").bounding_box()
        assert frame["height"] >= 64 and frame["x"] + frame["width"] <= width
        file = f"sand-{width}-{i + 1}.jpg"
        page.screenshot(path=output/file, quality=92)
        photos.append(dict(name=name, text=clue.inner_text(), camera=camera, file=file))
        if i == 0:
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom")
    expect(sand).to_be_hidden()
    restore()
    press("inspect-frontline")
    expect(clue).to_contain_text("Breakwater · ")
    expect(sand).to_be_hidden()
    press("inspect-close")
    press("inspect-lobby")
    expect(sand).to_have_text("Follow the sand")
    expect(sand).to_be_enabled()
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, touchEmulation=touch, origin=origin,
                restoredAt=[1, 5], stops=photos, errors=errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        records = [check(browser, args.url, args.output, touch) for touch in (False, True)]
    (args.output/"sand.json").write_text(json.dumps(records, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("All five Watchglass stops and both return controls passed on keyboard and touch.")
