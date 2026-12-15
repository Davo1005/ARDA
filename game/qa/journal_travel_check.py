"""Exercise cross-city journal travel against a running ARDA server."""
import argparse

from playwright.sync_api import sync_playwright


def ready(page, city):
    page.wait_for_function("""city =>
      document.querySelector('#inspect-title').textContent === 'Explore '+city &&
      !document.querySelector('#inspect-place').hidden &&
      document.querySelector('#inspect-hint').textContent !== 'Loading the area…'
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
    lobby.click()

    def open_journal():
        toggle = page.locator("#journal-toggle")
        if touch:
            toggle.tap()
        else:
            toggle.focus()
            page.keyboard.press("Enter")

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
    travel("seoul")
    ready(page, "Seoul")
    assert page.locator("#journal-progress").inner_text() == f"1/{total}"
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
        open_journal()
        travel("stockholm")
        ready(page, "Stockholm")
        assert len(pending) == 1
        with page.expect_request_finished(lambda request: request.url.endswith("/api/arena?world=tokyo")):
            pending[0].continue_()
        assert page.locator("#inspect-title").inner_text() == "Explore Stockholm"
        assert page.locator("#journal-progress").inner_text() == f"2/{total}"
    else:
        open_journal()
        travel("stockholm")
        ready(page, "Stockholm")
        assert page.locator("#journal-progress").inner_text() == f"1/{total}"
    page.locator("#inspect-close").click()
    assert not page.locator("#inspect-panel").is_visible()
    assert page.locator("#world").input_value() == "yerevan"
    assert page.evaluate("document.activeElement.id") == "inspect-lobby"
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
    print("PASS journal navigation with keyboard and touch, saved stamps, stale load and lobby return")
