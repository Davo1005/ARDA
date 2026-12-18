"""Open each standalone world URL and check its lobby and actual exploration camera."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright


def open_lobby(page, url):
    page.goto(url, wait_until="domcontentloaded")
    skip = page.locator("#arda-intro-skip")
    if skip.is_visible():
        skip.click()
    expect(page.locator("#world option[value='tokyo']")).to_have_count(1)


def check_links(page, origin, catalog):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    for world in catalog:
        key, name = world["key"], world["name"]
        open_lobby(page, origin + "/?" + urlencode({"world": key}))
        selector = page.locator("#world")
        expect(selector).to_have_value(key)
        expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", key)
        archived = selector.locator("option:checked").evaluate("el => el.parentElement.label === 'Archive'")
        expect(page.locator("#world-archive")).to_have_attribute("aria-expanded", str(archived).lower())
        with page.expect_response(lambda response: response.url.endswith("/api/arena?world=" + key) and response.ok):
            page.locator("#inspect-lobby").click()
        expect(page.locator("#inspect-title")).to_have_text("Explore " + name)
        expect(page.locator("#inspect-postcard")).to_be_enabled()
        sector = page.evaluate("""async key => (await import('/assets/sector-profiles.js')).sectors[key]""", key)
        expect(selector.locator("option:checked")).to_have_text(sector["name"])
        page.locator("#inspect-frontline").tap()
        expect(page.locator("#inspect-title")).to_have_text("Explore " + sector["name"])
        expect(page.locator("#inspect-arrival-text")).to_contain_text(sector["dispatch"])
        page.locator("#inspect-scenic").click()
        expect(page.locator("#inspect-title")).to_have_text("Explore " + name)
        expect(page.locator("#inspect-arrival")).to_be_visible()
        if key == "rain-gardens":
            page.get_by_role("button", name="Visit Seed Exchange").click()
            expect(page.locator("#inspect-arrival-text")).to_contain_text("seed packet")
        page.locator("#inspect-close").click()
        if archived:
            page.locator("#world-archive").click()
            expect(selector).to_have_value("yerevan")
        print("PASS", key, flush=True)

    for query in ["", "?world=", "?world=missing", "?world=tokyo&world=rain-gardens", "?room=&world=rain-gardens"]:
        open_lobby(page, origin + "/" + query)
        expect(page.locator("#world")).to_have_value("yerevan")
        expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "yerevan")
        expect(page.locator("#world-archive")).to_have_attribute("aria-expanded", "false")

    open_lobby(page, origin + "/?world=rain-gardens")
    expect(page.locator("#world")).to_have_value("rain-gardens")
    page.locator("#world").select_option("tokyo")
    page.locator("#team-size").select_option("2")
    expect(page.locator("#world")).to_have_value("tokyo")
    expect(page.locator("#inspect-lobby")).to_have_attribute("data-world-key", "tokyo")
    assert not errors, errors
    return {"worlds": [world["key"] for world in catalog], "fallbackCases": 5, "manualSelection": "tokyo"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel", default="chrome")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    origin = args.origin.rstrip("/")
    with urlopen(origin + "/api/worlds", timeout=10) as response:
        catalog = json.load(response)["worlds"]
    assert catalog
    with sync_playwright() as pw, pw.chromium.launch(channel=args.channel) as browser:
        page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        report = check_links(page, origin, catalog)
    if args.evidence:
        args.evidence.parent.mkdir(parents=True, exist_ok=True)
        args.evidence.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
