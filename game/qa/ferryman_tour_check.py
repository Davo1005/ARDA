"""Carry two water flasks to the float in Explore, including both retries and reduced motion."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "pump": ("Half gate", -1.221, -16.082, "far bank", "seal"),
    "cord": ("Sealed flasks", -1.5, -19.25, "pale cord", "rope"),
    "wheel": ("Sluice wheel", 20.047, -10.208, "brass pointer", "gauge"),
    "clamp": ("Gate fault", 18.445, -4.274, "AI gripper", "cut"),
    "jam": ("Gate fault", 18.445, -4.274, "seized", "snag"),
    "gate": ("Half-raised gate", 3, -37, "crew’s mark", "gate"),
    "blocked": ("Closed gate", 3, -37, "mint stripes", "snag"),
    "ready": ("Water carriers", 3, -37, "ready to go", "load"),
    "sail": ("Water carriers", 3, -37, "two wakes", "tow"),
    "safe": ("Water carriers", 3, -37, "Three gold", "safe"),
}


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=tideglass-works", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-ferry")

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
        assert camera["crouch"] == (zoom and step in ("pump", "cord", "clamp", "jam"))
        height = 4.55 if step == "gate" else 1.21 if x == 3 else 0
        assert abs(camera["y"] - (height if zoom else 0)) < 1e-5
        expect(badge).to_have_attribute("data-stage", stage)
        expect(badge).to_be_in_viewport()
        for badge_id in ("haul", "repair", "signal", "kiln"):
            expect(page.locator("#inspect-" + badge_id)).to_be_hidden()
        carrying = stage in ("load", "tow", "safe")
        assert badge.locator(".ferry-pair").is_visible() == carrying
        page.wait_for_function("flag=>Number.isFinite(window.progress)===flag", arg=carrying)
        if stage in ("load", "safe"):
            assert page.evaluate("progress") == (1 if stage == "safe" else 0)
        if step in ("wheel", "clamp", "gate", "ready", "sail", "safe"):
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
        if zoom and step in ("pump", "wheel"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"ferryman-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Send water")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.visit =", "window.progress=p.flaskTravel; window.visit ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "tideglass-works", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='tideglass-works' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    def start():
        choose("Send water", "pump")
        choose("Find loop", "cord")
        choose("Read gauge", "wheel")

    start()
    choose("Check loop", "cord", secondary=True)
    choose("Read gauge", "wheel")
    choose("Track rope", "clamp")
    choose("Drive arm", "jam", secondary=True)
    choose("Try again", "clamp")
    choose("Tow line", "gate")
    choose("Mint bars", "blocked", secondary=True)
    choose("Both gates", "gate")
    choose("Three drops", "ready")
    choose("Both gates", "gate", secondary=True)
    choose("Three drops", "ready")
    choose("Send pair", "sail")
    page.wait_for_function("progress > 0 && progress < 1")
    page.wait_for_function("progress === 1")
    choose("Check seals", "safe")
    choose("Replay", "ready")
    choose("Send pair", "sail")
    choose("Rewind", "ready", secondary=True)
    restore(origin)
    page.wait_for_function("!Number.isFinite(window.progress)")
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    start()
    press("inspect-magnify")
    choose("Track rope", "clamp", zoom=False)
    choose("Tow line", "gate", zoom=False)
    choose("Three drops", "ready", zoom=False)
    choose("Send pair", "sail", zoom=False)
    assert page.evaluate("progress") == 1
    choose("Check seals", "safe", zoom=False)
    choose("New run", "pump", secondary=True, zoom=False)
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Tideglass Works · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Send water")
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
    (args.output/"ferryman.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Float arrival, retries, motion preference, manual zoom and return passed on keyboard and touch.")
