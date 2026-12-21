"""Turn the Parallax mirror through every hour on keyboard and touch."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "letter": ("Listening dish", 8.018, -9.245, "hill crew", "letter"),
    "lane": ("Mirror lane", -4.4, -7.1, "triangles", "lane"),
    "wax": ("Mirror crates", .862, -5.311, "wax", "wax"),
    "loose": ("Mirror crates", .862, -5.311, "outside", "loose"),
    "sweep": ("Blind interval", -.392, 12.077, "sensor", "sweep"),
    "chart": ("Star dial", 4.15, -10.25, "ivory pins", "chart"),
    "sent": ("Sun mirror", 4.15, -10.25, "green seal", "sent"),
    "clear": ("Listening dish", 8.018, -9.245, "pass is open", "clear"),
}
for hour in range(1, 13):
    STOPS[f"aim{hour}"] = ("Sun mirror", 4.15, -10.25, f"at {hour} o’clock", "aim")
    if hour != 1:
        STOPS[f"miss{hour}"] = ("Sun mirror", 4.15, -10.25, f"at {hour} o’clock", "blocked")


def check(browser, url, output, touch, *, radio_overview=False):
    """Archived callers use the original close-up. Daypost opens the radio wide."""
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=observatory", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-sun")

    def press(selector):
        control = page.locator("#" + selector)
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press("Enter")

    def choose(label, step, *, secondary=False, zoom=True):
        capture = zoom
        if radio_overview and step in ("letter", "clear"):
            zoom = False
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
        assert camera["crouch"] == (zoom and step in ("letter", "clear", "sweep"))
        height = .56 if x == 4.15 else 0
        assert abs(camera["y"] - (height if zoom else 0)) < 1e-5
        expect(badge).to_have_attribute("data-stage", stage)
        expect(badge).to_be_in_viewport()
        for badge_id in ("haul", "repair", "signal", "kiln", "ferry", "beacon"):
            expect(page.locator("#inspect-" + badge_id)).to_be_hidden()
        hour = (1 if step == "sent" else int(step[3:]) if stage == "aim" else
                int(step[4:]) if stage == "blocked" else None)
        page.wait_for_function("h=>(window.sunState?.hour??null)===h", arg=hour)
        if hour:
            expect(badge.locator(".sun-ray")).to_have_attribute("transform", f"rotate({30*hour} 32 31)")
            assert page.evaluate("sunState.stage") == stage
            page.wait_for_function("sunState.still || sunState.elapsed>=980")
        if step not in ("letter", "loose"):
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
        if capture and step in ("letter", "wax"):
            # Observe the ground camera separately from the lens height.
            if zoom:
                press("inspect-magnify")
                page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            if zoom:
                press("inspect-magnify")
                page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if capture and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"sunletter-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Send a letter")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.visit =", "window.sunState=p.mirrorSignal; window.visit ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "observatory", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='observatory' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    choose("Send a letter", "letter")
    choose("Follow trail", "lane")
    choose("Find mirrors", "wax")
    choose("Outside", "loose", secondary=True)
    choose("Try again", "wax")
    choose("Centre", "sweep")
    choose("Read dial", "chart")
    choose("Fit mirror", "aim10")
    for hour in (10, 11, 12, *range(1, 13)):
        if hour != 1:
            choose("Send", f"miss{hour}", secondary=True)
        choose("Turn +1", f"aim{hour % 12 + 1}")
        assert page.evaluate("sunState.turning")
    choose("Send", "sent", secondary=True)
    choose("Check radio", "clear")
    choose("View seal", "sent", secondary=True)
    choose("Read dial", "chart", secondary=True)
    restore(origin)
    page.wait_for_function("window.sunState==null")
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    choose("Send a letter", "letter")
    if radio_overview:
        press("inspect-magnify")
        page.wait_for_function("visit.zoom && visit.crouch")
    press("inspect-magnify")
    page.wait_for_function("!visit.zoom && !visit.crouch")
    choose("Follow trail", "lane", zoom=False)
    choose("Find mirrors", "wax", zoom=False)
    choose("Centre", "sweep", zoom=False)
    choose("Read dial", "chart", zoom=False)
    choose("Fit mirror", "aim10", zoom=False)
    choose("Send", "miss10", secondary=True, zoom=False)
    choose("Read dial", "chart", secondary=True, zoom=False)
    choose("Fit mirror", "aim10", zoom=False)
    for hour in (11, 12, 1):
        choose("Turn +1", f"aim{hour}", zoom=False)
        assert page.evaluate("sunState.still")
    choose("Send", "sent", secondary=True, zoom=False)
    choose("Check radio", "clear", zoom=False)
    choose("New letter", "letter", zoom=False)
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Parallax · ")
    press("inspect-machine")
    expect(clue).to_contain_text("Blind interval · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Star dial · ")
    page.wait_for_function("window.sunState==null")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Send a letter")
    expect(other).to_be_hidden()
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, touchEmulation=touch, visits=observations, errors=errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    parser.add_argument("--close-radio", action="store_true", help="Expect the pre-Daypost close-up")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        results = [check(browser, args.url, args.output, touch, radio_overview=not args.close_radio)
                   for touch in (False, True)]
    (args.output/"sunletter.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("All hours, mirror retry, reduced motion, manual zoom and return passed on keyboard and touch.")
