"""Find the growers’ ninth tray using the rain seal and the three strokes."""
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
    page.goto(url.rstrip("/") + "/?world=rain-gardens", wait_until="domcontentloaded")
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
            if touch:
                assert min(c[k] for c in (a,b) for k in ("width","height")) >= 44
        rect = page.locator("#inspect-view").bounding_box()
        assert rect["height"] >= 120 and rect["x"] >= 0 and rect["x"] + rect["width"] <= width
        assert rect["y"] + rect["height"] <= height
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        visit = dict(step=key, text=clue.inner_text(), camera=camera, sceneHeight=rect["height"])
        if key in ("scan","flight","eye","bird","marks","blue","chart","bed"):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Find tray nine")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","rain-gardens",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='rain-gardens' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    stops = {
        "leaf": ("blue drop", (-20.443,-7.677)), "lens": ("Eight green", (11.202,16.793)),
        "scan": ("hollow gold", (-11,16.18)), "roof": ("catches rain", (-7.8,-34)),
        "cloth": ("stitched cover", (-1.32,8.86)), "flight": ("above the hidden", (-5.5,19.4)),
        "eye": ("water meter", (-12,14.856)), "bird": ("hummingbird", (-21.72,4.95)),
        "marks": ("dark strokes", (-17.375,5.41)), "blue": ("blue bed", (28.94,15.29)),
        "chart": ("pink petals", (-9.94,-3.7)), "bed": ("pink cosmos", (28.94,19.34)),
    }

    def walk(zoom, *steps):
        for label, dest, choice in steps:
            choose(label, dest, *stops[dest], secondary=bool(choice), zoom=zoom)

    start = ("Find tray nine","leaf",0)
    for zoom in (True, False):
        walk(True, start)
        if not zoom:
            page.emulate_media(reduced_motion="reduce")
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom")
        walk(zoom, ("Lens","lens",0), ("Wall","scan",0))
        if zoom:
            walk(True, ("Top","roof",0), ("Retry","scan",0))
        walk(zoom, ("Low","cloth",1), ("Look","flight",0))
        if zoom:
            walk(True, ("Eye","eye",1), ("Back","flight",0))
        walk(zoom, ("Bird","bird",0), ("Seal","marks",0))
        if zoom:
            walk(True, ("Two","blue",0), ("Retry","marks",0))
        walk(zoom, ("Three","chart",1), ("Pink","bed",0), ("Cloth","chart",1),
             ("Pink","bed",0), ("Again","leaf",0))
        restore()

    walk(True, start, ("Wall","scan",1), ("Top","roof",0), ("Lens","lens",1), ("Drop","leaf",1),
         ("Wall","scan",1), ("Low","cloth",1), ("Wall","scan",1), ("Low","cloth",1),
         ("Look","flight",0), ("Eye","eye",1), ("Tray","cloth",1), ("Look","flight",0),
         ("Bird","bird",0), ("Tray","cloth",1), ("Look","flight",0), ("Bird","bird",0),
         ("Seal","marks",0), ("Two","blue",0), ("Bird","bird",1), ("Seal","marks",0),
         ("Three","chart",1), ("Seal","marks",1))
    restore()
    press("inspect-frontline")
    expect(clue).to_contain_text("Rain Gardens · ")
    for label in ("Visit crossing", "Visit machine"):
        expect(page.locator("#inspect-frontline")).to_have_text(label)
        press("inspect-frontline")
    expect(clue).to_contain_text("Survey array · ")
    press("inspect-machine")
    expect(clue).to_contain_text("Missing tray · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Rain gauge · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Find tray nine")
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
    (args.output/"dewmark.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("Ninth tray, seal, flowers, three retries, return, manual zoom and reduced motion passed on touch and keyboard.")
