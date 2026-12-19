"""Load both ferry frames in either order on keyboard and touch, including wrong and occupied slots."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "nursery": ("Winter ferry", -22.337, -10.661, "sunflowers"),
    "banks": ("Both banks", -22.5, -9, "two for spruces"),
    "call": ("Ferry receiver", 5.661, -4.914, "Three amber"),
    "lock": ("Sluice lock", 13.507, -9.55, "both shutters"),
    "lever": ("Hand release", 12.1, -8.15, "green tag"),
    "deck": ("Waiting ferry", 6, -27, "left"),
    "first": ("Bow crane", 0, -22.25, "white marks"),
    "done": ("Bow crane", 0, -22.25, "green lamps"),
    "home": ("Winter ferry", -22.337, -10.661, "spring"),
}
for kind, phrase in (("sun", "One notch"), ("fir", "Two notches")):
    for suffix, text in (("Pick", phrase), ("Last", phrase), ("Miss", "match"), ("Full", "safe"),
                         ("Set", "secured"), ("Both", "aboard")):
        STOPS[kind+suffix] = ("Bow crane", 0, -22.25, text)


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=stockholm", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-seed")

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
        assert camera["crouch"] == (zoom and name in ("Winter ferry", "Sluice lock", "Hand release"))
        height = .4 if name == "Bow crane" else 0
        assert abs(camera["y"] - (height if zoom else 0)) < 1e-5
        expect(badge).to_have_attribute("data-stage", step)
        expect(badge).to_be_in_viewport()
        for badge_id in ("haul", "repair", "signal", "kiln", "ferry", "beacon", "sun", "tram"):
            expect(page.locator("#inspect-" + badge_id)).to_be_hidden()
        expected = step if name == "Bow crane" else None
        page.wait_for_function("stage=>(window.cargo?.stage??null)===stage", arg=expected)
        if expected:
            page.wait_for_function("cargo.still || cargo.elapsed>=920")
            cargo = page.evaluate("cargo")
            for key in ("fir", "sun"):
                onboard = (step == "done" or step.endswith("Both") or step == key+"Set"
                           or (step.endswith(("Full", "Last")) and not step.startswith(key)))
                assert bool(cargo.get(key)) == onboard, (step, cargo)
            assert bool(cargo.get("miss")) == step.endswith(("Full", "Miss"))
        if step != "nursery":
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
        if zoom and step in ("nursery", "call"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"seedwake-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Load ferry")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.visit =", "window.cargo=p.nurseryLoad; window.visit ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "stockholm", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='stockholm' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    def visit_ferry(zoom):
        choose("Load ferry", "nursery", zoom=zoom)
        for title, step in [("Read seals", "banks"), ("Find call", "call"), ("Trace call", "lock"),
                            ("Find lever", "lever"), ("Check ferry", "deck"), ("Use crane", "first")]:
            choose(title, step, zoom=zoom)

    def place(kind, last, zoom):
        right = kind == "fir"
        label = "Spruces" if right else "Sunflowers"
        choose(label, kind+("Last" if last else "Pick"), secondary=right and not last, zoom=zoom)
        choose("Left frame" if right else "Right frame", kind+("Full" if last else "Miss"),
               secondary=not right, zoom=zoom)
        choose("Right frame" if right else "Left frame", kind+("Both" if last else "Set"),
               secondary=right, zoom=zoom)

    visit_ferry(True)
    place("sun", False, True)
    place("fir", True, True)
    choose("Unload", "first", secondary=True)
    place("fir", False, True)
    place("sun", True, True)
    choose("Signal crew", "done")
    choose("Replay lights", "done", secondary=True)
    choose("See nursery", "home")
    choose("Check ferry", "done", secondary=True)
    restore(origin)
    page.wait_for_function("window.cargo==null")
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    visit_ferry(True)
    press("inspect-magnify")
    place("sun", False, False)
    assert page.evaluate("cargo.still")
    place("fir", True, False)
    choose("Signal crew", "done", zoom=False)
    assert page.evaluate("cargo.still")
    choose("See nursery", "home", zoom=False)
    choose("New cargo", "nursery", zoom=False)
    restore(origin)
    page.wait_for_function("window.cargo==null && visit.zoom")
    press("inspect-frontline")
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Rime Ferry · ")
    press("inspect-machine")
    expect(clue).to_contain_text("Sluice lock · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Hand release · ")
    page.wait_for_function("window.cargo==null")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Load ferry")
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
    (args.output/"seedwake.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Both tray orders, wrong and occupied frames, reduced motion, manual zoom and return passed on keyboard and touch.")
