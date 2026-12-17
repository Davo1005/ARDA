"""Save native scenic postcards with P and take a photo while walking in Explore."""
import argparse
import json
import math
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download, download_journal_copy
from world_scenic_check import observe


def check(browser, origin, output, software):
    page = browser.new_page(viewport={"width": 900, "height": 650}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    observe(page)
    view = page.locator("#inspect-view")
    save = page.locator("#inspect-postcard")
    expect(save).to_have_attribute("aria-keyshortcuts", "P")
    save.evaluate("""button => {
        window.saveAttempts = 0;
        button.addEventListener('click', () => window.saveAttempts++);
    }""")
    worlds = page.request.get(origin + "/api/worlds").json()["worlds"]
    page.locator("#world-archive").click()
    receipts = []
    for world in worlds:
        key = world["key"]
        page.locator("#world").select_option(key)
        page.locator("#inspect-lobby").click()
        expect(save).to_be_enabled()
        page.locator("#inspect-scenic").click()
        label = page.locator("#inspect-arrival-text").inner_text().split(". ", 1)[0]
        view.focus()
        page.keyboard.press("z")
        expect(page.locator("#inspect-magnify")).to_have_attribute("aria-pressed", "true")
        start = page.evaluate("scenicFrame")
        assert start["world"] == key and start["software"] == software
        attempts = page.evaluate("saveAttempts")
        receipt = download(page, key, label, output / (key + ".png"), lambda: page.keyboard.down("p"))
        try:
            expect(save).to_be_enabled()
            page.keyboard.down("p")  # The first PNG is finished while the key is still down.
        finally:
            page.keyboard.up("p")
        assert page.evaluate("saveAttempts") == attempts + 1
        assert receipt["pose"] == start["pose"]
        expect(view).to_be_focused()
        expect(page.locator("#journal-postcard-label")).to_contain_text(label)
        page.locator("#journal-toggle").click()
        page.locator("#journal-filter").select_option("postcard")
        page.locator("#journal-postcard-open").click()
        receipt["journalCopy"] = download_journal_copy(page, receipt, lambda button: button.press("Enter"))
        page.locator("#postcard-preview-close").click()
        receipts.append(receipt)
        page.locator("#inspect-close").click()

    # Keep ordinary browser shortcuts and keys typed on toolbar controls available.
    page.locator("#world").select_option("cloudbell-conservatory")
    page.locator("#inspect-lobby").click()
    page.locator("#inspect-place").click()
    view.focus()
    attempts = page.evaluate("saveAttempts")
    assert view.evaluate("""canvas => [
        {ctrlKey:true}, {altKey:true}, {metaKey:true}
    ].every(mod => canvas.dispatchEvent(new KeyboardEvent('keydown',{
        code:'KeyP', key:'p', bubbles:true, cancelable:true, ...mod
    })))""")
    save.focus()
    page.keyboard.press("p")
    assert page.evaluate("saveAttempts") == attempts

    view.focus()
    before = page.evaluate("scenicFrame.pose")
    page.keyboard.down("w")
    try:
        movement = "p => Math.hypot(scenicFrame.pose[0]-p[0],scenicFrame.pose[2]-p[2]) > .15"
        page.wait_for_function(movement, arg=before)
        place = page.evaluate("placeAtCamera()")
        moving = download(page, "cloudbell-conservatory", place, output / "walking.png", lambda: page.keyboard.press("p"))
        page.wait_for_function(movement, arg=moving["pose"])
    finally:
        page.keyboard.up("w")
    expect(view).to_be_focused()
    after = page.evaluate("scenicFrame.pose")
    assert math.dist(before[:3], moving["pose"][:3]) > .1
    assert len(receipts) == 24 and not errors
    result = {"worlds": receipts, "movingPostcard": moving, "beforeWalking": before, "afterWalking": after,
              "software": software, "heldKeySavedOnce": True, "modifierAndFocusChecks": True, "browserErrors": errors}
    (output / "results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel", default="chrome")
    parser.add_argument("--software", action="store_true")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporary, sync_playwright() as pw:
        output = args.evidence or Path(temporary)
        output.mkdir(parents=True, exist_ok=True)
        flag = "--disable-webgl" if args.software else "--enable-unsafe-swiftshader"
        with pw.chromium.launch(channel=args.channel, args=[flag]) as browser:
            check(browser, args.origin, output, args.software)
    print("PASS P saves the displayed postcard in all 24 worlds and keeps the walker moving")
