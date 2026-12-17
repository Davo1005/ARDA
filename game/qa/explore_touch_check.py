"""Smoke-test touch exploration against a running game using Playwright Chromium."""
import argparse
import math

from playwright.sync_api import sync_playwright


def check_touch(browser, origin):
    context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    # Observe the production camera after each real input step.
    page.evaluate("""async () => {
      const {SoloCamera} = await import('/solo-camera.js');
      const {eyeHeight} = await import('/movement-stance.js');
      const step = SoloCamera.prototype.step;
      SoloCamera.prototype.step = function(...args) {
        const {x,z} = this;
        const pose = step.apply(this, args);
        window.observedFeet = pose;
        window.observedEye = eyeHeight(pose)-pose.y;
        const elapsed = Math.min(.1, args[0]);
        const distance = Math.hypot(pose.x-x, pose.z-z);
        if (window.touchStride && elapsed > 0 && distance > 0) {
          window.touchStride.push([distance / elapsed, pose.sprinting]);
        }
        window.observedPose = [pose.x, pose.z, pose.yaw];
        return pose;
      };
    }""")
    page.locator("#world").select_option("seoul")
    page.locator("#inspect-lobby").tap()
    visit = page.locator("#inspect-place")
    visit.tap()
    page.wait_for_function("document.querySelector('#inspect-hint').textContent.startsWith('Choose Walk')")
    assert page.locator("#journal-progress").inner_text().startswith("0/")
    cdp = context.new_cdp_session(page)

    def point(label, finger):
        control = page.get_by_role("button", name=label, exact=True)
        box = control.bounding_box()
        assert box and box["width"] >= 44 and box["height"] >= 44, label
        assert control.evaluate("""b => {
            const r = b.getBoundingClientRect();
            return b.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
        }"""), f"{label} is clipped or covered"
        return {"x": box["x"] + box["width"]/2, "y": box["y"] + box["height"]/2, "id": finger}

    def touch(signal, points):
        cdp.send("Input.dispatchTouchEvent", {"type": signal, "touchPoints": points})

    def pose():
        return page.evaluate("window.observedPose")

    def check_stopped():
        # Wait through several real render frames on either side of the snapshot.
        frames = "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"
        page.evaluate(frames)
        stopped = pose()
        page.evaluate(frames)
        assert pose() == stopped, "Camera kept moving after touch ended"

    forward = point("Walk forward", 1)
    touch("touchStart", [forward])
    page.wait_for_function("document.querySelector('#journal-status').textContent.includes('Moon Jar Studio')")
    touch("touchEnd", [])
    check_stopped()

    pace = page.get_by_role("combobox", name="Movement mode")
    assert pace.input_value() == "walk"
    for mode, speed in [("walk", 6), ("run", 8.4), ("crouch", 3)]:
        visit.tap()
        pace.select_option(mode)
        page.wait_for_function("crouch => observedFeet.crouching === crouch", arg=mode == "crouch")
        assert abs(page.evaluate("observedEye") - (0.95 if mode == "crouch" else 1.33)) < 1e-9
        page.evaluate("window.touchStride = []")
        finger = point("Walk forward", 1)
        touch("touchStart", [finger])
        try:
            page.wait_for_function("touchStride.length >= 2")
            page.wait_for_timeout(140)  # Hold past the minimum short-tap step.
        finally:
            touch("touchEnd", [])
        samples = page.evaluate("touchStride")
        assert all(abs(s[0]-speed) < 1e-8 and s[1] == (mode == "run") for s in samples), (mode, samples)
        check_stopped()
    pace.select_option("walk")

    visit.tap()
    forward, right = point("Walk forward", 1), point("Turn right", 2)
    page.wait_for_timeout(180)
    x, z, yaw = pose()
    touch("touchStart", [forward])
    touch("touchStart", [forward, right])
    page.wait_for_function("yaw => Math.abs(window.observedPose[2] - yaw) > .25", arg=yaw)
    touch("touchCancel", [])
    check_stopped()
    assert math.dist(pose()[:2], [x, z]) > .15

    page.locator("#journal-toggle").tap()
    assert "Stamped" in page.locator("#journal-places [aria-current=location]").inner_text()
    for width, height in [(390, 844), (844, 390), (320, 568)]:
        page.set_viewport_size({"width": width, "height": height})
        assert page.locator("#inspect-panel").evaluate("e => e.scrollWidth <= e.clientWidth+1"), width
        point("Walk forward", 1)
        point("Turn right", 2)
        assert pace.evaluate("""el => {
            const r=el.getBoundingClientRect();
            return r.width>=44 && r.height>=44 && el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
        }"""), width
    pace.select_option("crouch")
    page.locator("#inspect-close").tap()
    assert not page.locator("#inspect-panel").is_visible()
    page.locator("#inspect-lobby").tap()
    assert pace.input_value() == "walk"
    page.locator("#inspect-close").tap()
    assert not errors, errors
    context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin", help="Base URL of the running game")
    parser.add_argument("--channel", help="Optional installed Chromium channel, e.g. chrome")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel=args.channel, args=["--enable-unsafe-swiftshader"]) as browser:
            check_touch(browser, args.origin)
    print("PASS touchscreen stamp, simultaneous walk and turn, release, cancel and three viewport sizes")
