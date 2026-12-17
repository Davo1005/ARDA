"""Turn the Explore camera with a real mouse or touchscreen in every world."""
import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(browser, origin, phone):
    viewport = {"width": 320, "height": 568} if phone else {"width": 900, "height": 650}
    context = browser.new_context(viewport=viewport, is_mobile=phone, has_touch=phone)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    session = context.new_cdp_session(page) if phone else None

    def press(selector):
        control = page.locator(selector)
        if phone:
            control.tap()
        else:
            control.click()

    def touch(event, points):
        session.send("Input.dispatchTouchEvent", {"type": event, "touchPoints": points})

    def pose():
        return page.evaluate("window.dragPose")

    def check_magnifier_gesture():
        box = view.bounding_box()
        cx = round(box["x"] + box["width"] / 2)
        cy = round(box["y"] + box["height"] / 2)
        zoom = page.locator("#inspect-magnify")
        initial = pose()
        expect(zoom).to_have_attribute("aria-pressed", "false")
        if phone:
            def pair(radius, offset=0):
                return [{"id": 1, "x": cx-radius+offset, "y": cy},
                        {"id": 2, "x": cx+radius+offset, "y": cy}]

            touch("touchStart", pair(25))
            # Two fingers moving together should neither turn nor magnify.
            touch("touchMove", pair(25, 10))
            expect(zoom).to_have_attribute("aria-pressed", "false")
            touch("touchMove", pair(53, 10))
            expect(zoom).to_have_attribute("aria-pressed", "true")
            touch("touchMove", pair(25, 10))
            expect(zoom).to_have_attribute("aria-pressed", "false")
            touch("touchCancel", [])
            assert page.evaluate("visualViewport.scale") == 1
        else:
            page.mouse.move(cx, cy)
            page.mouse.wheel(0, -120)
            expect(zoom).to_have_attribute("aria-pressed", "true")
            page.mouse.wheel(0, -120)
            page.mouse.wheel(0, 120)
            expect(zoom).to_have_attribute("aria-pressed", "false")
            view.focus()
            page.keyboard.press("Control+z")
            expect(zoom).to_have_attribute("aria-pressed", "false")
            page.keyboard.down("z")
            expect(zoom).to_have_attribute("aria-pressed", "true")
            page.keyboard.down("z")  # Repetition while held must keep the selected lens.
            page.keyboard.up("z")
            expect(zoom).to_have_attribute("aria-pressed", "true")
            page.keyboard.press("z")
            expect(zoom).to_have_attribute("aria-pressed", "false")
            expect(view).to_be_focused()
        expect_turn(initial, 0)

    def expect_turn(start, angle):
        page.wait_for_function("""([start, angle]) => {
            const d = dragPose[3] - start - angle;
            return Math.abs(Math.atan2(Math.sin(d), Math.cos(d))) < .012;
        }""", arg=[start[3], angle])
        end = pose()
        assert math.dist(start[:3], end[:3]) < .00001
        d = end[3] - start[3]
        return round(math.atan2(math.sin(d), math.cos(d)), 4)

    page.goto(origin, wait_until="domcontentloaded")
    press("#arda-intro-skip")
    # Sample the displayed camera after production input and collision handling.
    page.evaluate("""async () => {
        const {SoloCamera} = await import('/solo-camera.js');
        const step = SoloCamera.prototype.step;
        SoloCamera.prototype.step = function(...args) {
            const p = step.apply(this, args);
            window.dragPose = [p.x,p.y,p.z,p.yaw];
            return p;
        };
    }""")
    catalog = page.request.get(origin + "/api/worlds").json()["worlds"]
    press("#world-archive")
    view = page.locator("#inspect-view")
    records = []
    for world in catalog:
        page.locator("#world").select_option(world["key"])
        press("#inspect-lobby")
        expect(page.locator("#inspect-postcard")).to_be_enabled()
        press("#inspect-scenic")
        check_magnifier_gesture()
        angles = []
        for zoom in [1, 2]:
            if zoom == 2:
                press("#inspect-magnify")
                expect(page.locator("#inspect-magnify")).to_have_attribute("aria-pressed", "true")
            box = view.bounding_box()
            width = view.evaluate("e => e.clientWidth")
            y = round(box["y"] + box["height"] / 2)
            left = round(box["x"] + box["width"] * .27)
            right = round(box["x"] + box["width"] * .71)
            x0, x1 = (left, right) if zoom == 1 else (right, left)
            start = pose()
            if phone:
                touch("touchStart", [{"id": 1, "x": x0, "y": y}])
                touch("touchMove", [{"id": 1, "x": x1, "y": y}])
                touch("touchEnd" if zoom == 1 else "touchCancel", [])
            else:
                page.mouse.move(x0, y)
                page.mouse.down()
                page.mouse.move(x1, y, steps=4)
                page.mouse.up()
                page.mouse.move(x0, y)
            angles.append(expect_turn(start, (x1 - x0) * math.pi / width / zoom))
            assert view.get_attribute("data-dragging") is None
        # The compass and the N shortcut use the magnified, already displayed view.
        before_north = pose()
        compass = page.locator("#inspect-heading")
        if phone:
            assert compass.evaluate("""b => {
                const r=b.getBoundingClientRect();
                return r.width>=44 && r.height>=44 && b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
            }""")
            compass.tap()
        else:
            view.focus()
            page.keyboard.press("n")
        expect(compass).to_have_text("Facing N")
        expect(compass).to_have_accessible_name("Face north. Facing N")
        expect(page.locator("#inspect-magnify")).to_have_attribute("aria-pressed", "true")
        expect(view).to_be_focused()
        assert pose() == [*before_north[:3], 0], (world["key"], before_north, pose())
        record = {"facedNorthAt2x": True, "world": world["key"], "revision": world["mapRevision"],
                  "gestureZoomLevels": [1, 2, 1], "dragRadiansAt1xAnd2x": angles}
        if not phone:
            record["keyboardZoomLevelsIncludingHeldKey"] = [1, 2, 2, 1]
        records.append(record)
        press("#inspect-close")
    assert len(records) == len({r["world"] for r in records}) == 24
    if not phone:
        page.locator("#world").select_option("gyumri")
        press("#inspect-lobby")
        press("#inspect-place")
        view.focus()
        initial = pose()
        page.keyboard.down("w")
        try:
            page.keyboard.press("z")
            expect(page.locator("#inspect-magnify")).to_have_attribute("aria-pressed", "true")
            at_zoom = pose()
            page.wait_for_function("p => Math.hypot(dragPose[0]-p[0],dragPose[2]-p[2]) > .25", arg=at_zoom)
            assert abs(pose()[3] - initial[3]) < .00001
        finally:
            page.keyboard.up("w")
        expect(view).to_be_focused()
    if phone:
        page.locator("#world").select_option("stockholm")
        press("#inspect-lobby")
        press("#inspect-place")
        forward = page.locator('#inspect-touch [data-key="ArrowUp"]').bounding_box()
        box = view.bounding_box()
        first = {"id": 1, "x": round(forward["x"]+forward["width"]/2), "y": round(forward["y"]+forward["height"]/2)}
        second = {"id": 2, "x": round(box["x"]+box["width"]*.25), "y": round(box["y"]+box["height"]/2)}
        start = pose()
        touch("touchStart", [first])
        touch("touchStart", [first,second])
        second["x"] += round(box["width"]*.25)
        touch("touchMove", [first,second])
        page.wait_for_function("p => Math.hypot(dragPose[0]-p[0],dragPose[2]-p[2]) > .18 && Math.abs(dragPose[3]-p[3]) > .4", arg=start)
        touch("touchCancel", [])
        expect(view).not_to_have_attribute("data-dragging", "")
        # A travel shortcut can be activated by a second contact mid-gesture.
        # Subsequent events from the old view must leave the new camera alone.
        finger = {**second, "id": 1}
        touch("touchStart", [finger])
        expect(view).to_have_attribute("data-dragging", "")
        page.locator("#inspect-scenic").evaluate("button => button.click()")
        expect(view).not_to_have_attribute("data-dragging", "")
        start = pose()
        finger["x"] += 20
        touch("touchMove", [finger])
        touch("touchEnd", [])
        page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
        expect_turn(start, 0)
    assert not errors, errors
    context.close()
    return {"viewport": viewport, "worlds": records, "browserErrors": errors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel")
    parser.add_argument("--device", choices=["mouse", "touch"], required=True)
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    phone = args.device == "touch"
    flag = "--disable-webgl" if phone else "--enable-unsafe-swiftshader"
    with sync_playwright() as playwright, playwright.chromium.launch(channel=args.channel, args=[flag]) as browser:
        result = check(browser, args.origin, phone)
    if args.evidence:
        args.evidence.parent.mkdir(exist_ok=True, parents=True)
        args.evidence.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {args.device} gesture zoom and drag turning at 1× and 2× in all {len(result['worlds'])} worlds")
