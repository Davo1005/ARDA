"""Follow a city walk with its on-screen directions on desktop and phone."""
import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import sync_playwright


WALKS = {
    "opal-viaduct": {
        "label": "Detour walk", "start": [0, -23], "first_floor": 0, "journal_city": "Opal Viaduct",
        "stops": [("Kite chart", [4.37, -19.84]), ("Hall post", [.9, -8.38]),
                  ("Kite ticket", [.65, 0]), ("Broken rail", [-.65, 5.5])],
    },
    "cinder-library": {
        "label": "Key walk", "start": [4, -31], "first_floor": 0, "journal_city": "Cinder Library",
        "stops": [("Empty slot", [4, -24.58]), ("Paper moth", [6.9, -24.58]),
                  ("Diamond key", [11.6, -20.9]), ("Starling", [12.54, -5.86])],
    },
    "salt-archive": {
        "label": "Register walk", "start": [14.661, -21.4], "first_floor": 0, "journal_city": "Salt Archive",
        "stops": [("Salt peaks", [14.661, -15.86]), ("Paper drawer", [30.4, -11.41]),
                  ("Dish reader", [35.5, 12.5]), ("Missing record", [13.108, 18.192]),
                  ("Core Gallery", [6.6, 20.75])],
    },
    "tideglass-works": {
        "label": "Gauge walk", "start": [-26.1, -30.5], "first_floor": 0, "third_floor": .24,
        "journal_city": "Tideglass Works",
        "stops": [("Sea-green float · 60 cm", [-28.89, -26.1]), ("Amber float · 110 cm", [-22.79, -25.63]),
                  ("Timber crossing", [-26.1, -20.5]), ("Float Hall", [-6, -8.4])],
    },
    "rain-gardens": {
        "label": "Seed walk", "start": [23, 15], "first_floor": 0, "journal_city": "Rain Gardens",
        "stops": [("Seed packet cabinet", [27.75, 14.92]), ("Calendula · one mark", [29.12, 10.84]),
                  ("Cornflower · two marks", [29.16, 14.68]), ("Cosmos · three marks", [28.95, 19.07])],
    },
    "kiln-arcade": {
        "label": "Glaze walk", "start": [12, 18], "first_floor": 0, "journal_city": "Kiln Arcade",
        "stops": [("Stamped greenware", [14, 19.35]), ("Fired glaze samples", [18.65, 22.31]),
                  ("Left mosaic workboard", [25.61, 21.72])],
    },
    "cloudbell-conservatory": {
        "label": "Overflow walk", "start": [21.8, 13.5], "first_floor": 0,
        "stops": [("Copper cups", [18.65, 19.05]), ("Trough overflow", [16.12, 28.65]),
                  ("Propagation bench", [10.89, 25.75])],
        "journal_city": "Cloudbell Conservatory",
    },
    "harbor": {
        "label": "Quay walk", "start": [10, -5.4], "first_floor": 0, "third_floor": .54, "journal_city": "Harbor",
        "stops": [("Torn net", [11.55, -1.60]), ("North gangway", [2.42, -7.85]),
                  ("Tide staff", [3.05, -13.58])],
    },
    "reedline-conservatory": {
        "label": "Weaver walk", "start": [7.8, 32.8], "first_floor": 0,
        "stops": [("Hide shutters", [7.8, 39.1]), ("Garden gate", [-12.18, 28.72]),
                  ("Unfinished mat", [-16.22, 28.70])],
    },
    "kestrel-cableway": {
        "label": "Carrier walk", "start": [28.1, 9.2], "first_floor": .24,
        "stops": [("Carrier window", [28.1, 14.2]), ("Dispatch doorway", [28.1, 23.65]),
                  ("Valley station model", [25.95, 25.86])],
    },
    "saffron-tideworks": {
        "label": "Salt walk", "start": [-43, -12], "first_floor": 2,
        "stops": [("Pan bridge", [-30.5, -12]), ("Grading screens", [-17.38, -3.75]),
                  ("Salt trays", [-14.76, -3.75]), ("Tide gauge", [-4, 4])],
    },
    "seoul": {
        "label": "Kiln walk", "start": [-3.5, -9],
        "stops": [("Paper hall", [-3.5, 1]), ("Moon-jar studio", [-16.35, 5.85]),
                  ("Drying rack", [-15.9, 8.8]), ("Kiln courtyard", [-15.7, 13])],
    },
    "montreal": {
        "label": "Bicycle walk", "start": [-3, -2], "journal_city": "Montréal",
        "stops": [("Market aisle", [7, 0]), ("Workshop lane", [22.15, 3]),
                  ("Repair stand", [22.55, 10.5]), ("Delivery yard", [19.8, 18.6])],
    },
    "gyumri": {
        "label": "Courtyard walk", "start": [-5, -8],
        "stops": [("Carriage arch", [0,-8]), ("Potter’s wheel", [9.8,.3]), ("Apricot courtyard", [12,9.5])],
    },
    "marrakesh": {
        "label": "Dyers’ walk", "start": [20.9, 5.7],
        "stops": [("Market arch", [23.5, -2.4]), ("Hanging indigo", [23.05, -6.48]),
                  ("Dye vats", [22.5, -8.3]), ("Service lane", [22.5, -15.4])],
    },
    "stockholm": {
        "label": "Ferry walk", "start": [-10, -21.8],
        "stops": [("Ticket window", [-14.85, -17.85]), ("Waiting porch", [-14.78, -13.65]), ("Chart table", [-6.8, -6.3])],
    },
    "cape-town": {
        "label": "Harbour walk", "start": [0, -2.8], "journal_city": "Cape Town",
        "stops": [("Market ramp", [-13.3, -8.9]), ("Stitched sail", [-18.05, -14.55]), ("Quay landing", [-20.88, -25.3])],
        "second_floor": 1.6,
    },
    "lisbon": {
        "label": "Bakery walk", "start": [-3, -20],
        "stops": [("Market street", [18, -8.1]), ("Bread counter", [25.55, -7.92]), ("Delivery lane", [22.2, 6.15])],
    },
    "rio-de-janeiro": {
        "label": "Rehearsal walk", "start": [-26.4, -15.7],
        "stops": [("Tiled gate", [-22.4, -5.23]), ("Band’s chairs", [-23.86, -3.65]), ("Music stand", [-23.54, -.60])],
    },
    "melbourne": {
        "label": "Book walk", "start": [-14, 20.2],
        "stops": [("Bookbinder’s workroom", [-19.15, 24]), ("Tram Lane Book Exchange", [-21.55, 3.35]), ("Green tram stop", [-22.05, -18.5])],
    },
    "yerevan": {
        "label": "Station walk", "start": [-2, 12],
        "stops": [("Platform exit", [-2, 27]), ("Clockmaker’s bench", [-15.85, 32.55]), ("Potters’ lane", [-37.1, 57.15])],
    },
    "tokyo": {
        "label": "Market walk", "start": [39, -12.05],
        "stops": [("Fish counter", [37.85, -4.4]), ("Indigo curtains", [48.75, -1.52]), ("Soba kitchen", [48.75, -5.05])],
    },
}


def check(browser, origin, evidence, world="yerevan", phone=False):
    route = WALKS[world]
    stops = route["stops"]
    names = [name for name, _ in stops]
    labels = [f"Stop {i} of {len(stops)} · {name}" for i, name in enumerate(names, start=1)]
    labels.append(route["label"] + " complete")
    viewport = {"width": 320, "height": 568} if phone else {"width": 1120, "height": 790}
    if world == "kiln-arcade" and not phone:
        viewport = {"width": 900, "height": 690}
    page = browser.new_page(viewport=viewport, is_mobile=phone, has_touch=phone)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    def select_world(key):
        page.locator("#world option").first.wait_for(state="attached")
        if not page.locator(f'#world option[value="{key}"]').count():
            page.locator("#world-archive").click()
        page.locator("#world").select_option(key)

    select_world(world)
    # Read the resulting feet position without changing camera motion or timing.
    page.evaluate("""async () => {
      const {SoloCamera} = await import('/solo-camera.js');
      const step = SoloCamera.prototype.step;
      SoloCamera.prototype.step = function(...args) {
        const pose = step.apply(this, args);
        window.walkFeet = [pose.x, pose.y, pose.z];
        window.walkYaw = pose.yaw;
        return pose;
      };
    }""")
    toggle = page.locator("#station-walk-toggle")
    panel = page.locator("#station-walk")
    title = page.locator("#station-walk-stop")
    lobby = page.locator("#inspect-lobby")
    positions = []
    touch = page.context.new_cdp_session(page) if phone else None

    def feet():
        return page.evaluate("walkFeet")

    def activate(control):
        if phone:
            control.tap()
        else:
            control.focus()
            page.keyboard.press("Enter")

    def open_walk():
        activate(toggle)
        assert panel.is_visible()
        assert page.locator("#inspect-view").evaluate("node => node === document.activeElement")
        page.wait_for_function("document.querySelector('#station-walk-bearing').hasAttribute('aria-label')")

    checked_clues = set()

    def check_phone_layout():
        # The long lane directions and journal stamp share the screen with the movement controls.
        assert page.locator("#inspect-panel").evaluate("""dialog => {
            const edge = dialog.getBoundingClientRect();
            const controls = [...dialog.querySelectorAll('#inspect-touch button')];
            return dialog.scrollHeight <= dialog.clientHeight + 1 &&
                dialog.querySelector('#inspect-hint').getBoundingClientRect().bottom <= edge.bottom &&
                dialog.querySelector('#inspect-view').getBoundingClientRect().height >= 64 &&
                controls.length === 4 && controls.every(b => {
                    const r = b.getBoundingClientRect();
                    return r.width >= 44 && r.height >= 44 && r.bottom <= edge.bottom &&
                        b.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
                });
        }"""), panel.evaluate("""e => ({
            stop:e.querySelector('strong').textContent, clue:e.querySelector('#station-walk-clue').textContent,
            dialog:[e.parentNode.clientHeight, e.parentNode.scrollHeight, e.parentNode.scrollTop],
            camera:document.querySelector('#inspect-view').getBoundingClientRect().toJSON(),
            hint:document.querySelector('#inspect-hint').getBoundingClientRect().toJSON(),
            controls:[...document.querySelectorAll('#inspect-touch button')].map(b => {
                const r=b.getBoundingClientRect();
                return [b.ariaLabel,r.bottom,document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.tagName];
            })
        })""")

    def follow_touch(heading):
        # Steer with the same four buttons offered to a portrait visitor.
        angle = heading["angle"]
        backward = abs(angle) > 90
        if backward:
            angle -= math.copysign(180, angle)
        if abs(angle) > 13:
            key = "ArrowRight" if angle > 0 else "ArrowLeft"
            duration = min(420, max(125, abs(angle) * 6.5))
        else:
            key = "ArrowDown" if backward else "ArrowUp"
            duration = min(320, max(125, heading["metres"] * 95))
        button = page.locator(f'#inspect-touch [data-key="{key}"]')
        box = button.bounding_box()
        point = {"x": box["x"] + box["width"] / 2, "y": box["y"] + box["height"] / 2, "id": 1}
        touch.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [point]})
        try:
            page.wait_for_timeout(duration)
        finally:
            touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

    scenic_detours = []
    def check_scenic_return():
        before = feet()
        cue = page.locator("#station-walk-clue").inner_text()
        stop = title.inner_text()
        bearing = page.locator("#station-walk-bearing")
        direction = bearing.get_attribute("aria-label")
        if evidence:
            evidence.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=evidence/"before-scenic.png")
        activate(page.locator("#inspect-scenic"))
        assert panel.is_hidden() and feet() != before
        if evidence:
            page.screenshot(path=evidence/"at-scenic.png")
        activate(page.get_by_role("button", name="Back to my spot"))
        assert feet() == before and panel.is_visible() and title.inner_text() == stop
        assert page.locator("#station-walk-clue").inner_text() == cue
        assert bearing.get_attribute("aria-label") == direction, (direction, bearing.get_attribute("aria-label"), before, feet())
        if evidence:
            page.screenshot(path=evidence/"back-at-spot.png")
        # Turning in place must immediately update the restored guide, before the next step.
        previous_angle = page.locator("#station-walk-arrow").evaluate("el => el.style.transform")
        if phone:
            follow_touch({"angle": 45, "metres": 2})
        else:
            page.keyboard.down("ArrowRight")
            try:
                page.wait_for_function("old => document.querySelector('#station-walk-arrow').style.transform !== old", arg=previous_angle)
            finally:
                page.keyboard.up("ArrowRight")
        assert page.locator("#station-walk-arrow").evaluate("el => el.style.transform") != previous_angle
        assert feet() == before
        if world == "reedline-conservatory":
            compass = page.locator("#inspect-heading")
            compass.tap() if phone else page.keyboard.press("n")
            assert compass.inner_text() == "Facing N" and feet() == before
            target_x, target_z = 4.79, 38.92
            angle = math.degrees(math.atan2(target_x-before[0], target_z-before[2]))
            assert page.locator("#station-walk-arrow").evaluate("e => parseFloat(e.style.transform.slice(7))") == round(angle)
        scenic_detours.append(dict(feet=before, stop=stop, clue=cue, bearing=direction, turnedOnReturn=True))

    def face_stop(index):
        # The arrow also allows backpedalling. Turn towards each subject
        # using normal controls before taking the arrival photograph.
        x, _, z = feet()
        if world == "montreal":
            tx, tz = [(6, -5.2), (22.1, 7.58), (22.15, 11.25), (16.7, 18.8)][index]
        elif world == "cloudbell-conservatory":
            tx, tz = [(16.6, 19.1), (17.8, 27), (10, 27.97)][index]
        elif world == "rain-gardens":
            tx, tz = [(27.75, 17.8), (31.12, 12.06), (31.12, 16.11), (31.12, 20.16)][index]
        elif world == "opal-viaduct":
            tx, tz = [(4.37, -14.2), (.9, -6), (5.8, 0), (-5.8, 5.5)][index]
        elif world == "cinder-library":
            tx, tz = [(4, -19), (6.9, -21.4), (7.475, -20.9), (8.2, -5.86)][index]
        else:
            tx, tz = [(14.5, -13), (30.4, -6.15), (10.36, 2.58), (14, 13), (6.6, 22.9)][index]
        target = math.atan2(tx - x, tz - z)
        for _ in range(18):
            angle = math.remainder(target - page.evaluate("walkYaw"), 2 * math.pi)
            if abs(angle) < .105:
                return
            # A held arrow can overshoot a small correction on a slow frame.
            # Fine-tune the photograph with an ordinary one-finger drag.
            if phone and abs(angle) < .45:
                view = page.locator("#inspect-view").bounding_box()
                point = {"x": view["x"] + view["width"] / 2, "y": view["y"] + view["height"] / 2, "id": 1}
                touch.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [point]})
                try:
                    point["x"] += view["width"] * angle / math.pi
                    touch.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [point]})
                finally:
                    touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                page.wait_for_timeout(50)
                continue
            key = "ArrowRight" if angle > 0 else "ArrowLeft"
            duration = min(550, max(26, abs(angle) * 400))
            if phone:
                button = page.locator(f'#inspect-touch [data-key="{key}"]')
                box = button.bounding_box()
                point = {"x": box["x"] + box["width"] / 2, "y": box["y"] + box["height"] / 2, "id": 1}
                touch.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [point]})
            else:
                page.keyboard.down(key)
            try:
                page.wait_for_timeout(duration)
            finally:
                if phone:
                    touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                else:
                    page.keyboard.up(key)
            page.wait_for_timeout(50)
        raise AssertionError(("Cannot face checkpoint", index, target, page.evaluate("walkYaw")))

    def follow_to(expected, destination, floor=0):
        for _ in range(350):
            heading = page.evaluate("""() => ({
                stop: document.querySelector('#station-walk-stop').textContent,
                clue: document.querySelector('#station-walk-clue').textContent,
                angle: parseFloat(document.querySelector('#station-walk-arrow').style.transform.slice(7)),
                metres: parseInt(document.querySelector('#station-walk-distance').textContent)
            })""")
            if phone and heading["clue"] not in checked_clues:
                check_phone_layout()
                checked_clues.add(heading["clue"])
            if world == "yerevan" and not scenic_detours and "enamel clock" in heading["clue"]:
                check_scenic_return()
            if heading["stop"] == expected:
                break
            if phone:
                follow_touch(heading)
                continue
            angle = math.radians(heading["angle"])
            forward, right = math.cos(angle), math.sin(angle)
            keys = []
            if abs(forward) > .41:
                keys.append("w" if forward > 0 else "s")
            if abs(right) > .41:
                keys.append("d" if right > 0 else "a")
            for key in keys:
                page.keyboard.down(key)
            page.wait_for_timeout(135 if heading["metres"] >= 2 else 65)
            for key in keys:
                page.keyboard.up(key)
        else:
            raise AssertionError(("Guide did not reach", expected, feet(), heading))
        x, y, z = feet()
        assert abs(y - floor) <= .18 and math.dist((x, z), destination) < 1.7, (expected, x, y, z)
        positions.append([round(v, 3) for v in (x, y, z)])
        if world in ("montreal", "cloudbell-conservatory", "rain-gardens", "opal-viaduct", "cinder-library", "salt-archive"):
            face_stop(len(positions) - 1)
            assert feet() == [x, y, z]
        if world in ("montreal", "cloudbell-conservatory", "rain-gardens", "opal-viaduct", "cinder-library", "salt-archive") and evidence:
            evidence.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=evidence / f"checkpoint-{len(positions)}.jpg", quality=91)

    def wait_at(point):
        page.wait_for_function("([x,z]) => window.walkFeet && Math.hypot(walkFeet[0]-x,walkFeet[2]-z)<.02", arg=point)

    if world != "yerevan":
        # Keep a Yerevan walk from the original release while checking another city.
        page.evaluate("sessionStorage.setItem('arda.station-walk.v1','2')")
    lobby.click()
    toggle.wait_for()
    assert toggle.inner_text() == route["label"]
    if world == "tideglass-works":
        activate(page.locator("#journal-toggle"))
        page.locator("#journal-filter").select_option("walks")
        activate(page.get_by_role("button", name="Start Gauge walk · Tideglass Works"))
        assert panel.is_visible() and page.locator("#inspect-view").evaluate("el => el === document.activeElement")
    else:
        open_walk()
    wait_at(route["start"])
    assert title.inner_text() == labels[0]
    follow_to(labels[1], stops[0][1], route.get("first_floor", 0))

    page.keyboard.press("Escape")
    assert panel.is_hidden() and page.locator("#inspect-panel").is_visible()
    before = feet()
    open_walk()
    assert feet() == before and title.inner_text() == labels[1]
    page.locator("#inspect-close").click()
    if world != "yerevan":
        page.locator("#world").select_option("yerevan")
        lobby.click()
        toggle.wait_for()
        assert toggle.inner_text() == "Resume walk"
        open_walk()
        assert title.inner_text() == "Stop 3 of 3 · Potters’ lane"
        wait_at(WALKS["yerevan"]["stops"][1][1])
        page.locator("#inspect-close").click()
        select_world(world)
    lobby.click()
    toggle.wait_for()
    assert toggle.inner_text() == "Resume walk"
    if "journal_city" in route:
        activate(page.locator("#journal-toggle"))
        page.locator("#journal-filter").select_option("walks")
        resume = page.get_by_role("button", name=f"Resume {route['label']} · {route['journal_city']}")
        activate(resume)
        assert panel.is_visible() and title.inner_text() == labels[1]
    else:
        open_walk()
    wait_at(stops[0][1])
    if world in ("tideglass-works", "rain-gardens", "kiln-arcade", "cloudbell-conservatory", "harbor", "saffron-tideworks", "kestrel-cableway", "reedline-conservatory"):
        assert abs(feet()[1] - route["first_floor"]) < .001
        check_scenic_return()
    follow_to(labels[2], stops[1][1], route.get("second_floor", 0))
    loft_return = None
    if world == "cape-town":
        check_scenic_return()
        saved = feet()
        page.locator("#journal-toggle").click()
        page.locator("#journal-filter").select_option("all")
        page.locator('[data-destination="tokyo"]').click()
        back = page.locator("#journal-city-return")
        page.wait_for_function("document.querySelector('#inspect-title').textContent.includes('Tokyo') && !document.querySelector('#inspect-postcard').disabled")
        assert back.inner_text() == "Back to Cape Town"
        back.click()
        page.wait_for_function("document.querySelector('#inspect-title').textContent.includes('Cape Town') && !document.querySelector('#inspect-postcard').disabled")
        assert feet() == saved and toggle.inner_text() == "Resume walk"
        loft_return = saved
        open_walk()
        wait_at(stops[1][1])
        assert title.inner_text() == labels[2] and abs(feet()[1] - 1.6) < .01
    for index in range(2, len(stops)):
        follow_to(labels[index + 1], stops[index][1], route.get("third_floor", 0) if index == 2 else 0)
        if world in ("opal-viaduct", "cinder-library", "salt-archive", "tideglass-works", "rain-gardens", "marrakesh", "montreal", "seoul") and index == 2:
            # Resume at the third stop and reach the fourth on foot.
            page.locator("#inspect-close").click()
            lobby.click()
            toggle.wait_for()
            assert toggle.inner_text() == "Resume walk"
            open_walk()
            wait_at(stops[index][1])
            assert title.inner_text() == labels[index + 1]
            if world == "tideglass-works":
                assert abs(feet()[1] - .24) < .001
    assert page.locator("#station-walk-restart").is_visible()
    finish_clue = page.locator("#station-walk-clue").inner_text()
    if world == "reedline-conservatory":
        weave = page.locator("#inspect-weave")
        for label in ("Weave strip", "Lift strip"):
            assert weave.is_visible() and weave.inner_text() == label and "SEDGE" in finish_clue
            weave.tap() if phone else weave.click()
        assert weave.get_attribute("aria-pressed") == "false"
    if world == "kiln-arcade":
        assert "Seat petal" in finish_clue and "Lift petal" in finish_clue
        petal = page.locator("#inspect-petal")
        tools = [page.locator("#inspect-heading"), page.locator("#inspect-magnify"), petal]
        for tool in tools:
            assert tool.evaluate("""(b, touch) => {
                const r=b.getBoundingClientRect();
                return (!touch || (r.width>=44 && r.height>=44)) && r.left>=0 && r.right<=innerWidth &&
                    r.top>=0 && r.bottom<=innerHeight &&
                    b.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
            }""", phone)
        activate(tools[0])
        assert tools[0].inner_text() == "Facing N"
        activate(tools[1])
        for label in ("Seat petal", "Lift petal"):
            assert petal.inner_text() == label
            activate(petal)
        assert petal.get_attribute("aria-pressed") == "false" and tools[1].get_attribute("aria-pressed") == "true"
        activate(tools[1])
    if world == "kestrel-cableway":
        dispatch = page.locator("#inspect-dispatch")
        for label in ("Send to summit", "Return to valley"):
            assert dispatch.is_visible() and dispatch.inner_text() == label and "WINCH" in finish_clue
            dispatch.tap() if phone else dispatch.click()
        assert dispatch.get_attribute("aria-pressed") == "false"
    yard_signs = {"lisbon": ("calcada-pavers-yard", "PEDRA"), "gyumri": ("wheelwrights-yard", "WHEELS")}
    if world in yard_signs:
        room_id, sign = yard_signs[world]
        rooms = page.request.get(origin + "/api/arena?world=" + world).json()["rooms"]
        assert (sign in finish_clue) == any(room["id"] == room_id for room in rooms)
    if world in ("tideglass-works", "rain-gardens", "kiln-arcade", "cloudbell-conservatory", "harbor", "yerevan", "cape-town", "saffron-tideworks", "kestrel-cableway", "reedline-conservatory"):
        assert len(scenic_detours) == 1
    if phone:
        if world == "tideglass-works":
            assert "Chart Loft" in finish_clue
            for phrase in ("60 cm", "110 cm", "The boards end here", "wide south door"):
                assert any(phrase in cue for cue in checked_clues), (phrase, checked_clues)
        if world == "rain-gardens":
            assert "north through the gate" in finish_clue
            for phrase in ("the end of the blue bed", "the three-mark stake"):
                assert any(phrase in cue for cue in checked_clues), (phrase, checked_clues)
        if world == "yerevan":
            assert any("pottery shelf is opposite" in cue for cue in checked_clues)
        if world == "opal-viaduct":
            assert "north gate" in finish_clue
            for phrase in ("red kite", "gold plate", "ticket", "gold arrow"):
                assert any(phrase in cue for cue in checked_clues), (phrase, checked_clues)
        if world == "cinder-library":
            assert "round key" in finish_clue
            for phrase in ("teal volumes", "paper moth", "diamond key", "gold tiles"):
                assert any(phrase in cue for cue in checked_clues), (phrase, checked_clues)
        if world == "salt-archive":
            assert "middle core" in finish_clue
            for phrase in ("salt", "folded corner", "broken dish", "empty slot", "middle salt core"):
                assert any(phrase in cue for cue in checked_clues), (phrase, checked_clues)
        if world in ("opal-viaduct", "cinder-library", "salt-archive", "tideglass-works", "rain-gardens", "kiln-arcade", "cloudbell-conservatory", "harbor", "melbourne", "lisbon", "saffron-tideworks", "kestrel-cableway", "reedline-conservatory"):
            assert page.locator("#journal-progress").inner_text() == "0/11"
        elif world in ("cape-town", "marrakesh", "montreal", "seoul"):
            room = {"cape-town": "harbour-sail-repair-loft", "marrakesh": "indigo-dye-court",
                    "montreal": "atelier-du-velo", "seoul": "moon-jar-studio"}[world]
            assert page.evaluate("key => localStorage.getItem(key)", f"arda.field-journal.v1.{world}.{room}") == "stamped"
        else:
            assert page.locator("#journal-status").inner_text().startswith("Stamp earned")
    if evidence:
        evidence.mkdir(parents=True, exist_ok=True)
        page.locator("#inspect-panel").screenshot(path=evidence/"complete.png")
    page.locator("#inspect-close").click()
    if world == "tokyo" and phone:
        page.locator("#world").select_option("rio-de-janeiro")
        lobby.tap()
        page.locator("#inspect-place").wait_for()
        page.locator("#journal-toggle").tap()
        page.locator('button[data-destination="tokyo"]').tap()
        page.locator("#inspect-arrival").wait_for()
        toggle.tap()
        assert title.inner_text() == labels[-1] and page.locator("#inspect-arrival").is_hidden()
        assert page.locator("#journal-city-return").inner_text() == "Back to Rio de Janeiro"
        check_phone_layout()
        page.locator("#inspect-close").tap()
    page.reload(wait_until="domcontentloaded")
    if page.locator("#arda-intro-skip").is_visible():
        page.locator("#arda-intro-skip").click()
    select_world(world)
    lobby.click()
    toggle.wait_for()
    assert toggle.inner_text() == "Completed walk"
    toggle.click()
    page.locator("#station-walk-restart").click()
    assert title.inner_text() == labels[0]
    page.locator("#inspect-place").click()
    assert panel.is_hidden() and toggle.inner_text() == "Resume walk"
    page.locator("#inspect-close").click()
    select_world("depot")
    lobby.click()
    page.wait_for_function("document.querySelector('#inspect-title').textContent==='Explore Prism Yard' && !document.querySelector('#inspect-postcard').disabled")
    assert toggle.is_hidden() and panel.is_hidden()
    assert not errors, errors
    if evidence:
        record = dict(world=world, input="touch" if phone else "keyboard", stops=names,
                      feet=positions, hiddenAndReopened=True, resumedFromFirstStop=True,
                      reloadedCompleted=True, replayed=True, finishClue=finish_clue, browserErrors=errors)
        if scenic_detours:
            record["scenicDetours"] = scenic_detours
        if "journal_city" in route:
            record["resumedFromJournal"] = True
        if world == "tideglass-works":
            record["startedFromJournal"] = True
            record["resumedDeckFloorMetres"] = .24
        if loft_return is not None:
            record["loftReturnFromTokyo"] = loft_return
        if world != "yerevan":
            record["restoredLegacyYerevanCheckpoint"] = True
        (evidence/"walk.json").write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel", help="Installed Chromium channel, e.g. chrome")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--world", choices=WALKS, default="yerevan")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel=args.channel, args=["--enable-unsafe-swiftshader"]) as browser:
            check(browser, args.origin, args.evidence, world=args.world)
            portrait = args.evidence / "portrait" if args.evidence else None
            check(browser, args.origin, portrait, world=args.world, phone=True)
    print(f"PASS {args.world} walk on foot on desktop and phone, turn cues, portrait controls, resume, reload and restart")
