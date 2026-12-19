"""Play every branch of the station call on keyboard and emulated touch."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

# Both the route and names are independent of frontline-tour.js.
STOPS = {
    "hour": (0.862, 0.312, "What hour", "Twelve:hands Four:flower"),
    "hands": (0.86, -15, "short hand", "Clock:hour Four:flower"),
    "flower": (-3.386, -15.263, "Count the petals", "Four:captive Three:radio"),
    "radio": (0.86, -15, "Three bars", "Key:flower Four:captive"),
    "captive": (-22.1, 13, "loose piece", "Blue:teeth Orange:ticket"),
    "teeth": (-25.45, 13, "Blue teeth", "Look:captive Orange:ticket"),
    "ticket": (-3.16, -3.76, "punched a copy", "Call_box:socket Board:list"),
    "list": (0.0125, 6.2, "lower number", "Call_box:socket Ticket:ticket"),
    "socket": (-2.8, 6.64, "missing fourth", "Send_3:cut Send_4:sent"),
    "cut": (-2.8, 6.64, "No reply", "Turn:reverse Retry:socket"),
    "reverse": (-7.25, 2.6, "This side", "Turn:beat Retry:socket"),
    "beat": (0.862, 0.312, "fourth from the left", "Send_4:sent Turn:reverse"),
    "sent": (-2.8, 6.64, "Which number", "04:wait 17:home"),
    "wait": (-2.8, 6.64, "our call", "Replay:sent 17:home"),
    "home": (-0.5, 2.2, "coming home", "Again:hour Reply:wait")
}
STAGES = {"cut": "cut", "sent": "send", "wait": "hold"}


def links(key):
    return [tuple(word.replace("_"," ").split(":")) for word in STOPS[key][3].split()]


def check(browser, url, output, touch):
    width, height = (320, 568) if touch else (1120, 790)
    page = browser.new_page(viewport=dict(width=width,height=height), is_mobile=touch,
                            has_touch=touch, reduced_motion="no-preference")
    page.set_default_timeout(25000)
    errors, visits, taken = [], [], set()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url.rstrip("/")+"/?world=yerevan", wait_until="domcontentloaded")
    buttons = [page.locator("#inspect-story"+k) for k in ("","-other")]
    clue = page.locator("#inspect-arrival-text")

    def press(control):
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press("Enter")

    def use(name):
        press(page.locator("#inspect-"+name))

    press(page.locator("#arda-intro-skip"))
    page.evaluate(OBSERVE.replace("window.arena =", "window.reply = p.bellflower ?? null; window.arena ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","yerevan")
    use("lobby")
    page.wait_for_function("window.arena?.world==='yerevan' && window.visit?.zoom===false")
    origin = page.evaluate("visit")

    def restore():
        use("frontline")
        expect(buttons[0]).to_have_text("Call train")
        expect(buttons[1]).to_be_hidden()
        page.wait_for_function("o=>!window.reply && Object.keys(o).every(k=>o[k]===visit[k])",arg=origin)

    def walk(route, zoom=True, still=False, previous=None):
        for key in route.split():
            if previous:
                i = next(i for i, (_, dest) in enumerate(links(previous)) if dest == key)
                taken.add((previous, key))
            else:
                expect(buttons[0]).to_have_text("Call train")
                i = 0
            press(buttons[i])
            x,z,phrase,_ = STOPS[key]
            expect(clue).to_contain_text(phrase)
            expect(page.locator("#inspect-frontline")).to_have_text("Return to start")
            for name in ("district","cover","crew","machine","platform","reverse","tram","seed"):
                expect(page.locator("#inspect-"+name)).to_be_hidden()
            page.wait_for_function("""([x,z,zoom,stage])=>visit.zoom===zoom &&
                Math.hypot(visit.x-x,visit.z-z)<1e-5 && (window.reply?.stage??null)===stage""",
                arg=[x,z,zoom,STAGES.get(key)])
            choice = links(key)
            for btn,(label,_) in zip(buttons,choice,strict=True):
                expect(btn).to_have_text(label)
                expect(btn).to_be_in_viewport()
            a,b = [btn.bounding_box() for btn in buttons]
            assert abs(a["y"]-b["y"])<1 and b["x"]>=a["x"]+a["width"]
            if touch:
                assert min(r[v] for r in (a,b) for v in ("width","height"))>=44
            view = page.locator("#inspect-view").bounding_box()
            assert view["height"]>=120 and view["x"]>=0 and view["x"]+view["width"]<=width
            assert view["y"]+view["height"]<=height and page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            row = dict(step=key,text=clue.inner_text(),camera=page.evaluate("visit"),
                       choices=choice,sceneHeight=view["height"],stage=STAGES.get(key),still=still)
            if key in STAGES:
                assert page.evaluate("reply.still")==still
            if not any(v["step"]==key for v in visits):
                if key in STAGES and not still:
                    page.wait_for_function("reply.elapsed>=1820")
                row["walk"]=page.evaluate(WALK)
                assert row["walk"]["clearance"]>.45 and row["walk"]["metres"]>.25, row
                row["file"]=f"{key}-{width}.jpg"
                page.screenshot(path=output/row["file"],quality=93)
            visits.append(row)
            previous=key

    walk("hour hands hour hands flower radio flower radio captive teeth captive teeth ticket "
         "list ticket list socket cut socket cut reverse socket cut reverse beat reverse beat "
         "sent wait sent home wait home hour")
    restore()
    page.emulate_media(reduced_motion="reduce")
    walk("hour flower",still=True)
    use("magnify")
    page.wait_for_function("!visit.zoom")
    walk("captive ticket socket cut socket sent wait home",zoom=False,still=True,previous="flower")
    restore()
    walk("hour flower captive ticket socket sent",still=True)
    use("close")
    use("lobby")
    expect(buttons[0]).to_have_text("Call train")
    expect(buttons[1]).to_be_hidden()
    page.wait_for_function("!window.reply && !visit.zoom")
    assert taken=={(k,d) for k in STOPS for _,d in links(k)}
    assert not errors,errors
    page.close()
    return dict(width=width,height=height,touchEmulation=touch,visits=visits,edges=len(taken),errors=errors)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        results=[check(browser,args.url,args.output,touch) for touch in (True,False)]
    (args.output/"bellflower.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("PASS Rosevault, all 30 choices, call, reply, zoom, reduced motion and exit.")
