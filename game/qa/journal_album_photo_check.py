"""Open collected game photographs and return to the album on keyboard and touch."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from gyumri_journal_check import OLD_ROOMS
from journal_travel_check import ready


def drag_photo(page, viewport):
    """Swipe along the enlarged photograph in the direction with room to move."""
    before, limit = viewport.evaluate("v => [v.scrollLeft, v.scrollWidth - v.clientWidth]")
    assert limit > 50
    box = viewport.bounding_box()
    left = box["x"] + box["width"] * .18
    right = box["x"] + box["width"] * .82
    start, end = (right, left) if before < limit / 2 else (left, right)
    y = box["y"] + box["height"] * .5
    cdp = page.context.new_cdp_session(page)
    try:
        cdp.send("Input.dispatchTouchEvent", {"type":"touchStart","touchPoints":[{"x":start,"y":y}]})
        for i in range(1, 9):
            x = start + (end-start) * i / 8
            cdp.send("Input.dispatchTouchEvent", {"type":"touchMove","touchPoints":[{"x":x,"y":y}]})
        cdp.send("Input.dispatchTouchEvent", {"type":"touchEnd","touchPoints":[]})
    finally:
        cdp.detach()
    page.wait_for_function("""([v,previous]) => Math.abs(document.querySelector(v).scrollLeft-previous)>35""",
                           arg=["#journal-photo-viewport",before])
    # A fling consumes the next tap until momentum stops. Wait for the native scroll to settle.
    after = viewport.evaluate("""v => new Promise(resolve => {
        let previous=v.scrollLeft, still=0;
        function frame() {
            const x=v.scrollLeft;
            still=x===previous ? still+1 : 0;
            previous=x;
            if(still>=6) resolve(x);
            else requestAnimationFrame(frame);
        }
        requestAnimationFrame(frame);
    })""")
    return round(abs(after-before))


def check(browser, origin, renderer, width, height, evidence):
    touch = width < 600
    context = browser.new_context(viewport={"width":width,"height":height}, is_mobile=touch,
                                  has_touch=touch, accept_downloads=True)
    page = context.new_page()
    requests, errors = [], []
    page.on("request", lambda r: requests.append(Path(urlsplit(r.url).path).name)
            if "/assets/field-journal/full/" in r.url else None)
    page.on("pageerror", lambda error: errors.append(str(error)))

    def activate(button):
        if touch:
            button.tap()
        else:
            button.focus()
            page.keyboard.press("Enter")

    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    # Hold a real PNG callback to exercise a save that finishes while the album viewer is open.
    page.evaluate("""async () => {
        const {ArenaView}=await import('/arena.js'), render=ArenaView.prototype.render;
        ArenaView.prototype.render=function(...args) {
            const result=render.apply(this,args);
            if(this.canvas.id==='inspect-view') window.albumSoftware=!!this.software;
            return result;
        };
        const encode=HTMLCanvasElement.prototype.toBlob;
        HTMLCanvasElement.prototype.toBlob=function(callback,...args) {
            if(!window.holdNextPostcard) return encode.call(this,callback,...args);
            window.holdNextPostcard=false;
            return encode.call(this,blob=>{window.completeAlbumSave=()=>callback(blob)},...args);
        };
    }""")
    page.locator("#world").select_option("seoul")
    activate(page.locator("#inspect-lobby"))
    ready(page,"Seoul")
    page.wait_for_function("desired => window.albumSoftware===desired",arg=renderer=="software")
    panel = page.locator("#field-journal")
    menu = page.locator("#journal-filter")
    toggle = page.locator("#journal-toggle")
    viewer = page.locator("#postcard-preview")
    title = page.locator("#postcard-preview-label")
    full = page.locator("#postcard-preview-image")
    close = page.locator("#postcard-preview-close")
    zoom = page.locator("#journal-photo-zoom")
    viewport = page.locator("#journal-photo-viewport")
    save = page.locator("#inspect-postcard")
    latest = page.locator("#journal-postcard-open")
    thumb = page.locator("#journal-postcard-thumb")
    photos = panel.locator("button[data-photo]")
    album_name = "Lisbon · Miradouro do Ascensor"
    opener = panel.locator('button[data-photo="lisbon"]')

    def journal(kind):
        if not panel.is_visible():
            activate(toggle)
        menu.select_option(kind)

    def expect_latest(label, digest):
        journal("postcard")
        expect(page.locator("#journal-postcard-label")).to_have_text(label)
        actual = thumb.evaluate("""async i=>{
            const bytes=await (await fetch(i.src)).arrayBuffer();
            const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
            return Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('');
        }""")
        assert actual == digest

    def dismiss():
        if touch:
            activate(close)
        else:
            page.keyboard.press("Escape")
        expect(viewer).to_be_hidden()

    journal("album")
    expect(photos).to_have_count(0)
    expect(page.locator("#journal-empty")).to_contain_text("Earn a stamp")
    activate(toggle)
    with page.expect_download() as first:
        activate(save)
    first_sha = hashlib.sha256(first.value.path().read_bytes()).hexdigest()
    expect_latest("Seoul",first_sha)

    # Another tab supplies persisted stamps in the legacy format and later updates the open album.
    other = context.new_page()
    other.goto(origin+"/health")
    page.bring_to_front()
    other.evaluate("""rooms => {
        for(const [world,room] of Object.entries(rooms))
            localStorage.setItem('arda.field-journal.v1.'+world+'.'+room,'stamped');
    }""",OLD_ROOMS)
    journal("album")
    expect(photos).to_have_count(10)
    expect(opener).to_have_accessible_name("Enlarge photograph · "+album_name)
    assert not requests, requests

    journal("all")
    activate(page.locator('button[data-destination="stockholm"]'))
    ready(page,"Stockholm")
    if panel.is_visible():
        activate(toggle)
    page.evaluate("window.holdNextPostcard=true")
    activate(save)
    page.wait_for_function("typeof window.completeAlbumSave==='function'")
    journal("album")
    opener.scroll_into_view_if_needed()
    opener.focus()
    before_scroll = panel.evaluate("p=>p.scrollTop")
    assert before_scroll > 0
    tile_size = opener.locator("img").bounding_box()
    activate(opener)
    expect(viewer).to_be_visible()
    expect(title).to_have_text(album_name)
    expect(close).to_be_focused()
    assert full.evaluate("img=>img.decode().then(()=>img.currentSrc)").endswith("/full/lisbon.webp")
    assert set(requests) == {"lisbon.webp"}, requests
    expect(zoom).to_have_attribute("aria-pressed","false")
    native = full.evaluate("i=>[i.naturalWidth,i.naturalHeight]")
    assert native[0] > 552 and native[1] > 260, native
    fit = full.bounding_box()
    assert fit["width"] > 0 and fit["width"] <= width and fit["height"] <= height
    expect(close).to_have_accessible_name("Close photograph")
    expect(page.locator("#journal-download-png")).to_be_hidden()
    for control in (zoom,close):
        assert control.evaluate("""b=>{
            const r=b.getBoundingClientRect();
            return r.height>=44 && r.left>=0 && r.right<=innerWidth && r.top>=0 &&
                r.bottom<=innerHeight && b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
        }""")
    if evidence:
        page.screenshot(path=evidence/f"{width}-fit.png")

    other.evaluate("localStorage.setItem('arda.field-journal.v1.gyumri.gyumri-pottery','stamped')")
    other.close()
    page.bring_to_front()
    expect(photos).to_have_count(11)
    with page.expect_download() as delayed:
        page.evaluate("window.completeAlbumSave()")
    second_sha = hashlib.sha256(delayed.value.path().read_bytes()).hexdigest()
    assert delayed.value.suggested_filename == "arda-stockholm-postcard.png" and second_sha != first_sha
    expect(viewer).to_be_visible()
    expect(title).to_have_text(album_name)
    assert full.evaluate("img=>img.currentSrc").endswith("/full/lisbon.webp")

    activate(zoom)
    expect(zoom).to_have_attribute("aria-pressed","true")
    original_size = full.bounding_box()
    assert abs(original_size["width"]-native[0]) <= 2, (original_size,native)
    if touch:
        distance = drag_photo(page,viewport)
    else:
        expect(viewport).to_be_focused()
        x, limit = viewport.evaluate("v=>[v.scrollLeft,v.scrollWidth-v.clientWidth]")
        assert limit >= 4
        page.keyboard.press("ArrowLeft" if x>limit/2 else "ArrowRight")
        page.wait_for_function("x=>Math.abs(document.querySelector('#journal-photo-viewport').scrollLeft-x)>1",arg=x)
        distance = round(abs(viewport.evaluate("v=>v.scrollLeft") - x))
    if evidence:
        page.screenshot(path=evidence/f"{width}-detail.png")
    dismiss()
    expect(opener).to_be_focused()
    expect(menu).to_have_value("album")
    assert abs(panel.evaluate("p=>p.scrollTop") - before_scroll) <= 2
    assert set(requests) == {"lisbon.webp"}, requests

    # Repeat after the other tab redrew the album. A fresh photograph opens fitted.
    gyumri = panel.locator('button[data-photo="gyumri"]')
    activate(gyumri)
    expect(title).to_have_text("Gyumri · Gyumri Pottery Workshop")
    assert full.evaluate("img=>img.decode().then(()=>img.currentSrc)").endswith("/full/gyumri.webp")
    expect(zoom).to_have_attribute("aria-pressed","false")
    dismiss()
    expect(gyumri).to_be_focused()
    expect_latest("Stockholm",second_sha)
    activate(latest)
    expect(title).to_have_text("Stockholm")
    expect(close).to_have_accessible_name("Close postcard")
    expect(zoom).to_be_hidden()
    assert full.get_attribute("src") == thumb.get_attribute("src")
    dismiss()
    expect(latest).to_be_focused()
    opened = sorted(set(requests))
    native_sizes = {}
    if not touch:
        journal("album")
        pattern = "**/assets/field-journal/full/tokyo.webp"
        page.route(pattern,lambda route:route.abort("failed"))
        tokyo = panel.locator('button[data-photo="tokyo"]')
        activate(tokyo)
        page.wait_for_function("""() => {
            const i=document.querySelector('#postcard-preview-image');
            return i.complete && i.naturalWidth>0 && i.currentSrc.endsWith('/field-journal/tokyo.webp');
        }""")
        expect(title).to_have_text("Tokyo · Lantern Court")
        dismiss()
        expect(tokyo).to_be_focused()
        page.unroute(pattern)
    if not touch and renderer=="normal":
        journal("album")
        for world in photos.evaluate_all("buttons => buttons.map(b=>b.dataset.photo)"):
            button = panel.locator(f'button[data-photo="{world}"]')
            caption = button.get_attribute("aria-label").removeprefix("Enlarge photograph · ")
            activate(button)
            expect(title).to_have_text(caption)
            full.evaluate("img=>img.decode()")
            assert full.evaluate("img=>img.currentSrc").endswith(f"/full/{world}.webp")
            native_sizes[world] = full.evaluate("img=>[img.naturalWidth,img.naturalHeight]")
            assert native_sizes[world][0] > 552 and native_sizes[world][1] > 260
            if world=="seoul":
                page.set_viewport_size({"width":1260,"height":960})
                expect(zoom).to_be_hidden()
                assert abs(full.bounding_box()["width"]-native_sizes[world][0]) <= 2
                page.set_viewport_size({"width":width,"height":height})
                expect(zoom).to_be_visible()
            dismiss()
            expect(button).to_be_focused()
        assert len(native_sizes)==11 and set(requests)=={world+".webp" for world in native_sizes}
    assert not errors, errors
    context.close()
    return {"renderer":renderer,"viewport":[width,height],"native":native,
            "thumbnailWidth":round(tile_size["width"]),"fitWidth":round(fit["width"]),
            "detailWidth":round(original_size["width"]),"panPixels":distance,
            "restoredScroll":before_scroll,"firstTwoFullPhotos":opened,"albumSizes":native_sizes,
            "retainedPostcardSha256":second_sha,"browserErrors":errors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel")
    parser.add_argument("--evidence",type=Path)
    parser.add_argument("--renderer",choices=["normal","software","both"],default="both")
    args = parser.parse_args()
    results = []
    with sync_playwright() as pw:
        for mode in (["normal","software"] if args.renderer=="both" else [args.renderer]):
            folder = args.evidence / mode if args.evidence else None
            if folder:
                folder.mkdir(parents=True,exist_ok=True)
            flags = ["--enable-unsafe-swiftshader"] if mode=="normal" else ["--disable-webgl"]
            with pw.chromium.launch(channel=args.channel,args=flags) as browser:
                for width,height in [(960,720),(320,568),(390,844)]:
                    results.append(check(browser,args.origin,mode,width,height,folder))
                    print(f"PASS {mode} {width}x{height} album detail",flush=True)
    if args.evidence:
        (args.evidence/"receipt.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
