"""Answer the passenger from both stations. Check all eight messages on keyboard and touch."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "radio": ("Rescue gondola", -10.328, -17.177, "passenger", "radio"),
    "watch": ("Rescue watch", 7, -30.5, "mitten", "watch"),
    "cases": ("Rescue cases", 8.943, -14.907, "peaks", "cases"),
    "lens": ("Stalled car", 15.322, 9.202, "scanner", "lens"),
    "scanner": ("Stalled car", 15.322, 9.202, "brass mark", "miss"),
    "safe": ("Rescue watch", 7, -30.5, "steady light", "safe"),
    "start": ("Return flash", 29.5, 6.75, "Answer", "send"),
}
CODES = ("sss", "ssl", "sll", "lss", "lsl", "lls", "lll", "sls")
for message in CODES:
    for index in range(1, 4):
        prefix = message[:index]
        stage = "send" if index < 3 else "reply" if prefix == "sls" else "miss"
        value = "Sent" if index < 3 else "Short, long, short" if stage == "reply" else "No answer"
        STOPS[prefix] = ("Return flash", 29.5, 6.75, value, stage)


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=kestrel-cableway", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-beacon")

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
        assert camera["crouch"] == (zoom and step in ("radio", "lens", "scanner"))
        height = 6.1 if x in (7, 29.5) else 0
        assert abs(camera["y"] - (height if zoom else 0)) < 1e-5
        expect(badge).to_have_attribute("data-stage", stage)
        expect(badge).to_be_in_viewport()
        for badge_id in ("haul", "repair", "signal", "kiln", "ferry"):
            expect(page.locator("#inspect-" + badge_id)).to_be_hidden()
        notes = ("sls" if step in ("watch", "safe") else "" if step == "start" else
                 step if name == "Return flash" else None)
        page.wait_for_function("code=>(window.lamp?.code??null)===code", arg=notes)
        assert badge.locator("g path").evaluate_all("p=>p.map(m=>m.dataset.beat).join('')") == (notes or "")
        if step != "radio":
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
        if zoom and step in ("radio", "cases"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"highbeam-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Signal car")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.visit =", "window.lamp=p.rescueLamp; window.visit ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "kestrel-cableway", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='kestrel-cableway' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    choose("Signal car", "radio")
    choose("Read lamp", "watch")
    choose("Watch again", "watch", secondary=True)
    choose("Find cases", "cases")
    choose("Check lens", "lens")
    choose("Blue eye", "scanner", secondary=True)
    choose("Find cases", "cases")
    choose("Check lens", "lens")
    choose("Twin peaks", "start")
    for code in CODES:
        for i, pulse in enumerate(code):
            choose("Short" if pulse == "s" else "Long", code[:i+1], secondary=pulse == "l")
        if code != "sls":
            choose("Try again", "start")
    choose("Check car", "safe")
    choose("Send again", "start")
    choose("Long", "l", secondary=True)
    choose("Short", "ls")
    choose("Short", "lss")
    choose("Watch again", "watch", secondary=True)
    restore(origin)
    page.wait_for_function("window.lamp==null")
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    choose("Signal car", "radio")
    choose("Read lamp", "watch")
    assert page.evaluate("lamp.still")
    press("inspect-magnify")
    choose("Find cases", "cases", zoom=False)
    choose("Check lens", "lens", zoom=False)
    choose("Twin peaks", "start", zoom=False)
    choose("Short", "s", zoom=False)
    choose("Long", "sl", secondary=True, zoom=False)
    choose("Short", "sls", zoom=False)
    assert page.evaluate("lamp.still")
    choose("Check car", "safe", zoom=False)
    choose("New watch", "radio", secondary=True, zoom=False)
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Kestrel Cableway · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Signal car")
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
    (args.output/"highbeam.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Eight signals, scanner retry, reduced motion, manual zoom and return passed on keyboard and touch.")
