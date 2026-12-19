"""Repair the growers’ bowl in both orders in Explore with a keyboard and emulated touch."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "start": ("Reject lane", -.701, 9.798, "cracked bowls", "empty"),
    "shard": ("Sorting belt", 7.15, 7.75, "jade leaf saved", "jade"),
    "paint": ("Gold brush", 2.087, -10.11, "Gold lacquer collected", "gold"),
    "supplies": ("Gold brush", 2.087, -10.11, "leaf and the lacquer", "both"),
    "pieces": ("Sorting belt", 7.15, 7.75, "lacquer and the leaf", "both"),
    "stamp": ("Kiln vents", -2.407, -21.057, "Two leaves meet", "both"),
    "repair": ("Seed tray", -10.82, -19.85, "gold seam holds", "joined"),
    "grow": ("Sprouting bowl", -11.323, -25.351, "new seedling", "grown"),
    "before": ("Reject lane", -.701, 9.798, "empty socket", "empty"),
}


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=seoul", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-repair")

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
        assert camera["crouch"] == (zoom and name in ("Reject lane", "Sprouting bowl", "Seed tray", "Gold brush"))
        assert abs(camera["y"]) < 1e-5
        expect(badge).to_have_attribute("data-stage", stage)
        expect(badge).to_be_in_viewport()
        assert badge.locator(".repair-sprout").is_visible() == (stage == "grown")
        assert badge.locator(".repair-parts").is_visible() == (stage not in ("joined", "grown"))
        for item in ("jade", "gold"):
            solid = badge.locator(".repair-" + item).evaluate("e => getComputedStyle(e).strokeDasharray === 'none'")
            assert solid == (stage in (item, "both"))
        if step in ("start", "grow", "before"):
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
        if zoom and step in ("paint", "repair"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"goldleaf-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Mend the bowl")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "seoul", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='seoul' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    choose("Mend the bowl", "start")
    press("inspect-magnify")
    choose("Take shard", "shard", zoom=False)
    restore(origin)
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    choose("Mend the bowl", "start")
    for gold_first in (False, True):
        if gold_first:
            choose("Find gold", "paint", secondary=True)
            choose("Take shard", "pieces")
        else:
            choose("Take shard", "shard")
            choose("Find gold", "supplies")
        choose("Check stamp", "stamp")
        choose("Fit leaves", "repair")
        choose("Sow seeds", "grow")
        choose("Before", "before")
        if not gold_first:
            choose("After", "grow")
        choose("Start again", "start", secondary=True)
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Glaze Circuit · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Mend the bowl")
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
    (args.output/"goldleaf.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Both collection orders, stamp, repair, planting, comparison and camera returns passed on keyboard and touch.")
