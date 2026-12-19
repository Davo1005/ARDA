"""Check both cabinet faces, the registration mark, retries, detours and return."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=touch, has_touch=touch)
    page.set_default_timeout(24000)
    errors, visits = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url.rstrip("/") + "/?world=melbourne", wait_until="domcontentloaded")
    first = page.locator("#inspect-story")
    other = page.locator("#inspect-story-other")
    clue = page.locator("#inspect-arrival-text")

    def press(name):
        control = page.locator("#" + name)
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press("Enter")

    def choose(label, key, phrase, point, secondary=False, zoom=True):
        target = other if secondary else first
        expect(target).to_have_text(label)
        press("inspect-story-other" if secondary else "inspect-story")
        expect(clue).to_contain_text(phrase)
        expect(page.locator("#inspect-frontline")).to_have_text("Return to start")
        for control in ("district", "cover", "crew", "machine", "platform", "reverse"):
            expect(page.locator("#inspect-" + control)).to_be_hidden()
        for badge in ("haul", "repair", "signal", "kiln", "ferry", "beacon", "sun", "tram", "seed"):
            expect(page.locator("#inspect-" + badge)).to_be_hidden()
        page.wait_for_function("""([x,z,zoom])=>visit.zoom===zoom &&
            Math.hypot(visit.x-x,visit.z-z)<1e-5""", arg=[*point, zoom])
        camera = page.evaluate("visit")
        if other.is_visible():
            expect(other).to_be_in_viewport()
            a, b = first.bounding_box(), other.bounding_box()
            assert abs(a["y"]-b["y"])<1 and b["x"]>=a["x"]+a["width"]
        rect = page.locator("#inspect-view").bounding_box()
        assert rect["height"] >= 120 and rect["x"] >= 0 and rect["x"] + rect["width"] <= width
        assert rect["y"] + rect["height"] <= height
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        visit = dict(step=key, text=clue.inner_text(), camera=camera, sceneHeight=rect["height"])
        if key.startswith(("face","eye","bird","mark")):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Find the bird")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","melbourne",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='melbourne' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    press_room = (-5.872, -17.737)
    mark = (4.35, 12.25)
    lane = (-2.75, -23.75)
    tower = (3, 17.65)
    start = ("Find the bird", "press", "The AI silenced", press_room)
    choose(*start)
    for side in (-1, 1):
        north = side == 1
        face = "North face" if north else "South face"
        zoom = not north
        if north:
            page.emulate_media(reduced_motion="reduce")
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom")
        wide = (-.25, 12.25 + side*4)
        close = (-.25, 12.25 + side*2.9)
        choose(face, "face"+str(side), "gold sun", wide, secondary=north, zoom=False)
        choose("Left sheet" if north else "Right sheet", "eye"+str(side),
               "The red eye", close, secondary=not north, zoom=zoom)
        assert abs(visits[-1]["camera"]["y"] - (-.26 if zoom else 0)) < .0001
        choose("Retry", "face"+str(side), "gold sun", wide, zoom=False)
        choose("Right sheet" if north else "Left sheet", "bird"+str(side),
               "A sunbird above", close, secondary=north, zoom=zoom)
        assert abs(visits[-1]["camera"]["y"] - (-.26 if zoom else 0)) < .0001
        choose("See mark", "mark", "Four colours", mark, zoom=zoom)
        assert abs(visits[-1]["camera"]["y"] - (-.36 if zoom else 0)) < .0001
        choose("Two", "relay", "wrong count", (3.108,9.808), zoom=zoom)
        choose("Count again", "mark", "Four colours", mark, zoom=zoom)
        choose("Three", "lane", "Three arrows", lane, secondary=True, zoom=zoom)
        choose("On air", "tower", "The AI still", tower, zoom=zoom)
        choose("See the lane", "lane", "Three arrows", lane, secondary=True, zoom=zoom)
        choose("See mark", "mark", "Four colours", mark, secondary=True, zoom=zoom)
        choose("Three", "lane", "Three arrows", lane, secondary=True, zoom=zoom)
        choose("On air", "tower", "The AI still", tower, zoom=zoom)
        choose("Replay", "press", "The AI silenced", press_room, zoom=zoom)
    restore()
    choose(*start)
    choose("North face", "face1", "gold sun", (-.25,16.25), secondary=True, zoom=False)
    choose("Left sheet", "eye1", "The red eye", (-.25,15.15))
    choose("Switch", "press", "The AI silenced", press_room, secondary=True)
    restore()
    press("inspect-frontline")
    expect(clue).to_contain_text("Ink Junction · ")
    press("inspect-machine")
    expect(clue).to_contain_text("Print embargo · ")
    press("inspect-platform")
    expect(clue).to_contain_text("On air · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Find the bird")
    expect(other).to_be_hidden()
    assert not errors, errors
    page.close()
    return dict(width=width,height=height,touchEmulation=touch,visits=visits,errors=errors)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        results=[check(browser,args.url,args.output,touch) for touch in (True,False)]
    (args.output/"register.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("Both sides, both retries, return, manual zoom and reduced motion passed on touch and keyboard.")
