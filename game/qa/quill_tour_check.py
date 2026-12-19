"""Solve the Dyer's Cut forgery in Explore with a keyboard and emulated touch."""
import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "seal": ("Heron seal", -10.323, -22.443, "water cart"),
    "jars": ("Hidden jars", 7.4, -14.25, "Three water jars"),
    "cloth": ("Dyed screens", 9.755, -22.97, "Nine diamonds"),
    "meter": ("Water census", .202, 20.793, "Two combs"),
    "lens": ("Census lens", -8.64, -27.54, "AI’s copy?"),
    "original": ("Jar carving", 8.233, -16.7, "dyers’ signature"),
    "copy": ("Machine copy", 1, 18.6, "You found the copy"),
    "match": ("Jar carving", 8.233, -16.7, "to the stem"),
}


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=marrakesh", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    def press(selector):
        control = page.locator("#" + selector)
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press("Enter")

    def choose(label, step, *, secondary=False, zoom=True):
        name, x, z, phrase = STOPS[step]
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
        assert camera["crouch"] == (zoom and step in ("seal", "jars", "meter", "copy"))
        height = {"lens": 4.55, "original": -.76, "match": -.76}.get(step, 0)
        assert abs(camera["y"] - (height if zoom else 0)) < 1e-5
        if step in ("lens", "original"):
            expect(other).to_be_in_viewport()
            left, right = first.bounding_box(), other.bounding_box()
            assert abs(left["y"] - right["y"]) < 1
            assert right["x"] >= left["x"] + left["width"]
        else:
            expect(other).to_be_hidden()
        rect = page.locator("#inspect-view").bounding_box()
        assert rect["height"] >= 64 and rect["x"] + rect["width"] <= width
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        record = dict(step=step, text=clue.inner_text(), camera=camera)
        if step in ("copy", "original", "match"):
            assert abs(math.remainder(camera["yaw"] - math.pi, math.tau)) < 1e-5
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"quill-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(first).to_have_text("Find the forgery")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "marrakesh", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='marrakesh' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    choose("Find the forgery", "seal")
    press("inspect-magnify")
    choose("Hidden jars", "jars", zoom=False)
    restore(origin)
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    for label, step in (("Find the forgery", "seal"), ("Hidden jars", "jars"),
                        ("Dyed screens", "cloth"), ("Water census", "meter"), ("Census lens", "lens")):
        choose(label, step)
    choose("Notched", "original")
    choose("Check seal", "seal", secondary=True)
    for label, step in (("Hidden jars", "jars"), ("Dyed screens", "cloth"),
                        ("Water census", "meter"), ("Census lens", "lens")):
        choose(label, step)
    choose("Notched", "original")
    choose("Try again", "lens")
    choose("Smooth", "copy", secondary=True)
    choose("See original", "match")
    choose("Compare copy", "copy")
    restore(origin)
    press("inspect-frontline")
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Dyer’s Cut · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Find the forgery")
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
    (args.output/"quill.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Forgery choices, comparison, review, retry and both returns passed on keyboard and touch.")
