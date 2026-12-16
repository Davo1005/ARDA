"""Visit each scenic landmark from the lobby and exercise its camera, controls and postcard."""

import argparse
import json
import math
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download


def observe(page):
    page.evaluate("""async () => {
        const {ArenaView} = await import('/arena.js');
        const {locatePostcardPlaces} = await import('/postcard-places.js');
        const render = ArenaView.prototype.render;
        ArenaView.prototype.render = function(player, ...args) {
            const result = render.call(this, player, ...args);
            if (this.canvas.id === 'inspect-view') {
                window.scenicFrame = {
                    world:this.world, revision:this.layout.mapRevision, software:!!this.software,
                    pose:[player.x, player.y, player.z, player.yaw]
                };
                window.featuredEntrance = this.scene?.explorePlace;
                window.placeAtCamera = () => locatePostcardPlaces(this.layout, this.scene?.explorePlace)(player) ?? null;
            }
            return result;
        };
        const text = CanvasRenderingContext2D.prototype.fillText;
        CanvasRenderingContext2D.prototype.fillText = function(label, x, y, ...args) {
            if (!this.canvas.isConnected) (this.canvas.capturedCaption ??= []).push([label, y]);
            return text.call(this, label, x, y, ...args);
        };
        const blob = HTMLCanvasElement.prototype.toBlob;
        HTMLCanvasElement.prototype.toBlob = function(...args) {
            if (this.capturedCaption) window.postcardText = this.capturedCaption;
            return blob.apply(this, args);
        };
        document.addEventListener('click', event => {
            if (event.target.id === 'inspect-postcard') {
                window.postcardCapturedPose = window.scenicFrame.pose;
                window.postcardSource = document.querySelector('#inspect-view').toDataURL();
                window.postcardText = [];
            }
        }, true);
    }""")


def expected_heading(yaw):
    directions = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
    sector = math.floor(yaw / (math.pi / 4) + .5) % len(directions)
    return "Facing " + directions[sector]


def check_heading(page):
    label = page.locator("#inspect-heading")
    expect(label).to_be_in_viewport()
    yaw, text = label.evaluate("label => [window.scenicFrame.pose[3], label.textContent.trim()]")
    assert text == expected_heading(yaw), (yaw, text)
    return text


def go_to_landmark(page, activate, view):
    button = page.get_by_role("button", name="Scenic view", exact=True)
    expect(button).to_have_attribute("title", view["name"])
    activate(button)
    expect(page.locator("#inspect-view")).to_be_focused()
    expect(page.locator("#inspect-arrival-text")).to_contain_text(view["name"])
    page.wait_for_function("""view => {
        const [x,,z,yaw] = scenicFrame.pose;
        const angle = yaw - view.yaw;
        return Math.hypot(x-view.x, z-view.z) < .01 && Math.abs(Math.atan2(Math.sin(angle), Math.cos(angle))) < .01;
    }""", arg=view)
    check_heading(page)
    return page.evaluate("scenicFrame.pose")


def hold(page, cdp, code, until, initial):
    if cdp:
        control = page.locator('#inspect-touch [data-key="' + code + '"]')
        expect(control).to_be_in_viewport()
        box = control.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44, (code, box)
        point = {"x":box["x"]+box["width"]/2, "y":box["y"]+box["height"]/2, "id":1}
        cdp.send("Input.dispatchTouchEvent", {"type":"touchStart", "touchPoints":[point]})
    else:
        page.keyboard.down(code)
    try:
        page.wait_for_function(until, arg=initial, timeout=6000)
    except PlaywrightTimeout as error:
        raise AssertionError(f"{code} did not reach the requested movement: {page.evaluate('scenicFrame')}") from error
    finally:
        if cdp:
            cdp.send("Input.dispatchTouchEvent", {"type":"touchEnd", "touchPoints":[]})
        else:
            page.keyboard.up(code)


def check(browser, origin, out, mode, phone=False, only_world=None):
    viewport = {"width":390, "height":844} if phone else {"width":910, "height":650}
    context = browser.new_context(viewport=viewport, has_touch=phone, is_mobile=phone, accept_downloads=True)
    try:
        page = context.new_page()
        cdp = context.new_cdp_session(page) if phone else None
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda response: errors.append(f"{response.status} {response.url}")
                if response.status >= 400 and ("/assets/" in response.url or "/api/arena" in response.url) else None)
        def activate(locator):
            locator.tap() if phone else locator.click()

        page.goto(origin, wait_until="domcontentloaded")
        activate(page.locator("#arda-intro-skip"))
        observe(page)
        catalog = {entry["key"]:entry for entry in page.request.get(origin+"/api/worlds").json()["worlds"]}
        cities = page.request.get(origin+"/assets/cities.json").json()
        views = page.evaluate("""async () => {
            const {cityScenicViews} = await import('/assets/worlds/city-scenic-views.js');
            const {arenaScenicViews} = await import('/assets/worlds/arena-scenic-views.js');
            return {...cityScenicViews, ...arenaScenicViews};
        }""")
        assert sorted(views) == sorted(catalog) and len(catalog) == 24
        assert len({view["name"] for view in views.values()}) == len(catalog)
        select = page.locator("#world")
        expect(select).to_be_enabled()
        choices = page.locator("#world option")
        assert set(choices.evaluate_all("options => options.map(o => o.value)")) == set(cities)
        activate(page.locator("#world-archive"))
        assert set(choices.evaluate_all("options => options.map(o => o.value)")) == set(catalog)

        records = []
        postcards = out/"postcards"
        postcards.mkdir(parents=True, exist_ok=True)
        worlds = list(catalog)
        if only_world:
            assert only_world in catalog, only_world
            worlds = [only_world]
        for world in worlds:
            select.select_option(world)
            activate(page.locator("#inspect-lobby"))
            page.wait_for_function("""world => window.scenicFrame?.world === world &&
                    !document.querySelector('#inspect-postcard').disabled""", arg=world)
            frame = page.evaluate("scenicFrame")
            assert frame["revision"] == catalog[world]["mapRevision"], world
            assert frame["software"] == (mode == "software"), world
            lobby_heading = check_heading(page)
            view = views[world]
            progress = page.locator("#journal-progress").inner_text()
            first = go_to_landmark(page, activate, view)
            assert page.locator("#journal-progress").inner_text() == progress, world

            if phone and world == "lisbon":
                page.screenshot(path=out/"scenic-controls.png")
            check_distance = world == "lisbon"
            movement = 1.35 if check_distance else .2
            hold(page, cdp, "ArrowUp", "([x,z,min]) => Math.hypot(scenicFrame.pose[0]-x, scenicFrame.pose[2]-z) > min",
                 [first[0], first[2], movement])
            moved = page.evaluate("scenicFrame.pose")
            if check_distance:
                expected = page.evaluate("placeAtCamera()")
                cleared = download(page, world, expected, postcards/(world+"-walked.png"))
                expect(page.locator("#journal-postcard-label")).not_to_contain_text(view["name"])
                go_to_landmark(page, activate, view)

            hold(page, cdp, "ArrowRight", """yaw => {
                const angle = scenicFrame.pose[3]-yaw;
                return Math.abs(Math.atan2(Math.sin(angle), Math.cos(angle))) > .65;
            }""", first[3])
            turned = page.evaluate("scenicFrame.pose")
            turned_heading = check_heading(page)
            ordinary = page.evaluate("placeAtCamera()")
            after_turn = download(page, world, ordinary, postcards/(world+"-turned.png"))
            expect(page.locator("#journal-postcard-label")).not_to_contain_text(view["name"])
            returned = go_to_landmark(page, activate, view)
            photo = download(page, world, view["name"], postcards/(world+".png"))
            expect(page.locator("#journal-postcard-label")).to_contain_text(view["name"])
            with Image.open(postcards/(world+".png")) as image:
                w, h = photo["frame"]
                image.crop((0, 0, w, h)).save(out/(world+".png"))
            record = {"world":world, "name":view["name"], "mapRevision":frame["revision"],
                      "lobbyPose":frame["pose"], "landmarkPose":first, "walkedPose":moved,
                      "turnedPose":turned, "resetPose":returned, "scenicPostcard":photo, "afterTurn":after_turn}
            record["headings"] = {"lobby":lobby_heading, "landmark":expected_heading(first[3]), "afterTurn":turned_heading}
            if check_distance:
                record["afterWalk"] = cleared
                activate(page.locator("#journal-toggle"))
                activate(page.locator('button[data-destination="tokyo"]'))
                page.wait_for_function("scenicFrame.world === 'tokyo' && !document.querySelector('#inspect-postcard').disabled")
                activate(page.locator("#journal-city-return"))
                page.wait_for_function("scenicFrame.world === 'lisbon' && !document.querySelector('#inspect-postcard').disabled")
                expect(page.locator("#inspect-arrival-text")).to_contain_text(view["name"])
                assert page.evaluate("scenicFrame.pose") == returned
                record["headings"]["afterReturn"] = check_heading(page)
                record["afterReturn"] = download(page, world, view["name"], postcards/(world+"-returned.png"))
            if page.locator("#inspect-place").is_visible():
                # Read synchronously to cover a postcard saved before the next animation frame.
                arrival = page.evaluate("""() => {
                    document.querySelector('#inspect-place').click();
                    return {pose:scenicFrame.pose, entrance:featuredEntrance,
                            heading:document.querySelector('#inspect-heading').textContent.trim()};
                }""")
                x, _, z, yaw = arrival["pose"]
                entrance = arrival["entrance"]
                assert abs(x-entrance["x"]) < .01 and abs(z-entrance["z"]) < .01, arrival
                assert abs(math.remainder(yaw-entrance["yaw"], math.tau)) < .01, arrival
                assert arrival["heading"] == expected_heading(yaw), arrival
                record["headings"]["visit"] = arrival["heading"]
                record["visitFrame"] = arrival["pose"]
            records.append(record)
            activate(page.locator("#inspect-close"))
            expect(page.locator("#inspect-panel")).to_be_hidden()
            assert not errors, (world, errors)
            print(f"PASS {out.name}: {world} · {view['name']}", flush=True)
        (out/"results.json").write_text(json.dumps({"mode":mode, "viewport":viewport, "touch":phone,
                "worlds":records, "browserErrors":errors}, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    finally:
        context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel", help="Installed Chromium channel, e.g. chrome")
    parser.add_argument("--renderer", choices=["normal", "software", "both"], default="both")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--world", help="Recheck a single world on desktop and phone")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as playwright:
        folder = args.evidence or Path(temp)
        for mode in (["normal", "software"] if args.renderer == "both" else [args.renderer]):
            flag = "--disable-webgl" if mode == "software" else "--enable-unsafe-swiftshader"
            with playwright.chromium.launch(channel=args.channel, args=[flag]) as browser:
                check(browser, args.origin, folder/mode, mode, only_world=args.world)
                check(browser, args.origin, folder/(mode+"-phone"), mode, phone=True, only_world=args.world)
