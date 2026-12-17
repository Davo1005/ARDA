"""Expand and restore each world's scenic view, including its lens and postcard."""
import argparse
import json
import math
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download
from world_scenic_check import observe


def check(browser, origin, folder, phone):
    viewport = {"width": 320, "height": 568} if phone else {"width": 1080, "height": 760}
    context = browser.new_context(viewport=viewport, has_touch=phone, is_mobile=phone)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(origin)
    page.locator("#arda-intro-skip").click()
    observe(page)
    view = page.locator("#inspect-view")
    toggle = page.locator("#inspect-expand")
    zoom = page.locator("#inspect-magnify")
    grid = page.get_by_role("button", name="Framing grid", include_hidden=True)
    lines = page.locator(".framing-grid")
    folder.mkdir(parents=True, exist_ok=True)
    worlds = page.request.get(origin + "/api/worlds").json()["worlds"]

    def activate(button):
        if phone:
            button.tap()
        else:
            button.focus()
            page.keyboard.press("Enter")

    def size():
        return view.evaluate("c=>[c.width,c.height]")

    def assert_same_pose(expected):
        actual = page.evaluate("scenicFrame.pose")
        assert actual[:3] == expected[:3], (expected, actual)
        assert abs(math.remainder(actual[3] - expected[3], math.tau)) < 1e-12, (expected, actual)

    def on_screen(button):
        return button.evaluate("""b=>{
            const r=b.getBoundingClientRect();
            return r.height >= 44 && b.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
        }""")

    results = []
    for index, world in enumerate(worlds):
        key = world["key"]
        page.locator("#world option").first.wait_for(state="attached")
        if not page.locator(f'#world option[value="{key}"]').count():
            activate(page.locator("#world-archive"))
        page.locator("#world").select_option(key)
        activate(page.locator("#inspect-lobby"))
        expect(toggle).to_have_accessible_name("Expand view")
        expect(grid).to_be_hidden()
        activate(page.locator("#inspect-scenic"))
        activate(zoom)
        pose = page.evaluate("scenicFrame.pose")
        caption = page.locator("#inspect-arrival-text").inner_text().split(". ")[0]
        normal = size()
        if phone:
            assert on_screen(toggle)
            activate(toggle)
        else:
            view.focus()
            page.keyboard.down("f")
            page.keyboard.down("f")
            page.keyboard.up("f")
        expect(toggle).to_have_accessible_name("Restore view")
        expect(view).to_be_focused()
        expect(zoom).to_have_attribute("aria-pressed", "true")
        assert_same_pose(pose)
        wide = size()
        assert wide[0] >= normal[0] and wide[1] > normal[1], (key, normal, wide)
        assert wide[1] > viewport["height"] * .7 and on_screen(toggle)
        if phone:
            assert all(on_screen(b) for b in page.locator("#inspect-touch button").all())
        if key == "rain-gardens":
            page.screenshot(path=folder/"expanded.png")
        expect(grid).to_have_attribute("aria-pressed", "false")
        expect(lines).to_be_hidden()
        assert on_screen(grid)
        activate(grid)
        expect(grid).to_have_attribute("aria-pressed", "true")
        expect(lines).to_be_visible()
        expect(view).to_be_focused()
        assert lines.bounding_box() == view.bounding_box()
        assert lines.evaluate("""g=>{
            const r=g.getBoundingClientRect();
            const vertical=getComputedStyle(g,'::before'), horizontal=getComputedStyle(g,'::after');
            return [vertical.left,vertical.right].every(x=>Math.abs(parseFloat(x)-r.width/3)<1) &&
                [horizontal.top,horizontal.bottom].every(y=>Math.abs(parseFloat(y)-r.height/3)<1) &&
                document.elementFromPoint(r.left+r.width/3,r.top+r.height/3).id==='inspect-view';
        }""")
        if key == "yerevan":
            page.screenshot(path=folder/"framing-grid.png")
            activate(grid)
            expect(lines).to_be_hidden()
            activate(grid)
            expect(lines).to_be_visible()
        photo = download(page, key, caption, folder/(key+".png"),
                         lambda: activate(page.locator("#inspect-postcard")))
        if phone:
            activate(toggle)
        else:
            page.keyboard.press("Escape" if index % 2 else "f")
        expect(toggle).to_have_accessible_name("Expand view")
        expect(view).to_be_focused()
        expect(zoom).to_have_attribute("aria-pressed", "true")
        assert_same_pose(pose)
        assert size() == normal
        expect(grid).to_be_hidden()
        expect(lines).to_be_hidden()
        if key == "rain-gardens":
            activate(page.locator("#station-walk-toggle"))
            stop = page.locator("#station-walk-stop")
            first = stop.inner_text()
            start = page.evaluate("scenicFrame.pose")
            activate(toggle)
            expect(stop).to_be_hidden()
            if phone:
                page.locator('#inspect-touch [data-key="ArrowUp"]').tap()
            else:
                page.keyboard.down("ArrowUp")
                page.wait_for_timeout(160)
                page.keyboard.up("ArrowUp")
            page.wait_for_function("pose => Math.hypot(scenicFrame.pose[0]-pose[0],scenicFrame.pose[2]-pose[2])>.04",arg=start)
            activate(toggle)
            expect(stop).to_have_text(first)
            expect(stop).to_be_visible()
            activate(page.locator("#journal-toggle"))
            page.locator("#journal-filter").select_option("landmarks")
            search = page.locator("#journal-landmark-search")
            search.fill("rain")
            search.press("f")
            expect(search).to_have_value("rainf")
            search.fill("rain")
            activate(toggle)
            expect(search).to_be_hidden()
            activate(toggle)
            expect(search).to_be_visible()
            expect(search).to_have_value("rain")
        activate(page.locator("#inspect-close"))
        results.append({"world":key,"normal":normal,"expanded":wide,"postcard":photo})
    assert len(results) == 24 and not errors
    (folder/"results.json").write_text(json.dumps({"viewport":viewport,"worlds":results,
        "poseAndLensRestored":True,"gridAtThirds":True,"browserErrors":errors}, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    context.close()
    print("PASS expanded view, current postcard and return in 24 worlds at", viewport, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--device", choices=["desktop","phone"], required=True)
    parser.add_argument("--channel", default="chrome")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        with pw.chromium.launch(channel=args.channel,args=["--enable-unsafe-swiftshader"]) as browser:
            check(browser, args.origin.rstrip("/"), args.evidence or Path(tmp), args.device=="phone")
