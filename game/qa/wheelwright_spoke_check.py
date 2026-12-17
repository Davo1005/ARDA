"""Fit and remove the loose spoke using the public Gyumri workbench."""
import argparse
import json
from pathlib import Path

from PIL import ImageChops
from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download, face, image_from_page, install_postcard_observer, walk


def check(browser, origin, output, device):
    touch = device == "touch"
    viewport = {"width": 320, "height": 568} if touch else {"width": 900, "height": 690}
    context = browser.new_context(viewport=viewport, has_touch=touch, is_mobile=touch, accept_downloads=True)
    # Returning walkers can read the final courtyard clue while working at the bench.
    context.add_init_script("sessionStorage.setItem('arda.gyumri-courtyard-walk.v1', '3')")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin + "/?world=gyumri", wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    install_postcard_observer(page)
    expect(page.locator("#world")).to_have_value("gyumri")
    page.locator("#inspect-lobby").click()
    button = page.locator("#inspect-spoke")
    zoom = page.locator("#inspect-magnify")
    expect(zoom).to_be_enabled()
    expect(button).to_be_hidden()
    page.get_by_role("button", name="Visit Gyumri Pottery Workshop").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-8,postcardPose[2]+8.15)<.02")
    for point in [(3.35, -8), (3.35, 3.3), (2.10, 3.3), (2.10, 4.7), (-1.40, 4.7),
                  (-1.40, 5.85), (-2.30, 6.43)]:
        walk(page, point)
    face(page, .504)
    expect(button).to_have_text("Fit spoke")
    expect(button).to_have_attribute("aria-pressed", "false")
    if touch:
        assert button.evaluate("""b => {
          const r=b.getBoundingClientRect(), v=document.querySelector('#inspect-view').getBoundingClientRect();
          return r.height>=44 && v.height>=64 && b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
        }""")
    output.mkdir(parents=True, exist_ok=True)

    def operate(control):
        if touch:
            control.tap()
        else:
            control.focus()
            page.keyboard.press("Enter")

    guide = page.locator("#station-walk-toggle")
    expect(guide).to_have_text("Completed walk")
    operate(guide)
    expect(page.locator("#station-walk-clue")).to_contain_text("WHEELS")
    if touch:
        assert page.locator("#inspect-panel").evaluate("""panel => {
          const canvas=panel.querySelector('#inspect-view').getBoundingClientRect();
          const buttons=panel.querySelectorAll('#inspect-spoke,#inspect-touch button');
          return canvas.height>=64 && [...buttons].every(b=>{
            const r=b.getBoundingClientRect();
            return r.width>=44 && r.height>=44 && b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
          });
        }""")
    operate(guide)

    # Save once before comparing, so the postcard status message already occupies its space.
    operate(zoom)
    expect(zoom).to_have_attribute("aria-pressed", "true")
    download(page, "gyumri", "Wheelwright’s Yard", output/"arrival.png")
    assert page.evaluate("postcardSoftware") == (device == "software")
    initial = page.evaluate("postcardPose")
    loose = download(page, "gyumri", "Wheelwright’s Yard", output/"loose.png")
    operate(button)
    expect(button).to_have_text("Remove spoke")
    expect(button).to_have_attribute("aria-pressed", "true")
    fitted = download(page, "gyumri", "Wheelwright’s Yard", output/"fitted.png")
    operate(button)
    expect(button).to_have_text("Fit spoke")
    restored = download(page, "gyumri", "Wheelwright’s Yard", output/"restored.png")
    assert loose["pose"] == fitted["pose"] == restored["pose"] == initial
    assert loose["frame"] == fitted["frame"] == restored["frame"]
    expect(zoom).to_have_attribute("aria-pressed", "true")

    # Keep both comparisons within the same browser task and render instant.
    # This catches a stale first frame even when the next animation tick would correct it.
    frames = page.evaluate("""() => {
      const b=document.querySelector('#inspect-spoke'), view=document.querySelector('#inspect-view');
      const loose=view.toDataURL(); b.click();
      const fitted=view.toDataURL(); b.click();
      return [loose,fitted,view.toDataURL()];
    }""")
    before, after, reset = map(image_from_page, frames)
    assert ImageChops.difference(before, reset).getbbox() is None
    delta = ImageChops.difference(before, after).convert("L")
    changed = delta.width * delta.height - delta.histogram()[0]
    assert 30 < changed < delta.width * delta.height / 2
    immediate_bounds = delta.getbbox()
    assert immediate_bounds and loose["sha256"] != fitted["sha256"]
    page.screenshot(path=output/"loose-view.png")
    operate(button)
    page.screenshot(path=output/"fitted-view.png")
    # Scenic travel restores the original camera and lens with a fresh workbench.
    operate(page.locator("#inspect-scenic"))
    expect(button).to_be_hidden()
    operate(page.locator("#inspect-scenic-return"))
    expect(button).to_have_text("Fit spoke")
    expect(button).to_have_attribute("aria-pressed", "false")
    expect(zoom).to_have_attribute("aria-pressed", "true")
    assert page.evaluate("postcardPose") == initial
    operate(button)
    walk(page, (1.23, 6.43))
    expect(button).to_be_hidden()
    walk(page, (-1.40, 6.43))
    expect(button).to_have_text("Fit spoke")
    expect(button).to_have_attribute("aria-pressed", "false")
    operate(button)
    page.locator("#inspect-close").click()
    page.locator("#inspect-lobby").click()
    expect(zoom).to_be_enabled()
    expect(button).to_be_hidden()
    assert not errors, errors
    record = dict(device=device, viewport=viewport, renderer="Canvas" if device=="software" else "WebGL",
                  pose=initial, frame=loose["frame"], postcardSha256={p["file"]:p["sha256"] for p in (loose,fitted,restored)},
                  immediateChangedPixels=changed, immediateBounds=immediate_bounds, immediateRestoredExact=True,
                  completedWalkClueChecked=True, scenicReturnAndReentryChecked=True, browserErrors=errors)
    (output/"result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    context.close()
    print("PASS", device, "spoke fitting, postcards, camera, zoom and return")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("output", type=Path)
    parser.add_argument("--device", choices=["keyboard", "software", "touch"], required=True)
    parser.add_argument("--channel")
    args = parser.parse_args()
    flag = "--disable-webgl" if args.device == "software" else "--enable-unsafe-swiftshader"
    with sync_playwright() as pw, pw.chromium.launch(channel=args.channel, args=[flag]) as browser:
        check(browser, args.origin, args.output, args.device)
