"""Trace an unopened letter from gate 07 to the umbrella makers."""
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
    page.goto(url.rstrip("/") + "/?world=tokyo", wait_until="domcontentloaded")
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
        if point == (-3.51, -17.829):
            yaw = {"gate":-.171505, "stamp":-.48937, "mark":.20011}[key]
            page.wait_for_function("yaw=>Math.abs(visit.yaw-yaw)<.002", arg=yaw)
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
        stage = {"safe":"offer", "sent":"send", "check":"receipt"}.get(key)
        if stage:
            page.wait_for_function("stage=>window.mail?.stage===stage", arg=stage)
            mail = page.evaluate("mail")
            assert mail["still"] == page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
            if key == "sent" and not mail["still"] and not any(v["step"]=="sent" for v in visits):
                page.wait_for_function("mail.elapsed>=2020")
            visit["stage"] = stage
            visit["still"] = mail["still"]
        else:
            page.wait_for_function("!window.mail")
        if key in ("gate", "sign", "stamp", "mark", "pair", "route", "kite"):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Carry mail")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.arena =", "window.mail = p.waxwing ?? null; window.arena ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","tokyo",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='tokyo' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    # Every link is traversed at least once. The second run keeps 1x and
    # reduced motion so that the acknowledgement must appear immediately.
    stops = {
        "gate": ("Which gate", (-3.51, -17.829)),
        "sign": ("Read the two digits", (6.557, -20.093)),
        "stamp": ("Which way", (-3.51, -17.829)),
        "mark": ("Trace the dark V", (-3.51, -17.829)),
        "pair": ("Which one carries", (3.93, -19.25)),
        "square": ("The blue square", (3.93, -19.25)),
        "route": ("goes by hand", (3.93, -19.25)),
        "scan": ("Red jaws grip", (.125, -24.5)),
        "safe": ("The wings match", (.125, -18.5)),
        "sent": ("Which stall", (.125, -18.5)),
        "check": ("Three red canopies", (.125, -18.5)),
        "kite": ("One kite", (-5.5, 8.5)),
        "delivered": ("The makers got", (-1.375, -5.85)),
    }

    def walk(zoom, *steps):
        for label, dest, choice in steps:
            choose(label, dest, *stops[dest], secondary=bool(choice), zoom=zoom and dest not in ("gate","sign"))

    start = ("Carry mail","gate",0)
    walk(True, start, ("70","sign",1), ("Retry","gate",0),
         ("70","sign",1), ("07","stamp",1), ("Up","mark",0),
         ("Retry","stamp",0), ("Up","mark",0), ("Down","pair",1),
         ("Right","square",1), ("Retry","pair",0), ("Right","square",1),
         ("Van","stamp",1), ("Down","pair",1), ("Left","route",0),
         ("Eye","scan",0), ("Lockers","route",1), ("Wings","safe",1),
         ("Turn","scan",1), ("Turn","safe",0), ("Post","sent",0),
         ("Kites","kite",0), ("Receipt","check",0), ("Replay","sent",1),
         ("Kites","kite",0), ("Replay","sent",1), ("Umbrellas","delivered",1),
         ("Receipt","check",1), ("Umbrellas","delivered",0), ("Again","gate",0))
    restore()
    page.emulate_media(reduced_motion="reduce")
    walk(True, start, ("07","stamp",0))
    press("inspect-magnify")
    page.wait_for_function("!visit.zoom")
    walk(False, ("Down","pair",1), ("Left","route",0), ("Wings","safe",1),
         ("Post","sent",0), ("Umbrellas","delivered",1), ("Receipt","check",1))
    restore()
    walk(True, start, ("07","stamp",0), ("Down","pair",1),
         ("Left","route",0), ("Wings","safe",1))
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Carry mail")
    expect(other).to_be_hidden()
    page.wait_for_function("!window.mail && !visit.zoom")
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
    (args.output/"waxwing.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("PASS Coil Market, both sides, wrong turns, receipt, zoom, reduced motion and exit.")
