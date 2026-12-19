"""Choose the pilots’ pennant and time the pump on keyboard and touch."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "locker": ("Life ring locker", -6.988, -5.662, "safe passage", "choose"),
    "snare": ("Tug reserve", -4.274, 6.463, "AI charger", "hook"),
    "hoist": ("Transfer hose", -9.1, -5, "Which timer", "fish"),
    "trap": ("Battery feed", 5, -10.1, "siphons", "divert"),
    "pump": ("Water tug", -3.529, -7.99, "falls freely", "ready"),
    "water": ("Transfer hose", -9.1, -5, "filled the tank", "water"),
    "clear": ("Life ring locker", -6.988, -5.662, "Flag stowed", "clear"),
}


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=harbor", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-signal")

    def press(selector):
        control = page.locator("#" + selector)
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press("Enter")

    def choose(label, step, *, secondary=False, zoom=True):
        name, x, z, phrase, stage = STOPS[step]
        expect(other if secondary else first).to_have_text(label)
        press("inspect-story-other" if secondary else "inspect-story")
        expect(clue).to_contain_text(name + " · ")
        expect(clue).to_contain_text(phrase)
        expect(page.locator("#inspect-frontline")).to_have_text("Return to start")
        for control in ("district", "cover", "crew", "machine", "platform", "reverse"):
            expect(page.locator("#inspect-" + control)).to_be_hidden()
        page.wait_for_function("""([x,z,zoom])=>visit.zoom===zoom &&
            Math.hypot(visit.x-x,visit.z-z)<1e-5""", arg=[x, z, zoom])
        camera = page.evaluate("visit")
        assert camera["crouch"] == (zoom and step in ("snare", "pump"))
        height = 3.13 if zoom and step == "trap" else 0
        assert abs(camera["y"] - height) < 1e-5
        expect(badge).to_have_attribute("data-stage", stage)
        expect(badge).to_be_in_viewport()
        for badge_id in ("haul", "repair"):
            expect(page.locator("#inspect-" + badge_id)).to_be_hidden()
        for glyph, states in {
            "hook": ("hook", "divert"), "fish": ("fish", "ready", "water"),
            "water": ("water",), "clear": ("clear",)
        }.items():
            assert badge.locator(".pilot-" + glyph).is_visible() == (stage in states)
        if step in ("locker", "hoist", "trap", "pump", "clear"):
            expect(other).to_be_in_viewport()
            left, right = first.bounding_box(), other.bounding_box()
            assert abs(left["y"] - right["y"]) < 1
            assert right["x"] >= left["x"] + left["width"]
        else:
            expect(other).to_be_hidden()
        rect = page.locator("#inspect-view").bounding_box()
        assert rect["height"] >= 120 and rect["x"] + rect["width"] <= width
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        record = dict(step=step, stage=stage, sceneHeight=rect["height"], text=clue.inner_text(), camera=camera)
        if zoom and step in ("locker", "pump"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"sounding-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Follow the sand")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "harbor", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='harbor' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    def enter():
        expect(first).to_have_text("Follow the sand")
        press("inspect-story")
        expect(clue).to_contain_text("Water tug · ")
        expect(first).to_have_text("Transfer hose")
        expect(badge).to_be_hidden()

    enter()
    choose("Signal tug", "locker", secondary=True)
    press("inspect-magnify")
    choose("Hook", "snare", zoom=False)
    restore(origin)
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    enter()
    for label in ("Transfer hose", "Life ring locker", "Tug reserve", "Battery feed"):
        expect(first).to_have_text(label)
        press("inspect-story")
        expect(clue).to_contain_text(label + " · ")
        expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    choose("Signal tug", "locker", secondary=True)
    choose("Hook", "snare")
    choose("Check locker", "locker")
    choose("Fish", "hoist", secondary=True)
    choose("Tank glass", "trap", secondary=True)
    choose("Check timers", "hoist")
    choose("Tug glass", "pump")
    choose("Check timers", "hoist", secondary=True)
    choose("Tank glass", "trap", secondary=True)
    choose("Tug glass", "pump", secondary=True)
    choose("Raise flag", "water")
    choose("Lower flag", "clear")
    page.emulate_media(reduced_motion="reduce")
    choose("Replay", "locker")
    choose("Fish", "hoist", secondary=True)
    choose("Tug glass", "pump")
    choose("Raise flag", "water")
    choose("Lower flag", "clear")
    press("inspect-story-other")
    expect(clue).to_contain_text("Water tug · ")
    expect(badge).to_be_hidden()
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Breakwater · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Follow the sand")
    expect(other).to_be_hidden()
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, touchEmulation=touch, visits=observations, errors=errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        results = [check(browser, args.url, args.output, touch) for touch in (False, True)]
    (args.output/"sounding.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Two entrances, both errors, retries, flag, return and zoom passed on keyboard and touch.")
