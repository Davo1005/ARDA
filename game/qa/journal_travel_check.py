"""Exercise cross-city journal travel against a running ARDA server."""
import argparse

from playwright.sync_api import sync_playwright


def ready(page, city):
    page.wait_for_function("""city =>
      document.querySelector('#inspect-title').textContent === 'Explore '+city &&
      !document.querySelector('#inspect-place').hidden &&
      !document.querySelector('#inspect-postcard').disabled
    """, arg=city)


def check(browser, origin, touch):
    context = browser.new_context(has_touch=touch, is_mobile=touch,
                                  viewport={"width": 390 if touch else 1080, "height": 780})
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    page.locator("#world").select_option("yerevan")
    lobby = page.locator("#inspect-lobby")
    # Observe the production renderer without changing camera input or movement.
    page.evaluate("""async () => {
        const {ArenaView} = await import('/arena.js');
        const render = ArenaView.prototype.render;
        ArenaView.prototype.render = function(player, ...args) {
            if (this.canvas.id === 'inspect-view') window.journalPose = [player.x, player.y, player.z, player.yaw];
            return render.call(this, player, ...args);
        };
    }""")
    lobby.click()
    ready(page, "Yerevan")

    clue = page.locator("#inspect-arrival-text")
    arrival = page.locator("#inspect-arrival")
    dismiss = page.get_by_role("button", name="Dismiss arrival clue")
    back = page.locator("#journal-city-return")
    page.locator("#inspect-place").click()
    assert not arrival.is_visible() and not back.is_visible()
    page.evaluate("() => new Promise(requestAnimationFrame)")
    entrance_pose = page.evaluate("journalPose")
    if touch:
        page.get_by_role("button", name="Turn right").tap()
        page.get_by_role("button", name="Walk backward").tap()
    else:
        for key in ["ArrowRight", "s"]:
            page.keyboard.down(key)
            page.wait_for_timeout(180)
            page.keyboard.up(key)
    page.wait_for_function("p => journalPose[3] !== p[3] && (journalPose[0] !== p[0] || journalPose[2] !== p[2])", arg=entrance_pose)
    # Let a short touch tap finish before saving the expected feet position.
    page.wait_for_timeout(180)
    yerevan_pose = page.evaluate("journalPose")

    def open_journal():
        toggle = page.locator("#journal-toggle")
        if touch:
            toggle.tap()
        else:
            toggle.focus()
            page.keyboard.press("Enter")

    def go_back(city):
        assert back.inner_text() == "Back to " + city
        if touch:
            assert back.evaluate("""b => {
                const r = b.getBoundingClientRect(), panel = b.closest('dialog').getBoundingClientRect();
                return r.height >= 44 && r.top >= panel.top && r.bottom <= panel.bottom &&
                    b.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
            }""")
            back.tap()
        else:
            page.locator("#inspect-view").focus()
            for _ in range(12):
                if back.evaluate("b => b === document.activeElement"):
                    break
                page.keyboard.press("Shift+Tab")
            assert back.evaluate("b => b === document.activeElement")
            page.keyboard.press("Enter")
        ready(page, city)
        assert page.evaluate("document.activeElement.id") == "inspect-view"
        assert not back.is_visible() and not arrival.is_visible()

    def travel(world):
        action = page.locator(f'#journal-places button[data-destination="{world}"]')
        if touch:
            action.tap()
        else:
            action.focus()
            page.keyboard.press("Enter")

    open_journal()
    entries = page.locator("#journal-places li")
    total = entries.count()
    filter_menu = page.locator("#journal-filter")
    filter_menu.select_option("album")
    assert entries.count() == 0 and page.locator("#journal-empty").is_visible()
    # An existing stamp from the five-place release also unlocks its photograph.
    page.evaluate("localStorage.setItem('arda.field-journal.v1.tokyo.lantern-court','stamped')")
    page.locator("#journal-toggle").click()
    open_journal()
    assert page.locator("#journal-progress").inner_text() == f"1/{total}"
    assert entries.count() == 1
    photo = entries.locator("img")
    photo.scroll_into_view_if_needed()
    photo.evaluate("img => img.decode()")
    assert photo.evaluate("img => img.naturalWidth === 552")
    assert page.locator('button[data-destination="tokyo"]').inner_text() == "Revisit"
    filter_menu.select_option("remaining")
    assert entries.count() == total - 1
    assert not page.locator('button[data-destination="tokyo"]').count()
    filter_menu.select_option("all")

    def listed_clue(world):
        action = page.locator(f'button[data-destination="{world}"]')
        return entries.filter(has=action).locator("p").inner_text()

    seoul_clue = listed_clue("seoul")
    stockholm_clue = listed_clue("stockholm")
    travel("seoul")
    ready(page, "Seoul")
    assert page.locator("#journal-progress").inner_text() == f"1/{total}"
    assert page.evaluate("document.activeElement.id") == "inspect-view"
    assert arrival.is_visible() and clue.inner_text() == seoul_clue
    # Visiting the current city's entrance again retains the useful cross-city return.
    open_journal()
    travel("seoul")
    ready(page, "Seoul")
    if touch:
        page.set_viewport_size({"width": 320, "height": 568})
    go_back("Yerevan")
    assert page.evaluate("journalPose") == yerevan_pose
    assert page.locator("#world").input_value() == "yerevan"
    assert page.locator("#journal-progress").inner_text() == f"1/{total}"
    open_journal()
    travel("seoul")
    ready(page, "Seoul")
    if touch:
        # The arrival clue, dismissal and all movement buttons fit at narrow phone sizes.
        for width, height in [(390, 780), (320, 568)]:
            page.set_viewport_size({"width": width, "height": height})
            assert dismiss.evaluate("b => b.offsetWidth >= 44 && b.offsetHeight >= 44")
            assert page.evaluate("""() => {
              const controls = [...document.querySelectorAll('#inspect-touch button')];
              const clue = document.querySelector('#inspect-arrival').getBoundingClientRect();
              const canvas = document.querySelector('#inspect-view').getBoundingClientRect();
              return controls.length > 0 && clue.top >= 0 && clue.right <= innerWidth &&
                canvas.top >= clue.bottom && canvas.height >= 64 && controls.every(b => {
                  const r = b.getBoundingClientRect();
                  return r.top >= canvas.bottom && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth &&
                    document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2) === b;
                });
            }""")
        dismiss.tap()
        page.set_viewport_size({"width": 390, "height": 780})
    else:
        # Reach the new control through the dialog's real tab order.
        for _ in range(12):
            if dismiss.evaluate("button => button === document.activeElement"):
                break
            page.keyboard.press("Shift+Tab")
        assert dismiss.evaluate("button => button === document.activeElement")
        page.keyboard.press("Space")
    assert not arrival.is_visible() and not clue.text_content()
    assert page.evaluate("document.activeElement.id") == "inspect-view"
    if not touch:
        page.keyboard.down("w")
        try:
            page.wait_for_function("document.querySelector('#journal-status').textContent.includes('Moon Jar Studio')")
        finally:
            page.keyboard.up("w")
        # A late response for an earlier trip must leave the latest destination active.
        pending = []
        page.route("**/api/arena?world=tokyo", lambda route: pending.append(route))
        open_journal()
        with page.expect_request("**/api/arena?world=tokyo"):
            travel("tokyo")
        assert not arrival.is_visible() and not clue.text_content()
        open_journal()
        travel("stockholm")
        ready(page, "Stockholm")
        assert len(pending) == 1
        with page.expect_request_finished(lambda request: request.url.endswith("/api/arena?world=tokyo")):
            pending[0].continue_()
        assert page.locator("#inspect-title").inner_text() == "Explore Stockholm"
        assert arrival.is_visible() and clue.inner_text() == stockholm_clue
        assert page.locator("#journal-progress").inner_text() == f"2/{total}"
    else:
        open_journal()
        travel("stockholm")
        ready(page, "Stockholm")
        assert page.locator("#journal-progress").inner_text() == f"1/{total}"
    assert arrival.is_visible() and clue.inner_text() == stockholm_clue
    # The last successfully explored city replaces the older return point.
    assert back.inner_text() == "Back to Seoul"
    stockholm_pose = page.evaluate("journalPose")
    if not touch:
        open_journal()
        page.route("**/api/arena?world=rio-de-janeiro", lambda route: route.fulfill(status=503, body="Unavailable"))
        travel("rio-de-janeiro")
        page.wait_for_function("document.querySelector('#inspect-hint').textContent.startsWith('Could not load')")
        assert not arrival.is_visible() and not clue.text_content()
        assert back.inner_text() == "Back to Stockholm"
        # A failed return may be retried without losing the original location.
        page.route("**/api/arena?world=stockholm", lambda route: route.fulfill(status=503, body="Unavailable"))
        back.click()
        page.wait_for_function("document.querySelector('#inspect-hint').textContent.startsWith('Could not load')")
        assert back.is_enabled()
        page.unroute("**/api/arena?world=stockholm")
        go_back("Stockholm")
        assert page.evaluate("journalPose") == stockholm_pose
        # A fresh trip after failure shows the correct clue again.
        open_journal()
        travel("seoul")
        ready(page, "Seoul")
        assert arrival.is_visible() and clue.inner_text() == seoul_clue

        # A city edition can still render while lacking the journal's named room.
        def archived_layout(route):
            response = route.fetch()
            layout = response.json()
            layout["rooms"] = []
            route.fulfill(response=response, json=layout)

        page.route("**/api/arena?world=melbourne", archived_layout)
        open_journal()
        travel("melbourne")
        ready(page, "Melbourne")
        assert not arrival.is_visible() and not clue.text_content()

        # A sloping floor has a distinct standing height, even inside the same street.
        open_journal()
        travel("cape-town")
        ready(page, "Cape Town")
        cape_entrance = page.evaluate("journalPose")
        page.keyboard.down("w")
        try:
            page.wait_for_function("journalPose[1] > .65")
        finally:
            page.keyboard.up("w")
        page.keyboard.down("ArrowRight")
        page.wait_for_timeout(190)
        page.keyboard.up("ArrowRight")
        cape_pose = page.evaluate("journalPose")
        open_journal()
        travel("stockholm")
        ready(page, "Stockholm")
        go_back("Cape Town")
        assert page.evaluate("journalPose") == cape_pose
        # A map update can put new geometry at the saved position.
        open_journal()
        travel("stockholm")
        ready(page, "Stockholm")

        def updated_cape(route):
            response = route.fetch()
            layout = response.json()
            layout["mapRevision"] += "-updated"
            route.fulfill(response=response, json=layout)

        page.route("**/api/arena?world=cape-town", updated_cape)
        go_back("Cape Town")
        assert page.evaluate("journalPose") == cape_entrance
        assert "city was updated" in page.locator("#journal-status").inner_text()
        # Leave normally with a return still available.
        open_journal()
        travel("stockholm")
        ready(page, "Stockholm")
    page.locator("#inspect-close").click()
    assert not page.locator("#inspect-panel").is_visible()
    assert not clue.text_content()
    assert page.locator("#world").input_value() == "yerevan"
    assert page.evaluate("document.activeElement.id") == "inspect-lobby"
    lobby.click()
    ready(page, "Yerevan")
    assert not back.is_visible()
    page.locator("#inspect-close").click()
    assert not errors, errors
    context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel", help="Installed Chromium channel, e.g. chrome")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel=args.channel, args=["--enable-unsafe-swiftshader"]) as browser:
            check(browser, args.origin, touch=False)
            check(browser, args.origin, touch=True)
    print("PASS journal travel and one-city return, exact camera restoration, keyboard and portrait touch, failed and stale loads, stamps and lobby return")
