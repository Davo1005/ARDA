"""Travel to each photographed landmark through the journal and return to the departure view."""
import argparse
import json
import math
import tempfile
import unicodedata
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download
from world_scenic_check import expect_scenic_note, observe


def check(browser, origin, folder, touch):
    viewport = {"width":320, "height":568} if touch else {"width":1080, "height":760}
    context = browser.new_context(viewport=viewport, is_mobile=touch, has_touch=touch, accept_downloads=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin + "/?world=kiln-arcade", wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    observe(page)
    worlds = {row["key"]:row["name"] for row in page.request.get(origin+"/api/worlds").json()["worlds"]}
    views = page.evaluate("""async () => ({
        ...(await import('/assets/worlds/arena-scenic-views.js')).arenaScenicViews,
        ...(await import('/assets/worlds/city-scenic-views.js')).cityScenicViews
    })""")
    assert views.keys() == worlds.keys() and len(views) == 24

    def activate(button):
        if touch:
            button.tap()
        else:
            button.focus()
            page.keyboard.press("Enter")

    def ready(world):
        page.wait_for_function("""key => window.scenicFrame?.world === key &&
            !document.querySelector('#inspect-postcard').disabled""", arg=world)

    search = page.get_by_role("searchbox", name="Find a city or landmark")

    def directory():
        activate(page.locator("#journal-toggle"))
        page.locator("#journal-filter").select_option("landmarks")
        search.fill("")
        expect(page.locator("button[data-landmark]")).to_have_count(len(views))

    activate(page.locator("#inspect-lobby"))
    ready("kiln-arcade")
    activate(page.locator("#inspect-place"))
    activate(page.locator("#inspect-magnify"))
    base_pose = page.evaluate("scenicFrame.pose")
    cards = []
    folder.mkdir(parents=True, exist_ok=True)
    for index, (world, landmark) in enumerate(views.items()):
        directory()
        if index == 0:
            first = page.locator("button[data-landmark]").first
            first.scroll_into_view_if_needed()
            first.locator("img").evaluate("i=>i.decode()")
            page.screenshot(path=folder/"directory.png")
            search.fill("not a place in the journal")
            expect(page.locator("#journal-empty")).to_have_text("No matching landmarks.")
            expect(page.locator("button[data-landmark]")).to_have_count(0)
            page.locator("#journal-filter").select_option("walks")
            expect(search).to_be_hidden()
            page.locator("#journal-filter").select_option("landmarks")
            search.fill("")
            expect(page.locator("button[data-landmark]")).to_have_count(len(views))
        search.fill(landmark["note"])
        clue = page.locator(f'button[data-landmark="{world}"] p')
        expect(clue).to_have_text(landmark["note"])
        expect(page.locator("button[data-landmark]")).to_have_count(1)
        if world == "yerevan":
            search.fill("eight spokes")
            expect(clue).to_be_visible()
            clue.scroll_into_view_if_needed()
            page.screenshot(path=folder/"clue.png")
        # Players can omit accents and mix words from the landmark and city in either order.
        parts = [landmark["name"].split()[-1], worlds[world]]
        query = unicodedata.normalize("NFD", "  ".join(parts).upper())
        query = "".join(c for c in query if not unicodedata.combining(c)).replace("’", "'")
        search.fill(query)
        expect(search).to_be_focused()
        expect(page.locator("button[data-landmark]")).to_have_count(1)
        if world == "montreal":
            page.locator("button[data-landmark] img").evaluate("i=>i.decode()")
            page.screenshot(path=folder/"montreal-search.png")
        button = page.locator(f'button[data-landmark="{world}"]')
        expect(button).to_have_accessible_name("Visit "+landmark["name"]+" · "+worlds[world])
        button.scroll_into_view_if_needed()
        assert button.locator("img").evaluate("async i=>{await i.decode();return i.naturalWidth===320&&i.naturalHeight===192}")
        assert button.evaluate("""b=>{const r=b.getBoundingClientRect();return r.height>=44 &&
            b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}""")
        activate(button)
        ready(world)
        expect(page.locator("#inspect-view")).to_be_focused()
        expect_scenic_note(page,landmark)
        pose = page.evaluate("scenicFrame.pose")
        assert math.dist([pose[0],pose[2]], [landmark["x"],landmark["z"]]) < .001
        assert abs(math.remainder(pose[3]-landmark["yaw"],math.tau)) < .001
        expect(page.locator("#inspect-magnify")).to_have_attribute("aria-pressed","false")
        cards.append(download(page, world, landmark["name"], folder/(world+".png"),
                              lambda: activate(page.locator("#inspect-postcard"))))
        back = "#inspect-scenic-return" if world=="kiln-arcade" else "#journal-city-return"
        activate(page.locator(back))
        ready("kiln-arcade")
        expect(page.locator("#inspect-magnify")).to_have_attribute("aria-pressed","true")
        assert page.evaluate("scenicFrame.pose") == base_pose
        assert page.locator("#world").input_value() == "kiln-arcade"
    assert not errors
    result = {"viewport":viewport,"worlds":cards,"departure":base_pose,"searchedCityAndLandmark":len(cards),"searchedClues":len(cards),"returnedWithOriginalLens":True,"browserErrors":errors}
    (folder/"results.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    context.close()
    print(f"PASS {viewport['width']}px: all 24 landmark images, arrivals, PNG captions and camera returns",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel", default="chrome")
    parser.add_argument("--device", choices=["desktop","phone","both"], default="both")
    parser.add_argument("--evidence",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        with pw.chromium.launch(channel=args.channel,args=["--enable-unsafe-swiftshader"]) as browser:
            for device in (["desktop","phone"] if args.device=="both" else [args.device]):
                check(browser,args.origin.rstrip("/"),(args.evidence or Path(tmp))/device,device=="phone")
