"""Follow all three slip tiles through the kiln and retry every reader."""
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
    page.goto(url.rstrip("/") + "/?world=kiln-arcade", wait_until="domcontentloaded")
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

    def choose(label, key, phrase, point, secondary=False, zoom=True, response=None):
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
        if response is None:
            page.wait_for_function("window.reader == null")
        else:
            page.wait_for_function("""([step,ok]) => window.reader?.step===step &&
                reader.accepted===ok && (reader.still || reader.elapsed>=680)""", arg=response)
        camera, reply = page.evaluate("[visit,window.reader??null]")
        if response:
            assert abs(camera["y"]-(.596 if zoom else 0)) < 1e-5
        if other.is_visible():
            expect(other).to_be_in_viewport()
            a, b = first.bounding_box(), other.bounding_box()
            assert abs(a["y"]-b["y"])<1 and b["x"]>=a["x"]+a["width"]
        rect = page.locator("#inspect-view").bounding_box()
        minimum = 112 if key == "night" else 130
        assert rect["height"] >= minimum and rect["x"] >= 0 and rect["x"] + rect["width"] <= width
        assert rect["y"] + rect["height"] <= height
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        visit = dict(step=key, text=clue.inner_text(), camera=camera, reply=reply, sceneHeight=rect["height"])
        if key.startswith("tile"):
            visit["walk"] = page.evaluate(WALK)
            assert visit["walk"]["clearance"] > .45 and visit["walk"]["metres"] > .25
        if not any(row["step"]==key for row in visits):
            visit["file"]=f"{key}-{width}.jpg"
            page.screenshot(path=output/visit["file"], quality=90)
        visits.append(visit)

    def restore():
        press("inspect-frontline")
        expect(first).to_have_text("Pass the splint")
        expect(other).to_be_hidden()
        page.wait_for_function("""p => !window.reader && Object.keys(p).every(k =>
          k==='yaw' ? Math.abs(p[k]-visit[k])<1e-10 : p[k]===visit[k])""", arg=origin)

    press("arda-intro-skip")
    page.evaluate(OBSERVE.replace("window.visit =", "window.reader=p.slipmark; window.visit ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","kiln-arcade",timeout=20000)
    press("inspect-lobby")
    page.wait_for_function("window.arena?.world==='kiln-arcade' && window.visit?.zoom===false")
    origin = page.evaluate("visit")
    night = (-7.737, -21.591)
    steps = [("First door","Clay gate","Clay bowl","Flame","first seal"),
             ("Next door","Firing gate","Flame","Splint","Two green"),
             ("Last door","Cooling gate","Splint","Clay bowl","three seals")]

    def route(retry):
        choose("Pass the splint","night","Night furnaces",night)
        if not retry:
            press("inspect-magnify")
            page.wait_for_function("!visit.zoom")
        for i,(label,title,answer,wrong,ok) in enumerate(steps):
            z = i*12-18
            tile, reader = (0,z), (2.38,z+2.6)
            choose(label,f"tile{i}",title,tile,zoom=False)
            if retry:
                choose(wrong,f"miss{i}","Red cross",reader,secondary=i!=1,response=[i,False])
                choose("Read tile",f"tile{i}",title,tile,zoom=False)
            choose(answer,f"pass{i}",ok,reader,secondary=i==1,zoom=retry,response=[i,True])
            assert visits[-1]["reply"]["still"] == (not retry)
        choose("See trolley","cart","Two gold straps",(3.55,18.7),zoom=retry)
        choose("See signal","signal","gold spark",(-15.5,-34.5),zoom=retry)

    route(True)
    choose("See trolley","cart","Two gold straps",(3.55,18.7),secondary=True)
    choose("Last door","pass2","three seals",(2.38,8.6),secondary=True,response=[2,True])
    choose("Start over","night","Night furnaces",night,secondary=True)
    restore()
    page.emulate_media(reduced_motion="reduce")
    route(False)
    choose("Replay","night","Night furnaces",night,zoom=False)
    restore()
    press("inspect-frontline")
    expect(clue).to_contain_text("Kiln Arcade · ")
    press("inspect-machine")
    expect(clue).to_contain_text("Casting queue · ")
    press("inspect-platform")
    expect(clue).to_contain_text("Trolley splint · ")
    page.wait_for_function("window.reader==null")
    press("inspect-close")
    press("inspect-lobby")
    expect(first).to_have_text("Pass the splint")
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
    (args.output/"slipmark.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("Three reader retries, all seals, return, zoom and reduced motion passed on touch and keyboard.")
