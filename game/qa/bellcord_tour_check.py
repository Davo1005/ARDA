"""Test the hidden tram, routing choices and all pull counts on keyboard and touch."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "cab": ("Last tram", -3.264, -4.577, "hid a tram"),
    "lens": ("Taped lens", -5.8, -2.5, "tape"),
    "points": ("Tram interlock", .04, -4.94, "halves"),
    "press": ("Rail lock", 1.414, 4.202, "press strips"),
    "lock": ("Rail lock", 1.414, 4.202, "siding"),
    "arm": ("Raised signal", 1.3, -13.75, "gold tip"),
    "ready": ("Bell cord", -3.264, -4.577, "brass ring"),
    "one": ("Bell cord", -3.264, -4.577, "One pull"),
    "two": ("Bell cord", -3.264, -4.577, "Two pulls"),
    "three": ("Bell cord", -3.264, -4.577, "Three pulls"),
    "wait": ("Raised signal", 1.3, -13.75, "second"),
    "halt": ("Raised signal", 1.3, -13.75, "stop"),
    "answer": ("Raised signal", 1.3, -13.75, "green lights"),
    "safe": ("Last tram", -3.264, -4.577, "return ticket"),
}
PULLS = dict(ready=0, one=1, wait=1, two=2, answer=2, safe=2, three=3, halt=3)


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=depot", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-tram")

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
        assert camera["crouch"] == (zoom and name in ("Last tram", "Rail lock", "Bell cord"))
        height = 2.85 if x == 1.3 else 0
        assert abs(camera["y"] - (height if zoom else 0)) < 1e-5
        expect(badge).to_have_attribute("data-stage", step)
        expect(badge).to_be_in_viewport()
        for badge_id in ("haul", "repair", "signal", "kiln", "ferry", "beacon", "sun"):
            expect(page.locator("#inspect-" + badge_id)).to_be_hidden()
        page.wait_for_function("stage=>(window.cord?.stage??null)===stage", arg=step if step in PULLS else None)
        if step in PULLS:
            assert page.evaluate("cord.pulls") == PULLS[step]
            page.wait_for_function("cord.still || cord.elapsed>=1100")
        if step not in ("cab", "press"):
            expect(other).to_be_in_viewport()
            left, right = first.bounding_box(), other.bounding_box()
            assert abs(left["y"] - right["y"]) < 1
            assert right["x"] >= left["x"] + left["width"]
        else:
            expect(other).to_be_hidden()
        rect = page.locator("#inspect-view").bounding_box()
        assert rect["height"] >= 120 and rect["x"] + rect["width"] <= width
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        record = dict(step=step, stage=step, sceneHeight=rect["height"], text=clue.inner_text(), camera=camera)
        if zoom and step in ("cab", "points"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"bellcord-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Call the tram")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.visit =", "window.cord=p.bellCord; window.visit ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "depot", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='depot' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    choose("Call the tram", "cab")
    choose("Find ticket", "lens")
    choose("See cab", "cab", secondary=True)
    choose("Find ticket", "lens")
    choose("Join halves", "points")
    choose("Press line", "press", secondary=True)
    choose("Try again", "points")
    choose("Twin rails", "lock")
    choose("Look up", "arm")
    choose("Find cord", "ready")
    choose("Pull cord", "one")
    choose("Check signal", "wait", secondary=True)
    choose("Pull again", "two")
    choose("Pull again", "three", secondary=True)
    choose("Check signal", "halt", secondary=True)
    choose("Reset cord", "ready")
    choose("Pull cord", "one")
    choose("Pull again", "two")
    choose("Check signal", "answer")
    choose("Watch again", "answer", secondary=True)
    choose("See cab", "safe")
    choose("Check signal", "answer", secondary=True)
    restore(origin)
    page.wait_for_function("window.cord==null")
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    choose("Call the tram", "cab")
    press("inspect-magnify")
    for label, step in [("Find ticket", "lens"), ("Join halves", "points"), ("Twin rails", "lock"),
                        ("Look up", "arm"), ("Find cord", "ready"), ("Pull cord", "one"),
                        ("Pull again", "two"), ("Check signal", "answer"), ("See cab", "safe")]:
        choose(label, step, zoom=False)
        if step in PULLS:
            assert page.evaluate("cord.still")
    choose("New trip", "cab", zoom=False)
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Switchyard · ")
    press("inspect-crew")
    expect(clue).to_contain_text("Last tram · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Taped lens · ")
    page.wait_for_function("window.cord==null")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Call the tram")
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
    (args.output/"bellcord.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Both lines, three pull counts, reduced motion, manual zoom and return passed on keyboard and touch.")
