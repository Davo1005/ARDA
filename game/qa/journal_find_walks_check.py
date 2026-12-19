"""Check guided-walk discovery, launch, progress and edition handling in the real Explore dialog."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from journal_travel_check import ready


ROUTES = {
    "opal-viaduct": "Detour walk",
    "cinder-library": "Key walk",
    "salt-archive": "Register walk",
    "tideglass-works": "Gauge walk",
    "rain-gardens": "Seed walk",
    "kiln-arcade": "Glaze walk",
    "cloudbell-conservatory": "Overflow walk",
    "harbor": "Quay walk",
    "reedline-conservatory": "Weaver walk",
    "kestrel-cableway": "Carrier walk",
    "saffron-tideworks": "Salt walk",
    "seoul": "Kiln walk",
    "montreal": "Bicycle walk",
    "gyumri": "Courtyard walk",
    "marrakesh": "Dyers’ walk",
    "stockholm": "Ferry walk",
    "tokyo": "Market walk", "rio-de-janeiro": "Rehearsal walk", "melbourne": "Book walk",
    "cape-town": "Harbour walk", "yerevan": "Station walk", "lisbon": "Bakery walk",
}


def check(browser, origin, width, height, output):
    touch = width < 600
    context = browser.new_context(viewport={"width": width, "height": height}, has_touch=touch, is_mobile=touch)
    page = context.new_page()
    errors, layouts = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: layouts.append(req.url) if "/api/arena?" in req.url else None)
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    page.evaluate("""async () => {
        const {ArenaView} = await import('/arena.js');
        const render = ArenaView.prototype.render;
        ArenaView.prototype.render = function(player, ...args) {
            if (this.canvas.id === 'inspect-view') window.walkPose = [player.x,player.y,player.z,player.yaw];
            return render.call(this, player, ...args);
        };
    }""")
    page.locator("#world").select_option("seoul")
    page.locator("#inspect-lobby").click()
    ready(page, "Seoul")
    toggle = page.locator("#journal-toggle")
    panel = page.locator("#field-journal")
    menu = page.locator("#journal-filter")
    back = page.locator("#journal-city-return")
    guide = page.locator("#station-walk")
    stop = page.locator("#station-walk-stop")
    rows = page.locator("#journal-places li")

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

    def action(world):
        return page.locator(f'button[data-walk="{world}"]')

    def photo(name):
        if output:
            page.screenshot(path=output / f"{width}-{name}.png")

    def pose():
        return page.evaluate("walkPose")

    def start(world, city):
        journal("walks")
        activate(action(world))
        ready(page, city)
        expect(guide).to_be_visible()
        expect(page.locator("#inspect-view")).to_be_focused()
        assert not panel.is_visible() and not page.locator("#inspect-arrival").is_visible()

    original = pose()
    journal("all")
    assert rows.count() == 11
    expect(action("seoul")).to_have_accessible_name("Start Kiln walk · Seoul")
    journal("walks")
    labels = rows.locator("strong").all_inner_texts()
    assert len(labels) == len(ROUTES)
    for world, name in ROUTES.items():
        assert action(world).get_attribute("aria-label").startswith("Start " + name)
    assert not page.evaluate("Object.keys(sessionStorage).some(k=>k.endsWith('walk.v1'))")
    assert original == pose()
    photo("journal")
    if touch:
        initial = action("tokyo").evaluate("""b => {
            const {top,bottom,height}=b.getBoundingClientRect(), panel=b.closest('#field-journal').getBoundingClientRect();
            const camera=document.querySelector('#inspect-view').getBoundingClientRect();
            const controls=[...document.querySelectorAll('#inspect-touch button')];
            return {firstButtonFullyVisible:top>=panel.top && bottom<=panel.bottom && height>=44,
                    journalCanvas:Math.round(camera.height), arrowsReachable:controls.every(a=>{
                const r=a.getBoundingClientRect();
                return r.height>=44 && r.top>=camera.bottom && r.bottom<=innerHeight &&
                    a.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
            })};
        }""")
        assert initial["firstButtonFullyVisible"] and initial["journalCanvas"]>=64 and initial["arrowsReachable"], initial
        # The last walk can be brought into view inside the scrolling journal and tapped.
        action("tideglass-works").scroll_into_view_if_needed()
        assert action("tideglass-works").evaluate("""b => {
            const r=b.getBoundingClientRect(), p=b.closest('#field-journal').getBoundingClientRect();
            return r.height>=44 && r.top>=p.top && r.bottom<=p.bottom+1 &&
                b.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
        }""")
        photo("gauge-directory")
    else:
        menu.focus()
        page.keyboard.press("Tab")
        expect(page.locator("#journal-walk-search")).to_be_focused()
        page.keyboard.press("Tab")
        assert page.evaluate("document.activeElement.dataset.walk") == "tokyo"

    search = page.get_by_role("searchbox", name="Find a city, walk or stop")
    search.fill("unlisted checkpoint")
    expect(rows).to_have_count(0)
    expect(page.locator("#journal-empty")).to_have_text("No matching walks.")
    for query, world in [("montreal BICYCLE", "montreal"), ("110 cm gauge", "tideglass-works")]:
        search.fill(query)
        expect(rows).to_have_count(1)
        expect(action(world)).to_be_visible()
        expect(search).to_be_focused()
    photo("search-walk")
    journal("landmarks")
    expect(search).to_be_hidden()
    expect(page.locator("#journal-landmark-search")).to_have_value("")
    journal("walks")
    expect(search).to_have_value("110 cm gauge")
    search.fill("")
    expect(rows).to_have_count(len(ROUTES))

    # A world without a stamp still has a round trip in the directory.
    start("saffron-tideworks", "Saffron Tideworks")
    expect(stop).to_have_text("Stop 1 of 4 · Pan bridge")
    assert back.inner_text() == "Back to Seoul"
    assert page.locator("#journal-progress").inner_text() == "0/11"
    if touch:
        photo("salt-walk")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original and page.locator("#world").input_value() == "seoul"

    start("kestrel-cableway", "Kestrel Cableway")
    expect(stop).to_have_text("Stop 1 of 3 · Carrier window")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("rain-gardens", "Rain Gardens")
    expect(stop).to_have_text("Stop 1 of 4 · Seed packet cabinet")
    photo("seed-walk")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("opal-viaduct", "Opal Viaduct")
    expect(stop).to_have_text("Stop 1 of 4 · Kite chart")
    photo("detour-walk")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("cinder-library", "Cinder Library")
    expect(stop).to_have_text("Stop 1 of 4 · Empty slot")
    photo("key-walk")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("salt-archive", "Salt Archive")
    expect(stop).to_have_text("Stop 1 of 5 · Salt peaks")
    photo("register-walk")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("tideglass-works", "Tideglass Works")
    expect(stop).to_have_text("Stop 1 of 4 · Sea-green float · 60 cm")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("kiln-arcade", "Kiln Arcade")
    expect(stop).to_have_text("Stop 1 of 3 · Stamped greenware")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("cloudbell-conservatory", "Cloudbell Conservatory")
    expect(stop).to_have_text("Stop 1 of 3 · Copper cups")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("harbor", "Harbor")
    expect(stop).to_have_text("Stop 1 of 3 · Torn net")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    start("reedline-conservatory", "Reedline Conservatory")
    expect(stop).to_have_text("Stop 1 of 3 · Hide shutters")
    activate(back)
    ready(page, "Seoul")
    assert pose() == original

    # A visit to the entrance stays a visit, even for a city with a guide.
    journal("all")
    activate(page.locator('button[data-destination="tokyo"]'))
    ready(page, "Tokyo")
    assert not guide.is_visible() and page.locator("#inspect-arrival").is_visible()
    assert not page.evaluate("sessionStorage.getItem('arda.tokyo-market-walk.v1')")
    before_requests = len(layouts)
    start("tokyo", "Tokyo")
    page.wait_for_function("walkPose[0]===39 && walkPose[2]===-12.05")
    assert len(layouts) == before_requests
    tokyo_pose = pose()
    assert back.inner_text() == "Back to Seoul"

    start("yerevan", "Yerevan")
    assert back.inner_text() == "Back to Tokyo"
    if touch:
        sizes = page.evaluate("""() => {
            const r=document.querySelector('#inspect-view').getBoundingClientRect();
            const buttons=[...document.querySelectorAll('#inspect-touch button,#journal-city-return,#station-walk-toggle')];
            return {canvas:Math.round(r.height), reachable:buttons.every(b=>{
                const a=b.getBoundingClientRect();
                return a.height>=44 && a.top>=0 && a.bottom<=innerHeight && a.left>=0 && a.right<=innerWidth &&
                       b.contains(document.elementFromPoint(a.x+a.width/2,a.y+a.height/2));
            })};
        }""")
        assert sizes["canvas"] >= 64 and sizes["reachable"], sizes
        photo("active-guide")
        activate(back)
        ready(page, "Tokyo")
        assert pose() == tokyo_pose and not guide.is_visible()
        assert not errors, errors
        context.close()
        return {"viewport": [width,height], "walks": labels, **initial, **sizes}

    page.keyboard.down("w")
    try:
        expect(stop).to_contain_text("Stop 2", timeout=15000)
    finally:
        page.keyboard.up("w")
    checkpoint_pose = pose()
    journal("walks")
    assert action("yerevan").get_attribute("aria-label").startswith("Resume")
    assert "1/3 stops" in rows.filter(has=action("yerevan")).inner_text()
    before_requests = len(layouts)
    activate(action("yerevan"))
    expect(guide).to_be_visible()
    assert len(layouts) == before_requests and pose() == checkpoint_pose
    activate(back)
    ready(page, "Tokyo")
    assert pose() == tokyo_pose and not guide.is_visible()
    start("yerevan", "Yerevan")
    expect(stop).to_contain_text("Stop 2")
    page.wait_for_function("walkPose[0]===-2 && walkPose[2]===27")
    photo("resumed-checkpoint")

    # Failed loading retains a return point and allows the intended walk to be retried.
    pathname = "**/api/arena?world=cape-town"
    page.route(pathname, lambda req: req.fulfill(status=503, body="Temporarily unavailable"))
    journal("walks")
    activate(action("cape-town"))
    expect(page.locator("#inspect-hint")).to_contain_text("Could not load")
    assert not guide.is_visible() and back.inner_text() == "Back to Yerevan"
    journal("walks")
    expect(action("cape-town")).to_have_accessible_name("Retry Harbour walk · Cape Town")
    page.unroute(pathname)
    activate(action("cape-town"))
    ready(page, "Cape Town")
    expect(guide).to_be_visible()
    assert back.inner_text() == "Back to Yerevan"
    expect(stop).to_contain_text("Market ramp")

    # An older edition can keep its usual Visit while predating the room needed by its walk.
    def without_room(room_id):
        def archived(route):
            response = route.fetch()
            layout = response.json()
            layout["rooms"] = [room for room in layout["rooms"] if room["id"] != room_id]
            route.fulfill(response=response, json=layout)
        return archived

    for world, city, room_id in (("melbourne", "Melbourne", "book-exchange"),
                                 ("kiln-arcade", "Kiln Arcade", "mosaic-setters-workshop"),
                                 ("rain-gardens", "Rain Gardens", "seed-exchange"),
                                 ("montreal", "Montreal", "atelier-du-velo"),
                                 ("cloudbell-conservatory", "Cloudbell Conservatory", "fern-nursery"),
                                 ("tideglass-works", "Tideglass Works", "float-gauging-channel")):
        page.route("**/api/arena?world=" + world, without_room(room_id))
        journal("walks")
        activate(action(world))
        ready(page, city)
        expect(page.locator("#journal-status")).to_contain_text("no guided walk")
        assert not guide.is_visible() and not page.locator("#station-walk-toggle").is_visible()
        journal("walks")
        assert action(world).count() == 0
        journal_city = "Montréal" if world == "montreal" else city
        expect(rows.filter(has_text=journal_city)).to_contain_text("Unavailable in this edition")
        journal("all")
        if world == "melbourne":
            assert page.locator('button[data-destination="melbourne"]').count() == 1
        activate(back)
        ready(page, "Cape Town")

    # A slow answer must not open an obsolete guide or replace the last good return point.
    pending = []
    page.route("**/api/arena?world=rio-de-janeiro", pending.append)
    journal("walks")
    with page.expect_request("**/api/arena?world=rio-de-janeiro"):
        activate(action("rio-de-janeiro"))
    journal("walks")
    activate(action("lisbon"))
    ready(page, "Lisbon")
    expect(guide).to_be_visible()
    pending[0].fulfill(response=pending[0].fetch())
    page.evaluate("() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
    expect(stop).to_contain_text("Market street")
    assert back.inner_text() == "Back to Cape Town"
    assert not page.evaluate("sessionStorage.getItem('arda.rio-rehearsal-walk.v1')")
    assert page.locator("#world").input_value() == "seoul"
    assert page.locator("#journal-progress").inner_text() == "0/11"

    page.unroute("**/api/arena?world=melbourne")
    page.unroute("**/api/arena?world=montreal")
    page.unroute("**/api/arena?world=rio-de-janeiro")
    start("melbourne", "Melbourne")
    expect(stop).to_contain_text("Bookbinder")
    start("rio-de-janeiro", "Rio de Janeiro")
    expect(stop).to_contain_text("Tiled gate")

    start("stockholm", "Stockholm")
    expect(stop).to_have_text("Stop 1 of 3 · Ticket window")
    start("marrakesh", "Marrakesh")
    expect(stop).to_have_text("Stop 1 of 4 · Market arch")
    start("seoul", "Seoul")
    expect(stop).to_have_text("Stop 1 of 4 · Paper hall")
    start("montreal", "Montreal")
    photo("bicycle-walk")
    expect(stop).to_have_text("Stop 1 of 4 · Market aisle")
    start("gyumri", "Gyumri")
    expect(stop).to_have_text("Stop 1 of 3 · Carriage arch")

    # Re-open with a completed route from this browser session.
    page.reload(wait_until="domcontentloaded")
    page.evaluate("sessionStorage.setItem('arda.tokyo-market-walk.v1','3')")
    if page.locator("#arda-intro-skip").is_visible():
        page.locator("#arda-intro-skip").click()
    page.locator("#world").select_option("tokyo")
    page.locator("#inspect-lobby").click()
    ready(page, "Tokyo")
    journal("walks")
    expect(action("tokyo")).to_have_accessible_name("Repeat Market walk · Tokyo")
    assert page.evaluate("sessionStorage.getItem('arda.tokyo-market-walk.v1')") == "3"
    activate(action("tokyo"))
    expect(stop).to_contain_text("Stop 1")
    assert page.evaluate("sessionStorage.getItem('arda.tokyo-market-walk.v1')") == "0"
    assert not errors, errors
    context.close()
    return {"viewport": [width,height], "walks": labels, "visitedCheckpoint": checkpoint_pose,
            "resumeAnchor": [-2,27], "restoredTokyoPose": tokyo_pose, "sameCityRequests": 0,
            "verified": ["explicit launch", "repeat", "retry", "stale response", "missing room", "unchanged stamps and lobby"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    if args.evidence:
        args.evidence.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel=args.channel, args=["--enable-unsafe-swiftshader"]) as browser:
            results = [check(browser,args.origin,w,h,args.evidence) for w,h in [(1080,780),(320,568),(390,844)]]
    receipt = json.dumps(results, indent=2, ensure_ascii=False)
    if args.evidence:
        (args.evidence / "receipt.json").write_text(receipt+"\n", encoding="utf-8")
    print("PASS journal guided walks at desktop and both portrait sizes")
