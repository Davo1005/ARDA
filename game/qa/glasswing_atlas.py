"""Check all three Cerulean Lift atlas views before and after WebP compression."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageChops
from glint_capture import FRAME, LOAD, OPEN, VIEWS, sync_playwright, write


def capture(browser, url):
    key = 'lisbon'
    load = LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
    load = load.replace('view.art.skyline', 'view.art?.skyline')
    frame = FRAME.replace('hues.size];', 'hues.size,canvas.toDataURL().split(",")[1]];')
    page = browser.new_page(viewport=dict(width=960, height=540))
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(OPEN)
    revision = page.evaluate(load, key)
    shots = {}
    for pose in page.evaluate(VIEWS, key):
        photo, colours, raw = page.evaluate(frame, dict(pose=pose, modern=True))
        shots[pose['name']] = (base64.b64decode(photo), base64.b64decode(raw), colours)
    page.close()
    return revision, shots


def compare(a, b):
    one, two = [Image.open(BytesIO(blob)).convert('RGB') for blob in (a, b)]
    delta = ImageChops.difference(one, two)
    r, g, b = delta.split()
    hist = ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()
    return dict(pixels=sum(hist[1:]), strong=sum(hist[17:]), bounds=delta.getbbox(),
                peak=max(x for x, n in enumerate(hist) if n))


def run(before, after, output):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        a, old = capture(browser, before)
        b, new = capture(browser, after)
        assert a != b and old.keys() == new.keys() and len(old) == 3
        assert (a, old) == capture(browser, before)
        assert (b, new) == capture(browser, after)
    report = dict(before=a, after=b, views={})
    for key in old:
        p, q = old[key], new[key]
        changes = dict(raw=compare(p[1], q[1]), webp=compare(p[0], q[0]),
                       old=sha256(p[0]).hexdigest(), new=sha256(q[0]).hexdigest())
        report['views'][key] = changes
        print(key, changes)
    write(output, report)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('before')
    ap.add_argument('after')
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    run(args.before, args.after, args.output)
