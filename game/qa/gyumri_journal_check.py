"""Upgrade a real ten-stamp journal and visit the new workshop using normal Explore controls."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from journal_find_walks_check import ROUTES
from journal_travel_check import ready


OLD_ROOMS = {
    "tokyo":"lantern-court", "rio-de-janeiro":"patio-do-choro", "stockholm":"chartmakers-pavilion",
    "seoul":"moon-jar-studio", "melbourne":"feather-letterpress-floor", "cape-town":"harbour-sail-repair-loft",
    "montreal":"atelier-du-velo", "marrakesh":"indigo-dye-court", "yerevan":"station-clockmakers-room",
    "lisbon":"miradouro-do-ascensor",
}


def check(browser, origin, evidence, width, height):
    touch = width < 600
    context = browser.new_context(viewport={"width":width,"height":height},is_mobile=touch,has_touch=touch)
    page = context.new_page()
    cdp = context.new_cdp_session(page) if touch else None
    errors = []
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.goto(origin,wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    page.evaluate("""async rooms=>{
        for(const [world,room] of Object.entries(rooms))
            localStorage.setItem('arda.field-journal.v1.'+world+'.'+room,'stamped');
        const {SoloCamera}=await import('/solo-camera.js'), step=SoloCamera.prototype.step;
        SoloCamera.prototype.step=function(...args){
            const p=step.apply(this,args); window.feet=[p.x,p.y,p.z,p.yaw]; return p;
        };
    }""",OLD_ROOMS)
    page.locator("#world").select_option("yerevan")
    lobby=page.locator("#inspect-lobby")
    toggle=page.locator("#journal-toggle")
    panel=page.locator("#field-journal")
    menu=page.locator("#journal-filter")
    progress=page.locator("#journal-progress")

    def activate(control):
        if touch:
            control.tap()
        else:
            control.focus()
            page.keyboard.press("Enter")

    def journal(kind):
        if not panel.is_visible():
            activate(toggle)
        menu.select_option(kind)

    def move(key,touch_name,predicate,arg=None):
        if touch:
            box=page.get_by_role("button",name=touch_name,exact=True).bounding_box()
            point={"x":box["x"]+box["width"]/2,"y":box["y"]+box["height"]/2}
            cdp.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[point]})
        else:
            page.locator("#inspect-view").focus()
            page.keyboard.down(key)
        try:
            page.wait_for_function(predicate,arg=arg,timeout=12000)
        finally:
            if touch:
                cdp.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
            else:
                page.keyboard.up(key)
        page.wait_for_timeout(150)

    activate(lobby)
    ready(page,"Yerevan")
    activate(page.locator("#inspect-place"))
    page.evaluate("() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
    before=page.evaluate("feet")
    move("ArrowRight","Turn right","p=>Math.abs(feet[3]-p[3])>.33",before)
    move("s","Walk backward","p=>Math.hypot(feet[0]-p[0],feet[2]-p[2])>.4",before)
    original=page.evaluate("feet")
    journal("album")
    expect(progress).to_have_text("10/11")
    assert page.locator("#journal-places img").count()==10
    journal("walks")
    walk_count = page.locator("button[data-walk]").count()
    assert walk_count == len(ROUTES)
    expect(page.locator('button[data-walk="gyumri"]')).to_have_accessible_name("Start Courtyard walk · Gyumri")
    journal("remaining")
    rows=page.locator("#journal-places li")
    assert rows.count()==1
    expect(rows).to_contain_text("Gyumri Pottery Workshop")
    if evidence:
        page.screenshot(path=evidence/f"{width}-remaining.png")
    activate(page.locator('button[data-destination="gyumri"]'))
    ready(page,"Gyumri")
    expect(progress).to_have_text("10/11")
    expect(page.locator("#inspect-arrival-text")).to_contain_text("potter’s wheel")
    activate(page.get_by_role("button",name="Dismiss arrival clue"))
    move("w","Walk forward","feet[2]>-2.4")
    move("ArrowRight","Turn right","feet[3]>.59")
    move("w","Walk forward","localStorage.getItem('arda.field-journal.v1.gyumri.gyumri-pottery')==='stamped'")
    expect(progress).to_have_text("11/11")
    expect(page.locator("#journal-status")).to_have_text("Stamp earned · Gyumri Pottery Workshop")
    earned=page.evaluate("feet")
    journal("album")
    expect(rows).to_have_count(11)
    photo=page.locator('#journal-places img[src$="/gyumri.webp"]')
    photo.scroll_into_view_if_needed()
    photo.evaluate("i=>i.decode()")
    assert photo.evaluate("i=>[i.naturalWidth,i.naturalHeight]")==[552,260]
    if evidence:
        page.screenshot(path=evidence/f"{width}-gyumri-album.png")
    journal("remaining")
    assert not rows.count()
    activate(page.locator("#journal-city-return"))
    ready(page,"Yerevan")
    assert page.evaluate("feet")==original
    expect(progress).to_have_text("11/11")
    expect(page.locator("#inspect-view")).to_be_focused()
    assert page.locator("#world").input_value()=="yerevan"
    activate(page.locator("#inspect-close"))
    page.reload(wait_until="domcontentloaded")
    if page.locator("#arda-intro-skip").is_visible():
        page.locator("#arda-intro-skip").click()
    activate(lobby)
    expect(progress).to_have_text("11/11")
    assert not errors, errors
    context.close()
    return {"input":"touch" if touch else "keyboard","viewport":[width,height],"originalStamps":10,
            "afterReload":11,"walks":walk_count,"returnedYerevanPose":original,"gyumriStampPose":earned,
            "albumPhoto":[552,260]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel")
    parser.add_argument("--evidence",type=Path)
    args=parser.parse_args()
    if args.evidence:
        args.evidence.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        with pw.chromium.launch(channel=args.channel,args=["--enable-unsafe-swiftshader"]) as browser:
            results=[check(browser,args.origin,args.evidence,w,h) for w,h in [(960,720),(320,568),(390,844)]]
    if args.evidence:
        (args.evidence/"stamp-upgrade.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
    print("PASS ten-stamp profiles, Gyumri workshop travel, guided walks, album and exact Yerevan return")
