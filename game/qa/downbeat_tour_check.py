"""Send the musicians’ call in Explore with a keyboard and emulated touch."""
import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "crew": ("Five beats", -3.896, -8.706, "red crank"),
    "lane": ("Radio lane", -7, -13.5, "below the horns"),
    "bank": ("Speaker bank", 2.13, 24.608, "blue teeth"),
    "machine": ("Carrier loop", 6, 2.381, "fifth socket"),
    "strip": ("Centre strip", -.125, 16.75, "Break the loop"),
    "sent": ("Speaker bank", 2.13, 24.608, "got through"),
}
for pin in range(2, 6):
    STOPS[f"pin{pin}"] = ("Five beats", -3.896, -8.706, f"Pin {pin} of 5")
    STOPS[f"miss{pin}"] = ("Carrier loop", 6, 2.381, f"Check pin {pin}")


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=rio-de-janeiro", wait_until="domcontentloaded")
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
        assert camera["crouch"] == (zoom and name == "Carrier loop")
        height = -.5 if zoom and name == "Five beats" else 0
        assert abs(camera["y"] - height) < 1e-5
        if name == "Five beats":
            assert abs(math.remainder(camera["yaw"], math.tau)) < 1e-5
        if step.startswith(("pin", "miss")) or step == "sent":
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
        if zoom and step == "crew":
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"downbeat-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(first).to_have_text("Beat the loop")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "rio-de-janeiro", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='rio-de-janeiro' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    choose("Beat the loop", "crew")
    press("inspect-magnify")
    choose("Radio lane", "lane", zoom=False)
    restore(origin)
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    for attempt in range(2):
        if not attempt:
            choose("Beat the loop", "crew")
        for label, step in (("Radio lane", "lane"), ("Speaker bank", "bank"),
                            ("Carrier loop", "machine"), ("Centre strip", "strip"), ("Send call", "pin2")):
            choose(label, step)
        if not attempt:
            choose("Lower", "miss2", secondary=True)
            choose("Read pins", "crew", secondary=True)
    for pin, up in enumerate([True, False, True, False], 2):
        choose("Lower" if up else "Higher", f"miss{pin}", secondary=up)
        choose("Retry pin", f"pin{pin}")
        choose("Higher" if up else "Lower", f"pin{pin+1}" if pin < 5 else "sent", secondary=not up)
    choose("See relay", "machine", secondary=True)
    choose("Centre strip", "strip")
    choose("Send call", "pin2")
    for label, step in (("Higher", "pin3"), ("Lower", "pin4"), ("Higher", "pin5"), ("Lower", "sent")):
        choose(label, step, secondary=label == "Lower")
    choose("Play again", "pin2")
    restore(origin)
    press("inspect-frontline")
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Resonance · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Beat the loop")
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
    (args.output/"downbeat.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Five notes, four retries, relay, replay and both returns passed on keyboard and touch.")
