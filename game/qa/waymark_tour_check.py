"""Try both ways into the Rosevault thread story, including retries and leaving the train."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE, WALK

STOPS = {
    "thread": (-.82,-.88,"across its eye","Blue:point Gold:cap"),
    "point": (-.82,-.88,"strand of gold","Retry:thread Porter:cap"),
    "cap": (-8.46,3.06,"her scarf","Two:child One:hem"),
    "hem": (-8.46,3.06,"light bars","Retry:cap Cases:child"),
    "child": (-1.78,9.26,"child waits","Train:rider Porter:cap"),
    "rider": (4.12,6.76,"glass clear","One:look Two:roof"),
    "look": (4.12,6.76,"past the luggage","Replay:rider Arch:roof"),
    "roof": (-3.37,14,"Which sign","Star:safe Eye:scan"),
    "scan": (-.82,-.88,"belongs to the AI","Arch:roof Train:rider"),
    "safe": (-3.37,14,"mother and child","Again:thread Window:rider"),
}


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
    page.goto(url.rstrip("/")+"/?world=yerevan",wait_until="domcontentloaded")
    buttons=[page.locator("#inspect-story"+suffix) for suffix in ("","-other")]
    thread=page.locator("#inspect-thread")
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
    page.evaluate(OBSERVE.replace("window.arena =", "window.scarf=p.scarf??null;window.call=p.bellflower??null;window.arena ="))
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key","yerevan")
    use("lobby")
    page.wait_for_function("window.arena?.world==='yerevan' && window.visit?.zoom===false")
    origin=page.evaluate("visit")

    def restored():
        expect(buttons[0]).to_have_text("Call train")
        expect(buttons[1]).to_be_hidden()
        expect(thread).to_have_text("Follow thread")
        expect(thread).to_be_in_viewport()
        page.wait_for_function("o=>!window.scarf&&!window.call&&Object.keys(o).every(k=>o[k]===visit[k])",arg=origin)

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
            rider=key in ("rider","look")
            page.wait_for_function("""([x,z,zoom,rider])=>visit.zoom===zoom&&!window.call&&
                Math.hypot(visit.x-x,visit.z-z)<1e-5&&!!window.scarf===rider""",arg=[x,z,zoom,rider])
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
                row["still"]=page.evaluate("scarf.still")
                assert row["still"]==(still or key=="look")
            if not any(v["step"]==key for v in visits):
                if key=="rider":
                    page.wait_for_function("scarf.elapsed>=3400")
                row["walk"]=page.evaluate(WALK)
                assert row["walk"]["clearance"]>.45 and row["walk"]["metres"]>.25,row
                row["file"]=f"{key}-{width}.jpg"
                page.screenshot(path=output/row["file"],quality=93)
            visits.append(row)
            previous=key

    restored()
    walk("thread point thread point cap hem cap hem child cap child rider look rider roof "
         "scan roof scan rider look roof safe rider roof safe thread")
    use("frontline")
    restored()
    page.emulate_media(reduced_motion="reduce")
    for index,label in [(0,"Call train"),(1,"Four"),(0,"Four"),(1,"Orange"),(0,"Call box"),(1,"Send 4"),(1,"17")]:
        expect(buttons[index]).to_have_text(label)
        press(buttons[index])
        if label!="17":
            expect(thread).to_be_hidden()
    expect(clue).to_contain_text("coming home")
    expect(thread).to_be_in_viewport()
    walk("thread cap",still=True)
    use("magnify")
    page.wait_for_function("!visit.zoom")
    walk("child rider roof safe",zoom=False,still=True,previous="cap")
    use("frontline")
    restored()
    walk("thread cap child rider",still=True)
    use("close")
    page.locator("#world").select_option("tokyo")
    use("lobby")
    expect(buttons[0]).to_have_text("Carry mail")
    expect(thread).to_be_hidden()
    page.wait_for_function("window.arena.world==='tokyo'&&!window.scarf&&!window.call")
    use("close")
    page.locator("#world").select_option("yerevan")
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
    (args.output/"waymark.json").write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+"\n").encode())
    print("PASS all 20 links from Explore and via train, touch, keyboard, exit to Coil Market and return.")
