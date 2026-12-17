"""Walk to an Explore exhibit, pin native downloads and verify the browser journal after a reload."""

import argparse
import json
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download, download_journal_copy, face, image_from_page, walk
from world_scenic_check import observe, pixel_error, thumbnail


class JournalPlayer:
    def __init__(self, page, touch):
        self.page = page
        self.touch = touch

    def activate(self, control):
        if self.touch:
            control.tap()
        else:
            control.click()

    def lobby(self):
        skip = self.page.locator("#arda-intro-skip")
        if skip.is_visible():
            self.activate(skip)
        expect(self.page.locator("#world")).to_be_enabled()
        observe(self.page)
        # The shared keyboard walking driver reads the current Explore camera through this getter.
        self.page.evaluate("Object.defineProperty(window,'postcardPose',{get:()=>scenicFrame.pose})")

    def open_world(self, world):
        page = self.page
        if page.locator("#inspect-panel").is_visible():
            self.activate(page.locator("#inspect-close"))
        if not page.locator(f'#world option[value="{world}"]').count():
            self.activate(page.locator("#world-archive"))
        page.locator("#world").select_option(world)
        self.activate(page.locator("#inspect-lobby"))
        page.wait_for_function("""world => window.scenicFrame?.world === world &&
            !document.querySelector('#inspect-postcard').disabled""", arg=world)

    def journal(self):
        if self.page.locator("#field-journal").is_hidden():
            self.activate(self.page.locator("#journal-toggle"))
        self.page.locator("#journal-filter").select_option("postcard")

    def save(self, world, place, path):
        button = self.page.locator("#inspect-postcard")
        return download(self.page,world,place,path,trigger=lambda: self.activate(button))

    def pin(self):
        self.journal()
        button = self.page.locator("#journal-pin")
        expect(button).to_be_enabled()
        self.activate(button)
        expect(button).to_have_text("Pinned")
        expect(button).to_be_disabled()
        self.activate(self.page.locator("#journal-toggle"))

    def confirm_pins(self, expected):
        page = self.page
        self.journal()
        buttons = page.locator("#journal-pins button[aria-haspopup]")
        expect(buttons).to_have_count(len(expected))
        result = []
        for index,(label,card) in enumerate(expected):
            button = buttons.nth(index)
            expect(button).to_have_accessible_name("Open postcard · "+label)
            self.activate(button)
            expect(page.locator("#postcard-preview-label")).to_have_text(label)
            stored = page.locator("#postcard-preview-image").evaluate("""async image => {
                await image.decode();
                const blob = await (await fetch(image.currentSrc)).blob();
                const hash = await crypto.subtle.digest('SHA-256',await blob.arrayBuffer());
                return {bytes:blob.size,sha256:Array.from(new Uint8Array(hash),
                    byte=>byte.toString(16).padStart(2,'0')).join('')};
            }""")
            assert stored["sha256"] == card["sha256"], (label,stored,card)
            filename = download_journal_copy(page, card, self.activate)
            result.append({"label":label, "originalPng":filename, **stored})
            self.activate(page.locator("#postcard-preview-close"))
            expect(button).to_be_focused()
        return result


def test_journal(playwright, origin, output, channel, touch, software):
    output.mkdir(parents=True,exist_ok=True)
    viewport = {"width":390,"height":844} if touch else {"width":790,"height":620}
    flag = "--disable-webgl" if software else "--enable-unsafe-swiftshader"
    options = dict(channel=channel,viewport=viewport,is_mobile=touch,has_touch=touch,
                   accept_downloads=True,args=[flag])
    errors = []
    with tempfile.TemporaryDirectory() as profile:
        with playwright.chromium.launch_persistent_context(profile,**options) as context:
            page = context.pages[0]
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(origin,wait_until="domcontentloaded")
            player = JournalPlayer(page,touch)
            player.lobby()
            player.open_world("rain-gardens")
            assert page.evaluate("scenicFrame.software") == software
            player.activate(page.get_by_role("button",name="Visit Seed Exchange"))
            for point in [(26.35,12.86),(28.3,11.1),(27.75,15.2),(29.35,15.4),(29.7,14.55)]:
                walk(page,point)
            face(page,2.1)
            wide = image_from_page(page.locator("#inspect-view").evaluate("c=>c.toDataURL()"))
            zoom = page.locator("#inspect-magnify")
            player.activate(zoom)
            expect(zoom).to_have_attribute("aria-pressed","true")
            flower = player.save("rain-gardens","Seed Exchange",output/"calendula.png")
            enlarged = thumbnail(image_from_page(page.evaluate("postcardSource")))
            crop_error = pixel_error(thumbnail(wide,2),enlarged)
            assert crop_error < .4 * pixel_error(thumbnail(wide),enlarged), crop_error
            player.pin()

            player.open_world("yerevan")
            player.activate(page.get_by_role("button",name="Scenic view",exact=True))
            city = player.save("yerevan","Station winged wheel",output/"yerevan.png")
            player.pin()
            expected = [("Yerevan · Station winged wheel",city),("Rain Gardens · Seed Exchange",flower)]
            page.reload(wait_until="domcontentloaded")
            player.lobby()
            player.open_world("yerevan")
            reopened = player.confirm_pins(expected)
            for view,(_,card) in zip(reopened,expected):
                assert view["bytes"] == (output/card["file"]).stat().st_size
            page.screenshot(path=output/"pinned-journal.png")
            player.activate(page.get_by_role("button",name="Remove pin · Rain Gardens · Seed Exchange"))
            expect(page.locator("#journal-pin-status")).to_have_text("Postcard removed.")
            page.reload(wait_until="domcontentloaded")
            player.lobby()
            player.open_world("yerevan")
            remaining = player.confirm_pins(expected[:1])

        # Chromium reserves write quota per process. Reopen the same profile under a one-byte
        # quota before IndexedDB starts, so an ordinary player-sized PNG really is refused.
        with playwright.chromium.launch_persistent_context(profile,**options) as context:
            page = context.pages[0]
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(origin+"/health")
            session = context.new_cdp_session(page)
            session.send("Storage.overrideQuotaForOrigin",{"origin":origin,"quotaSize":1})
            page.add_init_script("""const transact = IDBDatabase.prototype.transaction;
                IDBDatabase.prototype.transaction = function(...args) {
                    const tx=transact.apply(this,args);
                    if(tx.mode==='readwrite') tx.addEventListener('abort',()=>window.lastWriteError=tx.error?.name);
                    return tx;
                };""")
            page.goto(origin,wait_until="domcontentloaded")
            player = JournalPlayer(page,touch)
            player.lobby()
            player.open_world("seoul")
            player.activate(page.get_by_role("button",name="Scenic view",exact=True))
            rejected = player.save("seoul","Folded paper cranes",output/"seoul.png")
            player.journal()
            pin = page.locator("#journal-pin")
            player.activate(pin)
            expect(page.locator("#journal-pin-status")).to_contain_text("Could not pin")
            expect(pin).to_be_enabled()
            page.wait_for_function("window.lastWriteError === 'QuotaExceededError'")
            surviving = player.confirm_pins(expected[:1])
            assert surviving == remaining
            player.activate(page.locator("#journal-toggle"))
            player.activate(page.locator("#inspect-magnify"))
            later = player.save("seoul","Folded paper cranes",output/"download-after-rejection.png")
            assert later["sha256"] != rejected["sha256"]
    assert not errors, errors
    receipt = {"viewport":viewport,"touch":touch,"software":software,"cropError":crop_error,
               "calendula":flower,"yerevan":city,"afterReload":reopened,"afterRemoval":remaining,
               "failedPin":"QuotaExceededError","afterFailure":surviving,"downloadAfterFailure":later,
               "browserErrors":errors}
    (output/"results.json").write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print(f"PASS {output.name}: two exact pins, persisted removal, storage rejection and independent download",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel",help="Installed Chromium channel, e.g. chrome")
    parser.add_argument("--device",choices=["desktop","phone","both"],default="both")
    parser.add_argument("--software",action="store_true",help="Force the Canvas renderer")
    parser.add_argument("--evidence",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as playwright:
        folder = args.evidence or Path(temp)
        for device in (["desktop","phone"] if args.device=="both" else [args.device]):
            test_journal(playwright,args.origin.rstrip("/"),folder/device,args.channel,device=="phone",args.software)
