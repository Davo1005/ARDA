"""Open the kiln vents in Explore and restore the original world on exit."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "jar": ("Mended jar", -24.982, -22.459, "copper stitches", "jar"),
    "rack": ("Drying yard", -24.55, -18.39, "three-feather", "key"),
    "bank": ("Street charger", 16.091, 8.353, "Five blue", "cut"),
    "reel": ("Power diversion", 12.726, 7.922, "matches", "cut"),
    "clamp": ("Street charger", 16.091, 8.353, "steel jaws", "snag"),
    "doors": ("Cold kilns", 16.78, -23, "outer door", "key"),
    "left": ("Short chimney", 16.78, -23, "No feathers", "cold"),
    "right": ("Feather kiln", 16.78, -23, "three feathers", "ready"),
    "lit": ("Feather kiln", 16.78, -23, "glows", "fired"),
    "yard": ("Cold kilns", 16.78, -23, "One warm", "fired"),
    "cold": ("Feather kiln", 16.78, -23, "closed", "ready"),
}


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=gyumri", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-kiln")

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
        assert camera["crouch"] == (zoom and step in ("jar", "rack", "reel"))
        assert abs(camera["y"] - (1.4 if x == 16.78 else 0)) < 1e-5
        expect(badge).to_have_attribute("data-stage", stage)
        expect(badge).to_be_in_viewport()
        for badge_id in ("haul", "repair", "signal"):
            expect(page.locator("#inspect-" + badge_id)).to_be_hidden()
        assert badge.locator(".kiln-flame").is_visible() == (stage == "fired")
        page.wait_for_function("f=>window.kilnActive===f", arg=stage == "fired")
        if step in ("rack", "reel", "doors", "right", "lit", "yard", "cold"):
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
        if zoom and step in ("jar", "bank"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if (zoom or step in ("doors", "yard")) and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"rekindle-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Light a kiln")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.visit =", "window.kilnActive=!!p.kilnFired; window.visit ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "gyumri", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='gyumri' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    def start():
        choose("Light a kiln", "jar")
        choose("Find key", "rack")
        choose("Trace power", "bank")
        choose("Follow reel", "reel")

    start()
    choose("Steel jaws", "clamp", secondary=True)
    choose("Try again", "reel")
    choose("Feather", "doors", zoom=False)
    choose("Left kiln", "left")
    choose("Compare", "doors", zoom=False)
    choose("Right kiln", "right", secondary=True)
    choose("Turn key", "lit")
    choose("See all three", "yard", zoom=False)
    choose("Close vents", "cold")
    choose("Turn key", "lit")
    restore(origin)
    page.wait_for_function("!kilnActive")
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    choose("Light a kiln", "jar")
    choose("Find key", "rack")
    choose("Check jar", "jar", secondary=True)
    choose("Find key", "rack")
    choose("Trace power", "bank")
    press("inspect-magnify")
    choose("Follow reel", "reel", zoom=False)
    choose("Feather", "doors", zoom=False)
    choose("Right kiln", "right", secondary=True, zoom=False)
    choose("Compare", "doors", secondary=True, zoom=False)
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    choose("Right kiln", "right", secondary=True)
    choose("Turn key", "lit")
    choose("Close vents", "cold", secondary=True)
    choose("New firing", "jar", secondary=True)
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Coalclay · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Light a kiln")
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
    (args.output/"rekindle.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Kiln clue, both retries, fire, overview, manual zoom and return passed on keyboard and touch.")
