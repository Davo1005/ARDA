"""Follow both rescue accounts and match the clasp to the medics’ chest."""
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
    page.goto(url.rstrip("/") + "/?world=montreal", wait_until="domcontentloaded")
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
        if key in ("die","double","carry","rear","bundle","crewLast","wrongRear","dieLast","wrongSlots","join","signs","arrows"):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Find the medics")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","montreal",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='montreal' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    stops = {
        "shift": ("Workers jammed the AI press", (7.226,16.555)),
        "die": ("How many empty moulds sit", (25.47,-6.86)),
        "double": ("Look below the die. Count", (-6.44,3.64)),
        "steps": ("Four empty moulds. The workers", (13,9.25)),
        "carry": ("The crew painted their rescue", (22.92,6.43)),
        "rear": ("The red coat follows the", (22.81,-1.13)),
        "bundle": ("Blue leads. A brass wheel", (21.5,-2.16)),
        "crewLast": ("The crew painted their rescue", (22.92,6.43)),
        "wrongRear": ("The red coat is at", (22.81,-1.13)),
        "dieLast": ("The painted die has a", (25.47,-6.86)),
        "wrongSlots": ("Look at the old enamel", (-6.44,3.64)),
        "join": ("Four moulds. Two rescuers. Find", (21.5,-2.16)),
        "stairs": ("Follow the gold steps. Find", (13,9.25)),
        "signs": ("Which shape sits in the", (11.65,-14.23)),
        "arrows": ("The arrows show which way", (10.65,-12.31)),
        "chest": ("A white cross in a", (-6.918,-13.779)),
    }

    def walk(zoom, *steps):
        for label, dest, choice in steps:
            choose(label, dest, *stops[dest], secondary=bool(choice), zoom=zoom)

    start = ("Find the medics","shift",0)
    walk(True, start, ("Die","die",0),
            ("Two","double",0),
            ("Retry","die",0),
            ("Four","steps",1),
            ("Crew","crewLast",0),
            ("Red","wrongRear",0),
            ("Retry","crewLast",0),
            ("Blue","join",1),
            ("Steps","stairs",1),
            ("Signs","signs",0),
            ("Arrow","arrows",1),
            ("Back","signs",0),
            ("Cross","chest",0),
            ("Again","shift",0))
    restore()
    walk(True, start)
    page.emulate_media(reduced_motion="reduce")
    press("inspect-magnify")
    page.wait_for_function("!visit.zoom")
    walk(False, ("Crew","carry",1),
            ("Red","rear",0),
            ("Retry","carry",0),
            ("Blue","bundle",1),
            ("Die","dieLast",0),
            ("Two","wrongSlots",0),
            ("Retry","dieLast",0),
            ("Four","join",1),
            ("Signs","signs",0),
            ("Cross","chest",0),
            ("Again","shift",0))
    restore()
    walk(True, start, ("Die","die",0),
            ("Two","double",0),
            ("Press","shift",1),
            ("Die","die",0),
            ("Four","steps",1),
            ("Die","die",1),
            ("Four","steps",1),
            ("Crew","crewLast",0),
            ("Red","wrongRear",0),
            ("Steps","steps",1),
            ("Crew","crewLast",0),
            ("Blue","join",1),
            ("Steps","stairs",1),
            ("Clasp","join",1),
            ("Signs","signs",0),
            ("Cross","chest",0),
            ("Signs","signs",1),
            ("Arrow","arrows",1),
            ("Clasp","join",1),
            ("Signs","signs",0),
            ("Cross","chest",0),
            ("Again","shift",0),
            ("Crew","carry",1),
            ("Red","rear",0),
            ("Press","shift",1),
            ("Crew","carry",1),
            ("Blue","bundle",1),
            ("Crew","carry",1),
            ("Blue","bundle",1),
            ("Die","dieLast",0),
            ("Two","wrongSlots",0),
            ("Wheel","bundle",1))
    restore()
    press("inspect-frontline")
    press("inspect-crew")
    expect(clue).to_contain_text("Market wheel · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Market stoops · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Find the medics")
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
    (args.output/"spokeline.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("Both clue orders, stretcher, die, every retry, return, manual zoom and reduced motion passed on touch and keyboard.")
