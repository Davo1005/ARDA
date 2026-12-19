"""Declare the hidden water, inspect the skiff and try both approaches to the bowl."""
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
    page.goto(url.rstrip("/") + "/?world=cape-town", wait_until="domcontentloaded")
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
        if key in ('hull','wrongCount','route','north','south','wrongNorth','wrongSouth','market','bowl'):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Pass the scan")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","cape-town",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='cape-town' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    stops = {
        "load": ("The AI rations every drop.", (-4.839,-19.952)),
        "wrongMark": ("Look at the cream shapes", (-2.65,-13.8)),
        "label": ("Twin sails on all three", (-2.65,-13.8)),
        "denied": ("The AI flags water for", (16.784,-1.392)),
        "hoist": ("The AI clears the fabric.", (31,-23)),
        "log": ("The receiver shows two sails.", (16.784,-1.392)),
        "hull": ("The red eye scans the", (21,-11.91)),
        "wrongCount": ("Two sails above. Count the", (21,-8.42)),
        "route": ("Three jars for the market.", (19.75,-16.21)),
        "north": ("Facing the crane, which way", (19.75,1.59)),
        "south": ("Facing the boat mural, which", (19.75,-12.79)),
        "wrongNorth": ("The two gold tips point", (19.75,0.96)),
        "wrongSouth": ("Follow the gold tips to", (19.75,-10.84)),
        "market": ("A neighbour holds out a", (14.03,-4.15)),
        "stitch": ("The sails fooled the AI.", (-2.65,-13.8)),
        "bowl": ("Water reaches the market. Three", (11.75,-3.356)),
    }

    def walk(zoom, *steps):
        for label, dest, choice in steps:
            choose(label, dest, *stops[dest], secondary=bool(choice), zoom=zoom)

    start = ("Pass the scan","load",0)
    walk(True, start, ("Drops","wrongMark",1),
            ("Retry","load",0),
            ("Sails","label",0),
            ("Water","denied",0),
            ("Retry","label",0),
            ("Canvas","hoist",1),
            ("Boat","hull",0),
            ("Two","wrongCount",0),
            ("Retry","hull",0),
            ("Three","route",1),
            ("North","north",0),
            ("Left","wrongNorth",0),
            ("Retry","north",0),
            ("Right","market",1),
            ("Cloth","stitch",0),
            ("Bowl","market",0),
            ("Water","bowl",1),
            ("Again","load",0))
    restore()
    walk(True, start)
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("!visit.zoom")
    walk(False, ("Sails","label",0),
            ("Canvas","hoist",1),
            ("Radio","log",1),
            ("Boat","hull",0),
            ("Three","route",1),
            ("South","south",1),
            ("Right","wrongSouth",1),
            ("Retry","south",0),
            ("Left","market",0),
            ("Water","bowl",1),
            ("Again","load",0))
    restore()
    walk(True, start, ("Drops","wrongMark",1),
            ("Label","label",1),
            ("Water","denied",0),
            ("Sacks","load",1),
            ("Sails","label",0),
            ("Canvas","hoist",1),
            ("Radio","log",1),
            ("Crane","hoist",1),
            ("Boat","hull",0),
            ("Two","wrongCount",0),
            ("Radio","log",1),
            ("Boat","hull",0),
            ("Three","route",1),
            ("North","north",0),
            ("Left","wrongNorth",0),
            ("South","south",1),
            ("Right","wrongSouth",1),
            ("North","north",1),
            ("Right","market",1),
            ("Cloth","stitch",0),
            ("Route","route",1),
            ("South","south",1),
            ("Left","market",0),
            ("Water","bowl",1),
            ("Route","route",1),
            ("North","north",0),
            ("Right","market",1),
            ("Water","bowl",1),
            ("Again","load",0))
    restore()
    # This quay starts at the carrier. The water crew are at stop three.
    for _ in range(3):
        press("inspect-frontline")
    press("inspect-crew")
    expect(clue).to_contain_text("Twin sails · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Sail patches · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Pass the scan")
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
    (args.output/"tidemark.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("Both ramp directions, three jars, the scanner, every retry, return, manual zoom and reduced motion passed on touch and keyboard.")
