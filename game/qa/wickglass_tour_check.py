"""Play Light path by touch and keyboard, check every choice and return home."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

STOPS = {
    "corner": (11.55,-25.1,"cut power","Gold:gold Red:red"),
    "red": (9.1,-20.1,"red eye","Gold:gold Back:corner"),
    "gold": (6.55,-22.65,"Count the arrows","Two:retry Three:moon"),
    "retry": (6.55,-22.65,"middle","Three:moon Back:corner"),
    "moon": (6.55,-22.65,"blue circle","Sun:sun Moon:wait"),
    "sun": (6.55,-22.65,"crescent","Moon:wait Base:gold"),
    "wait": (10.95,-6.55,"model tram","Pier:alarm Clinic:ride"),
    "alarm": (10.95,-6.55,"watches the pier","Retry:wait Clinic:ride"),
    "ride": (10.95,-6.55,"tram climb","Windows:hint Stars:home"),
    "hint": (10.95,-6.55,"windows stay dark","Replay:ride Stars:home"),
    "home": (11.55,-25.1,"night porters","Again:corner Replay:ride"),
}
LAMPS = dict(moon="spark",sun="spark",wait="wait",alarm="alarm",ride="ride",hint="lit",home="home")


def edges(key):
    return [word.split(":") for word in STOPS[key][3].split()]


def check(browser,url,output,width):
    phone=width==320
    height=568 if phone else 790
    page=browser.new_page(viewport=dict(width=width,height=height),has_touch=phone,
                          is_mobile=phone,reduced_motion="no-preference")
    page.set_default_timeout(30000)
    errors,visits,taken=[],[],set()
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(url.rstrip("/")+"/?world=lisbon",wait_until="domcontentloaded")
    buttons=[page.locator("#inspect-story"+suffix) for suffix in ("","-other")]
    thread=page.locator("#inspect-thread")
    hall=page.locator("#inspect-hall")
    clue=page.locator("#inspect-arrival-text")

    def press(button):
        expect(button).to_be_in_viewport()
        if phone:
            button.tap()
        else:
            button.press("Enter")

    def use(name):
        press(page.locator("#inspect-"+name))

    press(page.locator("#arda-intro-skip"))
    page.evaluate(OBSERVE.replace("window.arena =", "window.tug=p.tug??null;window.call=p.wick??null;window.arena ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","lisbon")
    use("lobby")
    page.wait_for_function("window.arena?.world==='lisbon' && window.visit?.zoom===false")
    origin=page.evaluate("visit")

    def restored():
        expect(hall).to_be_hidden()
        expect(buttons[0]).to_have_text("Carry supplies")
        expect(buttons[1]).to_be_hidden()
        expect(thread).to_have_text("Light path")
        expect(thread).to_be_in_viewport()
        page.wait_for_function("o=>!window.tug&&!window.call&&Object.keys(o).every(k=>o[k]===visit[k])",arg=origin)


    def deliver():
        for j,label in [(0,"Carry supplies"),(1,"Take stairs"),(0,"Follow tiles"),(0,"Hook sling"),
                        (0,"Pull rope"),(0,"Pull rope"),(0,"Hand over")]:
            expect(buttons[j]).to_have_text(label)
            press(buttons[j])
        expect(thread).to_be_in_viewport()
        page.screenshot(path=output/f"entrance-{width}.jpg",quality=93)
        if phone:
            bounds=thread.bounding_box()
            assert min(bounds["width"],bounds["height"])>=44

    def walk(route,zoom=True,still=False,previous=None):
        for key in route.split():
            if previous:
                i=next(i for i,(_,dest) in enumerate(edges(previous)) if dest==key)
                taken.add((previous,key))
                press(buttons[i])
            else:
                press(thread)
            x,z,phrase,_=STOPS[key]
            expect(clue).to_contain_text(phrase)
            expect(thread).to_be_hidden()
            expect(page.locator("#inspect-frontline")).to_have_text("Return to start")
            for name in ("district","cover","crew","machine","platform","reverse"):
                expect(page.locator("#inspect-"+name)).to_be_hidden()
            expect(hall).to_be_hidden()
            rider=key in LAMPS
            page.wait_for_function("""([x,z,zoom,rider])=>visit.zoom===zoom&&!window.tug&&
                Math.hypot(visit.x-x,visit.z-z)<1e-5&&(window.call?.stage??null)===rider""",arg=[x,z,zoom and key not in ("corner","home"),LAMPS.get(key)])
            for j,(label,_) in enumerate(edges(key)):
                expect(buttons[j]).to_have_text(label)
                expect(buttons[j]).to_be_in_viewport()
            a,b=[button.bounding_box() for button in buttons]
            assert abs(a["y"]-b["y"])<1 and b["x"]>=a["x"]+a["width"]
            if phone:
                assert min(r[v] for r in (a,b) for v in ("width","height"))>=44
            view=page.locator("#inspect-view").bounding_box()
            assert view["height"]>=120 and view["x"]>=0 and view["x"]+view["width"]<=width
            assert view["y"]+view["height"]<=height and page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            row=dict(step=key,text=clue.inner_text(),camera=page.evaluate("visit"),
                     choices=edges(key),sceneHeight=view["height"],reduced=still)
            if rider:
                row["still"]=page.evaluate("window.call.still")
                assert row["still"]==still
            if not any(v["step"]==key for v in visits):
                if rider and not still:
                    page.wait_for_function("window.call.elapsed>=(window.call.stage==='ride'?4030:1390)")
                row["walk"]=page.evaluate(WALK)
                assert row["walk"]["clearance"]>.45 and row["walk"]["metres"]>.2,row
                row["file"]=f"{key}-{width}.jpg"
                page.screenshot(path=output/row["file"],quality=93)
            visits.append(row)
            previous=key


    restored()
    walk("corner red corner red gold retry corner gold retry moon sun gold moon sun wait alarm wait alarm "
         "ride hint ride home ride hint home corner gold moon wait ride home")
    use("frontline")
    restored()
    page.emulate_media(reduced_motion="reduce")
    deliver()
    use("magnify")
    page.wait_for_function("!visit.zoom")
    walk("corner gold moon wait ride home",zoom=False,still=True)
    use("frontline")
    restored()
    page.emulate_media(reduced_motion="no-preference")
    walk("corner gold moon wait ride")
    use("close")
    page.locator("#world").select_option("tokyo")
    use("lobby")
    expect(buttons[0]).to_have_text("Carry mail")
    expect(thread).to_be_hidden()
    expect(hall).to_be_hidden()
    page.wait_for_function("window.arena.world==='tokyo'&&!window.tug&&!window.call")
    use("close")
    page.locator("#world").select_option("lisbon")
    use("lobby")
    restored()
    assert taken=={(k,dest) for k in STOPS for _,dest in edges(k)}
    assert not errors,errors
    page.close()
    return dict(width=width,touchEmulation=phone,edges=len(taken),visits=visits,errors=errors)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        results=[check(browser,args.url,args.output,width) for width in (320,1120)]
    (args.output/"wickglass.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("PASS all 22 links, direct and via Carry supplies, touch, keyboard, exit to Coil Market and return.")
