"""Walk the Yerevan itinerary using the on-screen directions and browser keyboard input."""
import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, origin, evidence, phone=False):
    viewport = {"width": 320, "height": 568} if phone else {"width": 1120, "height": 790}
    page = browser.new_page(viewport=viewport, is_mobile=phone, has_touch=phone)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    page.locator("#world").select_option("yerevan")
    # Read the resulting feet position without changing camera motion or timing.
    page.evaluate("""async () => {
      const {SoloCamera} = await import('/solo-camera.js');
      const step = SoloCamera.prototype.step;
      SoloCamera.prototype.step = function(...args) {
        const pose = step.apply(this, args);
        window.walkFeet = [pose.x, pose.y, pose.z];
        return pose;
      };
    }""")
    toggle = page.locator("#station-walk-toggle")
    panel = page.locator("#station-walk")
    title = page.locator("#station-walk-stop")
    lobby = page.locator("#inspect-lobby")
    positions = []

    def feet():
        return page.evaluate("walkFeet")

    def open_walk():
        if phone:
            toggle.tap()
        else:
            toggle.click()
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
        }""")

    def follow_to(expected, destination):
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
            if heading["stop"] == expected:
                break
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
        assert abs(y) < .01 and math.dist((x, z), destination) < 1.7, (expected, x, y, z)
        positions.append([round(v, 3) for v in (x, y, z)])

    lobby.click()
    open_walk()
    page.wait_for_function("window.walkFeet && Math.abs(walkFeet[0]+2) < .01 && Math.abs(walkFeet[2]-12) < .01")
    assert title.inner_text() == "Stop 1 of 3 · Platform exit"
    follow_to("Stop 2 of 3 · Clockmaker’s bench", (-2, 27))

    page.keyboard.press("Escape")
    assert panel.is_hidden() and page.locator("#inspect-panel").is_visible()
    before = feet()
    open_walk()
    assert feet() == before and title.inner_text().startswith("Stop 2 of 3")
    page.locator("#inspect-close").click()
    lobby.click()
    assert toggle.inner_text() == "Resume walk"
    open_walk()
    page.wait_for_function("Math.abs(walkFeet[0]+2)<.02 && Math.abs(walkFeet[2]-27)<.02")
    follow_to("Stop 3 of 3 · Potters’ lane", (-15.85, 32.55))
    follow_to("Station walk complete", (-37.1, 57.15))
    assert page.locator("#station-walk-restart").is_visible()
    if phone:
        assert any("pottery shelf is opposite" in cue for cue in checked_clues)
        assert page.locator("#journal-status").inner_text().startswith("Stamp earned")
    if evidence:
        evidence.mkdir(parents=True, exist_ok=True)
        page.locator("#inspect-panel").screenshot(path=evidence/"complete.png")
    page.locator("#inspect-close").click()
    page.reload(wait_until="domcontentloaded")
    if page.locator("#arda-intro-skip").is_visible():
        page.locator("#arda-intro-skip").click()
    page.locator("#world").select_option("yerevan")
    lobby.click()
    toggle.wait_for()
    assert toggle.inner_text() == "Completed walk"
    toggle.click()
    page.locator("#station-walk-restart").click()
    assert title.inner_text() == "Stop 1 of 3 · Platform exit"
    page.locator("#inspect-place").click()
    assert panel.is_hidden() and toggle.inner_text() == "Resume walk"
    page.locator("#inspect-close").click()
    page.locator("#world").select_option("lisbon")
    lobby.click()
    page.locator("#inspect-place").wait_for()
    assert toggle.is_hidden()
    assert not errors, errors
    if evidence:
        record = dict(world="yerevan", stops=["Platform exit", "Clockmaker’s bench", "Potters’ lane"],
                      feet=positions, hiddenAndReopened=True, resumedFromPlatform=True,
                      reloadedCompleted=True, replayed=True, browserErrors=errors)
        (evidence/"walk.json").write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel", help="Installed Chromium channel, e.g. chrome")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel=args.channel, args=["--enable-unsafe-swiftshader"]) as browser:
            check(browser, args.origin, args.evidence)
            check(browser, args.origin, None, phone=True)
    print("PASS station walk on foot on desktop and phone, turn cues, portrait controls, resume, reload and restart")
