"""Check the moving star on the photographic plate through the real exhibit switch."""
import argparse
import base64
import json
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import expect, sync_playwright


def star_changes(first, other):
    """Locate bright clusters in one direction, ignoring individual snowflakes."""
    diff = ImageChops.subtract(first.convert('L'), other.convert('L'))
    points = {(i % diff.width, i // diff.width)
              for i, value in enumerate(diff.tobytes()) if value > 95}
    groups = []
    while points:
        frontier = [points.pop()]
        area = sx = sy = 0
        while frontier:
            x, y = frontier.pop()
            area += 1
            sx += x
            sy += y
            for pt in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if pt in points:
                    frontier.append(pt)
                    points.remove(pt)
        # The star covers about 25 pixels on the smallest frame. Snow
        # particles remain below ten even in the wide view.
        if area >= 14:
            groups.append(dict(area=area, x=round(sx/area, 2), y=round(sy/area, 2)))
    return groups


def check_width(browser, url, output, width):
    page = browser.new_page(viewport=dict(width=width, height=820), has_touch=width == 320)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(15000)
    page.goto(url.rstrip('/') + "/?world=observatory", wait_until="domcontentloaded")

    def use(control):
        button = page.locator('#' + control)
        expect(button).to_be_visible(timeout=15000)
        expect(button).to_be_enabled()
        if width == 320:
            button.tap()
        else:
            button.focus()
            button.press('Enter')

    for name in ('arda-intro-skip', 'inspect-lobby', 'inspect-place'):
        use(name)
    state = page.locator('#inspect-exposure')
    zoom = page.locator('#inspect-magnify')
    expect(state).to_be_visible()
    rows = []
    for mag in (1, 2):
        if mag == 2:
            use('inspect-magnify')
        frames = []
        for v in (1, 2, 1):
            if frames:
                use('inspect-exposure')
            expect(state).to_have_text('Exposure ' + 'I'*v)
            expect(state).to_have_attribute('aria-pressed', str(v == 2).lower())
            expect(zoom).to_have_attribute('aria-pressed', str(mag == 2).lower())
            data = page.locator('#inspect-view').evaluate("c=>c.toDataURL().split(',')[1]")
            frames.append(Image.open(BytesIO(base64.b64decode(data))).convert('RGB'))
        first, second, back = frames
        original = star_changes(first, second)
        shifted = star_changes(second, first)
        assert len(original) == len(shifted) == 1, (width, mag, original, shifted)
        assert shifted[0]['x'] > original[0]['x'] and shifted[0]['y'] > original[0]['y']
        assert not star_changes(first, back) and not star_changes(back, first)
        assert not errors, errors
        pair = Image.new('RGB', (first.width*2+2, first.height), '#f0b45e')
        pair.paste(first)
        pair.paste(second, (first.width+2, 0))
        filename = f'plates-{width}-{mag}x.png'
        pair.save(output / filename)
        rows.append(dict(width=width, zoom=mag, original=original[0], shifted=shifted[0],
                         restored=True, preview=filename, pageErrors=errors))
    page.close()
    return rows


def check(url, output):
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        rows = [row for width in (320, 1120) for row in check_width(browser, url, output, width)]
    (output / 'plates.json').write_bytes((json.dumps(rows, indent=2) + '\n').encode())
    print('Exposure I, II and return passed at both zoom levels on touch and keyboard.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.url, args.output)
