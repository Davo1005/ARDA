"""Visit each scenic landmark from the lobby and exercise its camera, controls and postcard."""

import argparse
import json
import math
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download, image_from_page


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


def expect_scenic_note(page, view):
    expect(page.locator("#inspect-arrival")).to_be_visible()
    expect(page.locator("#inspect-arrival-text")).to_have_text(view["name"] + ". " + view["note"])


def go_to_landmark(page, activate, view):
    button = page.get_by_role("button", name="Scenic view", exact=True)
    expect(button).to_have_attribute("title", view["name"])
    activate(button)
    expect(page.locator("#inspect-view")).to_be_focused()
    expect_scenic_note(page, view)
    page.wait_for_function("""view => {
        const [x,,z,yaw] = scenicFrame.pose;
        const angle = yaw - view.yaw;
        return Math.hypot(x-view.x, z-view.z) < .01 && Math.abs(Math.atan2(Math.sin(angle), Math.cos(angle))) < .01;
    }""", arg=view)
    check_heading(page)
    return page.evaluate("scenicFrame.pose")


def thumbnail(image, scale=1):
    w, h = image.size
    dx, dy = w * (1 - 1 / scale) / 2, h * (1 - 1 / scale) / 2
    return image.resize((96, 64), Image.Resampling.BILINEAR, box=(dx, dy, w - dx, h - dy))


def pixel_error(left, right):
    return sum(ImageStat.Stat(ImageChops.difference(left, right)).mean) / 3


def check_magnifier(page, activate, button, world, name, pose, path):
    expect(button).to_be_in_viewport()
    expect(button).to_have_accessible_name("2× magnifier")
    expect(button).to_have_text("2×")
    expect(button).to_have_attribute("aria-pressed", "false")
    heading = check_heading(page)
    # Save on the same user click, after the magnifier handles it and before the next animation frame.
    button.evaluate("""button => {
        button.addEventListener('click', () => {
            window.wideSource = document.querySelector('#inspect-view').toDataURL();
        }, {capture:true, once:true});
        document.addEventListener('click', function save(event) {
            if (event.target.closest('#inspect-magnify') !== button) return;
            document.removeEventListener('click', save);
            document.querySelector('#inspect-postcard').click();
        });
    }""")
    receipt = download(page, world, name, path, trigger=lambda: activate(button))
    expect(button).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#journal-postcard-label")).to_contain_text(name)
    assert receipt["pose"] == pose == page.evaluate("scenicFrame.pose"), world
    assert check_heading(page) == heading, world

    wide = image_from_page(page.evaluate("wideSource"))
    enlarged = thumbnail(image_from_page(page.evaluate("postcardSource")))
    # A true optical close-up should match a centered half-width/height crop better than neighboring focal lengths.
    errors = {scale: pixel_error(thumbnail(wide, scale), enlarged) for scale in (1, 1.65, 2, 2.4)}
    assert errors[2] < .65 * errors[1] and errors[2] < min(errors[1.65], errors[2.4]), (world, errors)

    activate(button)
    expect(button).to_have_attribute("aria-pressed", "false")
    assert pose == page.evaluate("scenicFrame.pose") and check_heading(page) == heading, world
    restored = image_from_page(page.locator("#inspect-view").evaluate("canvas => canvas.toDataURL()"))
    restored_error = pixel_error(thumbnail(wide), thumbnail(restored))
    assert restored_error < max(3, .25 * errors[1]), (world, restored_error, errors)
    return {"postcard":receipt, "heading":heading, "cropComparison":errors, "restoredError":restored_error}


def hold(page, cdp, code, until, initial):
    if cdp:
        control = page.locator('#inspect-touch [data-key="' + code + '"]')
        expect(control).to_be_in_viewport()
        box = control.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44, (code, box)
        point = {"x":box["x"]+box["width"]/2, "y":box["y"]+box["height"]/2, "id":1}
        cdp.send("Input.dispatchTouchEvent", {"type":"touchStart", "touchPoints":[point]})
    else:
        page.locator("#inspect-view").focus()
        page.keyboard.down(code)
    try:
        reached = page.wait_for_function(until, arg=initial, timeout=6000)
    except PlaywrightTimeout as error:
        raise AssertionError(f"{code} did not reach the requested movement: {page.evaluate('scenicFrame')}") from error
    finally:
        if cdp:
            cdp.send("Input.dispatchTouchEvent", {"type":"touchEnd", "touchPoints":[]})
        else:
            page.keyboard.up(code)
    return reached.json_value()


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
        notes = [view["note"] for view in views.values()]
        assert all(isinstance(note,str) and note.strip() for note in notes) and len(set(notes)) == len(catalog)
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
            magnify = page.locator("#inspect-magnify")
            expect(magnify).to_have_attribute("aria-pressed", "false")
            back_to_spot = page.get_by_role("button", name="Back to my spot")
            expect(back_to_spot).to_be_hidden()
            # Start with the visitor's own heading and zoom, independently of the lobby camera.
            hold(page, cdp, "ArrowLeft", "yaw => Math.abs(scenicFrame.pose[3]-yaw) > .24", frame["pose"][3])
            activate(magnify)
            page.locator("#inspect-scenic").evaluate("""button => button.addEventListener('click',
                () => { window.scenicDeparturePose = scenicFrame.pose.slice(); }, {capture:true, once:true})""")
            first = go_to_landmark(page, activate, view)
            departure = page.evaluate("scenicDeparturePose")
            expect(back_to_spot).to_be_in_viewport()
            assert page.locator("#journal-progress").inner_text() == progress, world

            clue = page.locator("#inspect-arrival")
            if phone and world == "lisbon":
                page.screenshot(path=out/"scenic-note.png")
            activate(page.get_by_role("button", name="Dismiss arrival clue"))
            expect(clue).to_be_hidden()
            zoom = check_magnifier(page, activate, magnify, world, view["name"], first,
                                   postcards/(world+"-magnified.png"))
            expect(clue).to_be_hidden()
            if phone and world == "lisbon":
                page.screenshot(path=out/"scenic-controls.png")
            check_distance = world == "lisbon"
            if check_distance:
                go_to_landmark(page, activate, view)
            activate(magnify)
            movement = 1.35 if check_distance else .2
            hold(page, cdp, "ArrowUp", "([x,z,min]) => Math.hypot(scenicFrame.pose[0]-x, scenicFrame.pose[2]-z) > min",
                 [first[0], first[2], movement])
            moved = page.evaluate("scenicFrame.pose")
            expect(magnify).to_have_attribute("aria-pressed", "true")
            if check_distance:
                expect(clue).to_be_hidden()
                activate(magnify)
                expected = page.evaluate("placeAtCamera()")
                cleared = download(page, world, expected, postcards/(world+"-walked.png"))
                expect(page.locator("#journal-postcard-label")).not_to_contain_text(view["name"])
                hold(page, cdp, "ArrowDown", "([x,z]) => Math.hypot(scenicFrame.pose[0]-x, scenicFrame.pose[2]-z) < .45",
                     [first[0], first[2]])
                walked_back = page.evaluate("scenicFrame.pose")
                expect_scenic_note(page, view)
                assert math.dist((walked_back[0],walked_back[2]),(first[0],first[2])) < .90
                assert abs(math.remainder(walked_back[3]-first[3], math.tau)) < .01
                activate(magnify)
            else:
                # Turn in place at the marker. A slow phone may have stepped outside it before touchEnd.
                go_to_landmark(page, activate, view)
                activate(magnify)

            hold(page, cdp, "ArrowRight", """yaw => {
                const angle = scenicFrame.pose[3]-yaw;
                return Math.abs(Math.atan2(Math.sin(angle), Math.cos(angle))) > .65;
            }""", first[3])
            turned = page.evaluate("scenicFrame.pose")
            turned_heading = check_heading(page)
            expect(clue).to_be_hidden()
            expect(magnify).to_have_attribute("aria-pressed", "true")
            activate(magnify)
            ordinary = page.evaluate("placeAtCamera()")
            after_turn = download(page, world, ordinary, postcards/(world+"-turned.png"))
            expect(page.locator("#journal-postcard-label")).not_to_contain_text(view["name"])
            entered = hold(page, cdp, "ArrowLeft", """yaw => {
                const angle = scenicFrame.pose[3]-yaw;
                return Math.abs(Math.atan2(Math.sin(angle), Math.cos(angle))) < .15 &&
                    !document.querySelector('#inspect-arrival').hidden && scenicFrame.pose.slice();
            }""", first[3])
            expect_scenic_note(page, view)
            rediscovered = page.evaluate("scenicFrame.pose")
            assert entered[:3] == rediscovered[:3] == turned[:3]
            assert abs(math.remainder(entered[3]-first[3], math.tau)) <= math.radians(20)
            # A real touch can continue turning between the observed frame and touchEnd.
            assert abs(math.remainder(rediscovered[3]-first[3], math.tau)) <= math.radians(30)
            photo = download(page, world, view["name"], postcards/(world+".png"))
            expect(page.locator("#journal-postcard-label")).to_contain_text(view["name"])
            activate(magnify)
            returned = go_to_landmark(page, activate, view)
            expect(magnify).to_have_attribute("aria-pressed", "false")
            # Keep the gallery image at the authored camera, independent of the player's steering.
            image_from_page(page.locator("#inspect-view").evaluate("canvas => canvas.toDataURL()")).save(out/(world+".png"))
            record = {"world":world, "name":view["name"], "note":view["note"], "mapRevision":frame["revision"],
                      "discoveryEntryPose":entered, "rediscoveredOnFoot":rediscovered, "dismissedWhileMagnified":True,
                      "lobbyPose":frame["pose"], "landmarkPose":first, "walkedPose":moved,
                      "turnedPose":turned, "resetPose":returned, "scenicPostcard":photo, "afterTurn":after_turn,
                      "magnifier":zoom}
            record["headings"] = {"lobby":lobby_heading, "landmark":expected_heading(first[3]), "afterTurn":turned_heading}
            if world == "reedline-conservatory":
                # Save in the same browser task as the turn. Facing away from
                # the herbarium should immediately drop its scenic caption.
                venue = page.evaluate("placeAtCamera()")
                card = download(page,world,venue,postcards/"reedline-north.png",lambda: page.evaluate("""() => {
                    document.querySelector('#inspect-heading').click();
                    document.querySelector('#inspect-postcard').click();
                }"""))
                assert card["pose"] == [*first[:3], 0] and check_heading(page) == "Facing N"
                expect(clue).to_be_hidden()
                record["northPostcard"] = card
            # Repeated scenic visits keep the first departure, even after movement and dismissing its clue.
            activate(back_to_spot)
            expect(back_to_spot).to_be_hidden()
            expect(magnify).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#inspect-view")).to_be_focused()
            restored = page.evaluate("scenicFrame.pose")
            assert restored[:3] == departure[:3], (world, departure, restored)
            assert abs(math.remainder(restored[3]-departure[3], math.tau)) < 1e-12, (world, departure, restored)
            assert page.locator("#journal-progress").inner_text() == progress
            record["returnedToSpot"] = departure
            go_to_landmark(page, activate, view)
            if check_distance:
                record["afterWalk"] = cleared
                record["walkedBackPose"] = walked_back
                activate(magnify)
                activate(page.locator("#journal-toggle"))
                activate(page.locator('button[data-destination="tokyo"]'))
                page.wait_for_function("scenicFrame.world === 'tokyo' && !document.querySelector('#inspect-postcard').disabled")
                expect(magnify).to_have_attribute("aria-pressed", "false")
                activate(magnify)
                activate(page.locator("#journal-city-return"))
                page.wait_for_function("scenicFrame.world === 'lisbon' && !document.querySelector('#inspect-postcard').disabled")
                expect(magnify).to_have_attribute("aria-pressed", "false")
                expect_scenic_note(page, view)
                expect(back_to_spot).to_be_hidden()
                assert page.evaluate("scenicFrame.pose") == returned
                record["headings"]["afterReturn"] = check_heading(page)
                record["afterReturn"] = download(page, world, view["name"], postcards/(world+"-returned.png"))
            if page.locator("#inspect-place").is_visible():
                activate(magnify)
                # Read synchronously to cover a postcard saved before the next animation frame.
                arrival = page.evaluate("""() => {
                    document.querySelector('#inspect-place').click();
                    return {pose:scenicFrame.pose, entrance:featuredEntrance,
                            heading:document.querySelector('#inspect-heading').textContent.trim()};
                }""")
                expect(magnify).to_have_attribute("aria-pressed", "false")
                expect(back_to_spot).to_be_hidden()
                x, _, z, yaw = arrival["pose"]
                entrance = arrival["entrance"]
                assert abs(x-entrance["x"]) < .01 and abs(z-entrance["z"]) < .01, arrival
                assert abs(math.remainder(yaw-entrance["yaw"], math.tau)) < .01, arrival
                assert arrival["heading"] == expected_heading(yaw), arrival
                record["headings"]["visit"] = arrival["heading"]
                record["visitFrame"] = arrival["pose"]
                if entrance.get("arrivalClue"):
                    expect(clue).to_be_visible()
                    expect(page.locator("#inspect-arrival-text")).to_have_text(entrance["arrivalClue"])
                else:
                    expect(clue).to_be_hidden()
            if check_distance:
                activate(magnify)
                activate(page.locator("#station-walk-toggle"))
                expect(magnify).to_have_attribute("aria-pressed", "false")
            activate(magnify)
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
