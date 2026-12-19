"""Follow the gardeners’ moth and choose the pollinated plant."""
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
    page.goto(url.rstrip("/") + "/?world=reedline-conservatory", wait_until="domcontentloaded")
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
        if key in ("notice","pipe","moth","trail","bells","vault"):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Save a bloom")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE)
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","reedline-conservatory",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='reedline-conservatory' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    start = ("Save a bloom", "feed", "AI banned", (-4.845,23.038))
    notice = (-6.5,23.45)
    pipe = (-9.925,18.7)
    wings = (-15.7,8.2)
    trail = (-27.85,-.9)
    bells = (-36.5,11.48)
    vault = (-29.72,20.55)

    def route(zoom):
        choose(*start)
        if not zoom:
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom")
        choose("Notice","notice","red slash",notice,zoom=zoom)
        choose("Pipe","pipe","Blue dots",pipe,zoom=zoom)
        choose("Wings","moth","blue spots",wings,zoom=zoom)
        if zoom:
            choose("Four","fault","both sides",(-26,15),secondary=True)
            choose("Retry","moth","blue spots",wings)
        choose("Two","trail","gold trail",trail,zoom=False)
        if zoom:
            choose("Reeds","reeds","by wind",(-19.737,-11.706))
            choose("Pollen","trail","gold trail",trail,zoom=False)
        choose("Bells","bells","after dark",bells,secondary=True,zoom=zoom)
        choose("Vault","vault","saved the seeds",vault,zoom=zoom)
        choose("Light","light","grow moonbells",(-20,-2.4),zoom=zoom)
        choose("Vault","vault","saved the seeds",vault,secondary=True,zoom=zoom)
        choose("Bells","bells","after dark",bells,secondary=True,zoom=zoom)
        choose("Trail","trail","gold trail",trail,secondary=True,zoom=False)
        choose("Bells","bells","after dark",bells,secondary=True,zoom=zoom)
        choose("Vault","vault","saved the seeds",vault,zoom=zoom)
        choose("Light","light","grow moonbells",(-20,-2.4),zoom=zoom)
        choose("Replay",*start[1:],zoom=zoom)
        restore()

    route(True)
    page.emulate_media(reduced_motion="reduce")
    route(False)
    choose(*start)
    choose("Pipe","pipe","Blue dots",pipe,secondary=True)
    choose("Notice","notice","red slash",notice,secondary=True)
    choose("Moth","moth","blue spots",wings,secondary=True)
    choose("Four","fault","both sides",(-26,15),secondary=True)
    choose("Pipe","pipe","Blue dots",pipe,secondary=True)
    choose("Wings","moth","blue spots",wings)
    choose("Two","trail","gold trail",trail,zoom=False)
    choose("Reeds","reeds","by wind",(-19.737,-11.706))
    choose("Wings","moth","blue spots",wings,secondary=True)
    restore()
    press("inspect-frontline")
    expect(clue).to_contain_text("Reedline Conservatory · ")
    for label in ("Visit crossing", "Visit outpost"):
        expect(page.locator("#inspect-frontline")).to_have_text(label)
        press("inspect-frontline")
    expect(clue).to_contain_text("Seed nursery · ")
    press("inspect-crew")
    expect(clue).to_contain_text("Reed cuttings · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Nursery lamp · ")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Save a bloom")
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
    (args.output/"wildleaf.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("Wing count, pollen, both retries, return, manual zoom and reduced motion passed on touch and keyboard.")
