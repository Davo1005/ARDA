"""Take the clinic parcel upstairs and haul it by hand in Explore with a keyboard and emulated touch."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Independently recorded ground coordinates. Close-ups never move the walk camera.
STOPS = {
    "pack": ("Aid chest", -5.481, -26.231, "teal sling", "packed"),
    "brake": ("Lift brake", 23.797, 14.585, "locked the lift", "locked"),
    "drum": ("Brake drum", 22.6, 20.3, "jaws grip", "locked"),
    "steps": ("Lift steps", -7.237, -25.591, "Three gold steps", "packed"),
    "stairs": ("Gold steps", 13, -4.6, "gold tiles", "packed"),
    "hook": ("Clinic pulleys", 21.75, -30, "hooked on", "low"),
    "half": ("Clinic pulleys", 21.75, -30, "Halfway", "half"),
    "top": ("Clinic pulleys", 21.75, -30, "level with", "top"),
    "sent": ("Clinic pulleys", 21.75, -30, "has the dressings", "delivered"),
}


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(20000)
    errors, observations = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=lisbon", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    badge = page.locator("#inspect-haul")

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
        assert camera["crouch"] == (zoom and name == "Lift brake")
        height = 4.45 if zoom and name == "Clinic pulleys" else 0
        assert abs(camera["y"] - height) < 1e-5
        expect(badge).to_have_attribute("data-stage", stage)
        expect(badge).to_be_in_viewport()
        expect(page.locator("#inspect-repair")).to_be_hidden()
        assert badge.locator(".haul-lock").is_visible() == (stage == "locked")
        assert badge.locator(".haul-done").is_visible() == (stage == "delivered")
        pull = {"half": 10, "top": 20, "delivered": 20}.get(stage, 0)
        page.wait_for_function("""pull => {
            const y = sel => new DOMMatrix(getComputedStyle(document.querySelector(sel)).transform).m42;
            return y('.haul-load') === -pull && y('.haul-grip') === pull;
        }""", arg=pull)
        if step in ("pack", "brake", "drum", "half", "top", "sent"):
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
        if zoom and step in ("pack", "hook"):
            # Observe the ground camera separately from the lens height.
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom && visit.y === 0")
            record["walk"] = page.evaluate(WALK)
            press("inspect-magnify")
            page.wait_for_function("visit.zoom")
            assert record["walk"]["metres"] > .25 and record["walk"]["clearance"] > .45
        if zoom and not any(r["step"] == step and "file" in r for r in observations):
            record["file"] = f"handline-{width}-{step}.jpg"
            page.screenshot(path=output/record["file"], quality=92)
        observations.append(record)

    def restore(origin):
        press("inspect-frontline")
        expect(badge).to_be_hidden()
        expect(first).to_have_text("Carry supplies")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "lisbon", timeout=18000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='lisbon' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    expect(badge).to_be_hidden()
    choose("Carry supplies", "pack")
    press("inspect-magnify")
    choose("Use lift", "brake", zoom=False)
    restore(origin)
    press("inspect-magnify")
    page.wait_for_function("visit.zoom")
    origin = page.evaluate("visit")
    choose("Carry supplies", "pack")
    choose("Use lift", "brake")
    choose("Check drum", "drum")
    choose("Back to kit", "pack", secondary=True)
    choose("Take stairs", "steps", secondary=True)
    choose("Follow tiles", "stairs")
    choose("Hook sling", "hook")
    choose("Pull rope", "half")
    choose("Pull rope", "top")
    choose("Lower", "half", secondary=True)
    choose("Lower", "hook", secondary=True)
    for reduce in ("no-preference", "reduce"):
        page.emulate_media(reduced_motion=reduce)
        if reduce == "reduce":
            choose("See brake", "brake", secondary=True)
            choose("Take stairs", "steps", secondary=True)
            choose("Follow tiles", "stairs")
            choose("Hook sling", "hook")
        choose("Pull rope", "half")
        choose("Pull rope", "top")
        choose("Hand over", "sent")
    choose("New parcel", "pack")
    choose("Use lift", "brake")
    choose("Check drum", "drum")
    choose("Take stairs", "steps")
    restore(origin)
    press("inspect-frontline")
    expect(badge).to_be_hidden()
    expect(first).to_be_hidden()
    expect(other).to_be_hidden()
    expect(clue).to_contain_text("Cerulean Lift · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Carry supplies")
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
    (args.output/"handline.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print("Both routes, upper and lower rope travel, handover, reduced motion and camera returns passed on keyboard and touch.")
