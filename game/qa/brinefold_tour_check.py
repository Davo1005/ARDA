"""Find a hidden well through the crew’s paper fox and the third drawer."""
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
    page.goto(url.rstrip("/") + "/?world=salt-archive", wait_until="domcontentloaded")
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
        if key in ("wall","eye","fox","band","cold","core"):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Find the well")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","salt-archive",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='salt-archive' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    stops = {
        "dish": ("hollow signal", (35.5,12.5)), "salt": ("six-point", (14.661,-15.86)),
        "wall": ("past the beam", (18.91,0)), "eye": ("reports to the AI", (21.2,-7.5)),
        "fox": ("crew’s mark", (35.73,-6.15)), "case": ("gold handle", (30.4,-11.41)),
        "error": ("halves", (13.108,18.192)), "band": ("white arrows", (30.447,1)),
        "cold": ("blue beds", (32.34,7.5)), "core": ("middle core", (6.6,19.438)),
    }

    def walk(zoom, *steps):
        for label, dest, choice in steps:
            choose(label, dest, *stops[dest], secondary=bool(choice), zoom=zoom)

    start = ("Find the well","dish",0)
    for zoom in (True, False):
        walk(True, start)
        if not zoom:
            page.emulate_media(reduced_motion="reduce")
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom")
        walk(zoom, ("Salt","salt",0), ("Wall","wall",0))
        if zoom:
            walk(True, ("Eye","eye",0), ("Wall","wall",0))
        walk(zoom, ("Fox","fox",1), ("Case","case",0))
        if zoom:
            walk(True, ("Two","error",0), ("Retry","case",0))
        walk(zoom, ("Three","band",1))
        if zoom:
            walk(True, ("Blue","cold",1), ("Band","band",0))
        walk(zoom, ("Rust","core",0), ("Band","band",1), ("Rust","core",0), ("Again","dish",0))
        restore()

    walk(True, start, ("Wall","wall",1), ("Eye","eye",0), ("Salt","salt",1), ("Dish","dish",1),
         ("Wall","wall",1), ("Fox","fox",1), ("Wall","wall",1), ("Fox","fox",1),
         ("Case","case",0), ("Two","error",0), ("Fox","fox",1), ("Case","case",0),
         ("Three","band",1), ("Blue","cold",1), ("Case","case",1))
    restore()
    press("inspect-frontline")
    expect(clue).to_contain_text("Salt Archive · ")
    for label in ("Visit crossing", "Visit outpost"):
        expect(page.locator("#inspect-frontline")).to_have_text(label)
        press("inspect-frontline")
    expect(clue).to_contain_text("Field radio · ")
    press("inspect-crew")
    expect(clue).to_contain_text("Salt peaks · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Paper drawer · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Find the well")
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
    (args.output/"brinefold.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("Fox, drawer, core, three retries, return, manual zoom and reduced motion passed on touch and keyboard.")
