"""Compare the journal preview to real downloads across city changes and Explore visits."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import expect, sync_playwright

from place_postcard_check import image_from_page, ready, walk


def check(browser, origin, renderer, width, height, folder):
    touch = width < 600
    context = browser.new_context(viewport={"width":width,"height":height},has_touch=touch,is_mobile=touch,
                                  accept_downloads=True)
    page = context.new_page()
    errors, files = [], []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("download", files.append)
    page.goto(origin,wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    page.evaluate("""async () => {
        const {ArenaView}=await import('/arena.js'), render=ArenaView.prototype.render;
        ArenaView.prototype.render=function(p,...args){
            const result=render.call(this,p,...args);
            if(this.canvas.id==='inspect-view'){
                window.postcardWorld=this.world; window.postcardPose=[p.x,p.y,p.z,p.yaw];
                window.softwareMode=!!this.software;
            }
            return result;
        };
        const create=URL.createObjectURL, revoke=URL.revokeObjectURL;
        window.urls=new Set();
        URL.createObjectURL=function(blob){const url=create.call(URL,blob); urls.add(url); return url};
        URL.revokeObjectURL=function(url){urls.delete(url);return revoke.call(URL,url)};
        const encode=HTMLCanvasElement.prototype.toBlob;
        HTMLCanvasElement.prototype.toBlob=function(callback,...args){
            const mode=window.encodeMode; window.encodeMode=null;
            return encode.call(this,blob=>{
                if(mode==='hold')window.finishEncoding=()=>{window.finishEncoding=null;callback(blob)};
                else callback(mode==='fail' ? null : blob);
            },...args);
        };
        document.addEventListener('click',e=>{
            if(e.target.id==='inspect-postcard')window.sourceFrame=document.querySelector('#inspect-view').toDataURL();
        },true);
    }""")
    page.locator("#world").select_option("seoul")
    lobby = page.locator("#inspect-lobby")
    lobby.click()
    ready(page,"seoul")
    assert page.evaluate("softwareMode") == (renderer=="software")
    panel = page.locator("#field-journal")
    menu = page.locator("#journal-filter")
    toggle = page.locator("#journal-toggle")
    thumb = page.locator("#journal-postcard-thumb")
    viewer = page.locator("#postcard-preview")
    open_preview = page.locator("#journal-postcard-open")
    close_preview = page.locator("#postcard-preview-close")
    empty = page.locator("#journal-latest-empty")
    save = page.locator("#inspect-postcard")

    def activate(button):
        if touch:
            button.tap()
        else:
            button.focus()
            page.keyboard.press("Enter")

    def journal(kind):
        if not panel.is_visible():
            activate(toggle)
        menu.select_option(kind)

    def travel(world):
        journal("all")
        activate(page.locator(f'button[data-destination="{world}"]'))
        ready(page,world)

    def download(name, world, held=False):
        with page.expect_download() as result:
            if held:
                page.evaluate("finishEncoding()")
            else:
                activate(save)
        file = result.value
        assert file.suggested_filename == f"arda-{world}-postcard.png" and file.failure() is None
        path = folder / f"{width}-{name}.png"
        file.save_as(path)
        source = image_from_page(page.evaluate("sourceFrame"))
        with Image.open(path) as png:
            assert png.format=="PNG"
            assert ImageChops.difference(source,png.convert("RGB").crop((0,0,*source.size))).getbbox() is None
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def confirm(label, digest):
        journal("postcard")
        expect(page.locator("#journal-postcard-label")).to_have_text(label)
        thumb.evaluate("img=>img.decode()")
        image_hash = thumb.evaluate("""async img=>{
            const bytes=await (await fetch(img.src)).arrayBuffer();
            const hash=await crypto.subtle.digest('SHA-256',bytes);
            return Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
        }""")
        assert image_hash==digest

    journal("postcard")
    expect(empty).to_be_visible()
    assert not open_preview.is_visible()
    expect(page.locator("#journal-places")).to_be_hidden()
    page.screenshot(path=folder/f"{width}-empty.png")
    activate(toggle)
    activate(page.locator("#inspect-place"))
    street = download("seoul-street","seoul")
    confirm("Seoul",street)
    activate(toggle)

    # Keep the shutter-time caption even when the player walks outside during encoding.
    walk(page,(-14.70,5.85))
    page.evaluate("window.encodeMode='hold'")
    activate(save)
    page.wait_for_function("!!window.finishEncoding")
    walk(page,(-13.30,5.85))
    inside = download("seoul-studio","seoul",held=True)
    assert inside!=street
    label="Seoul · Moon Jar Studio"
    confirm(label,inside)
    activate(open_preview)
    expect(viewer).to_be_visible()
    expect(close_preview).to_be_focused()
    expect(page.locator("#postcard-preview-label")).to_have_text(label)
    full = page.locator("#postcard-preview-image")
    full.evaluate("img=>img.decode()")
    assert full.get_attribute("src")==thumb.get_attribute("src")
    bounds=page.evaluate("""()=>{
        const rect=e=>e.getBoundingClientRect();
        const d=rect(document.querySelector('#postcard-preview')), i=rect(document.querySelector('#postcard-preview-image'));
        const b=document.querySelector('#postcard-preview-close'), a=rect(b);
        return {inside:d.left>=0&&d.right<=innerWidth+1&&d.top>=0&&d.bottom<=innerHeight+1&&
                       i.left>=d.left&&i.right<=d.right&&i.top>=a.bottom&&i.bottom<=d.bottom,
                closeReachable:a.height>=44&&b.contains(document.elementFromPoint(a.x+a.width/2,a.y+a.height/2)),
                image:[Math.round(i.width),Math.round(i.height)]};
    }""")
    assert bounds["inside"] and bounds["closeReachable"], bounds
    if touch:
        # Let the browser's transient tap highlight on the thumbnail finish.
        page.wait_for_timeout(350)
    page.screenshot(path=folder/f"{width}-enlarged.png")
    if touch:
        activate(close_preview)
    else:
        page.keyboard.press("Escape")
    expect(viewer).to_be_hidden()
    expect(open_preview).to_be_focused()
    assert panel.is_visible()
    page.screenshot(path=folder/f"{width}-journal.png")
    travel("tokyo")
    confirm(label,inside)
    activate(page.locator("#journal-city-return"))
    ready(page,"seoul")
    confirm(label,inside)
    travel("tokyo")

    # An encoder error retains the last good file. A successful city-only save replaces it.
    page.evaluate("window.encodeMode='fail'")
    activate(save)
    expect(page.locator("#postcard-status")).to_contain_text("Could not save")
    confirm(label,inside)
    activate(toggle)
    outside=download("tokyo-entrance","tokyo")
    confirm("Tokyo",outside)
    latest=thumb.get_attribute("src")
    page.wait_for_function("url=>urls.size===1 && urls.has(url)",arg=latest)

    # A late PNG from either another city or an earlier visit must not download or reappear.
    def hold():
        page.evaluate("window.encodeMode='hold'")
        activate(save)
        page.wait_for_function("!!window.finishEncoding")

    activate(toggle)
    hold()
    travel("seoul")
    before=len(files)
    page.evaluate("finishEncoding()")
    confirm("Tokyo",outside)
    assert len(files)==before and thumb.get_attribute("src")==latest
    activate(toggle)
    hold()
    activate(page.locator("#inspect-close"))
    expect(lobby).to_be_focused()
    activate(lobby)
    ready(page,"seoul")
    page.evaluate("finishEncoding()")
    journal("postcard")
    expect(empty).to_be_visible()
    assert not open_preview.is_visible() and thumb.get_attribute("src") is None
    assert len(files)==before and page.evaluate("urls.size")==0
    assert not errors,errors
    context.close()
    return {"viewport":[width,height],"renderer":renderer,"venue":label,"interiorSha256":inside,
            "replacementSha256":outside,"exactPng":True,"exactFrame":True,"enlarged":bounds["image"],
            "retainedOnTripAndReturn":True,"lateResultsDiscarded":True,"remainingObjectUrls":0}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel")
    parser.add_argument("--evidence",type=Path)
    parser.add_argument("--renderer",choices=["normal","software","both"],default="both")
    args=parser.parse_args()
    results=[]
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        for mode in (["normal","software"] if args.renderer=="both" else [args.renderer]):
            folder=(args.evidence or Path(temp))/mode
            folder.mkdir(parents=True,exist_ok=True)
            flags=["--enable-unsafe-swiftshader"] if mode=="normal" else ["--disable-webgl"]
            with pw.chromium.launch(channel=args.channel,args=flags) as browser:
                for width,height in [(960,720),(320,568),(390,844)]:
                    results.append(check(browser,args.origin,mode,width,height,folder))
                    print(f"PASS {mode} {width}x{height}",flush=True)
    if args.evidence:
        (args.evidence/"receipt.json").write_text(json.dumps(results,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
