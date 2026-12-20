"""Check the local Wayfern comparison page with all network access disabled."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RELEASE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/wayfern'


def check_photos(root):
    expected = set()
    for era in ('before', 'after'):
        folder = root / 'photos' / era
        poses = json.loads((folder / 'poses.json').read_bytes())
        assert len(poses) == 64
        for name, record in poses.items():
            data = (folder / name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == record['sha256'], name
            expected.add(f'{era}/{name}')
    return expected


def check_view(browser, root, expected, width, output):
    page = browser.new_page(viewport=dict(width=width, height=820), has_touch=width == 320)
    errors, seen = [], set()
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.context.set_offline(True)
    page.goto((root / 'index.html').resolve().as_uri())
    page.screenshot(path=output / f'viewer-{width}.png', full_page=True)
    for button in page.locator('nav button').all():
        button.click()
        for angle in page.locator('#angle option').all():
            page.select_option('#angle', angle.get_attribute('value'))
            for mode in page.locator('#mode option').all():
                page.select_option('#mode', mode.get_attribute('value'))
                photos = page.evaluate("""async () => {
                  await Promise.all([...document.images].map(image => image.decode()));
                  if (document.documentElement.scrollWidth > innerWidth) throw Error('overflow');
                  const [a,b] = document.images;
                  if (a.naturalWidth !== b.naturalWidth || a.naturalHeight !== b.naturalHeight)
                    throw Error('mismatched dimensions');
                  return [a,b].map(image => image.src.split('/photos/')[1]);
                }""")
                assert photos[0].startswith('after/') and photos[0][6:] == photos[1][7:]
                seen.update(photos)
    for cut in (100, 50, 0):
        page.locator(f'[data-cut="{cut}"]').click()
        assert page.locator('input').input_value() == str(cut)
        assert page.locator('#divider').is_visible() == (cut == 50)
    page.locator('input').press('ArrowRight')
    assert page.locator('input').input_value() == '1'
    assert seen == expected and not errors, (expected ^ seen, errors)
    page.close()
    return dict(width=width, decoded=len(seen), errors=errors, controls=[100, 50, 0, 1])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path)
    cli.add_argument('--page', type=Path, default=RELEASE)
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    expected = check_photos(args.page)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--disable-gpu']) as browser:
        results = [check_view(browser, args.page, expected, width, args.output) for width in (320, 1120)]
    print(json.dumps(results))
    (args.output / 'gallery.json').write_bytes((json.dumps(results, indent=2)+'\n').encode())
