"""Open the offline comparison at three sizes and exercise every sample."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/undertow'
FILES = ['index.html', 'undertow.css', 'undertow.js', 'views/frames.js', 'loft/frames.js']


def test(browser, size, screenshots):
    page = browser.new_page(viewport=dict(zip(('width','height'), size)))
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('requestfailed', lambda r: errors.append(r.url))
    page.goto((ROOT / 'index.html').as_uri())
    assert page.locator('#index').inner_text() == 'Քայլ 217'
    page.keyboard.press('ArrowRight')
    assert page.locator('#next').is_disabled()
    page.keyboard.press('ArrowLeft')
    if screenshots:
        screenshots.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=screenshots / f'loft-{size[0]}.png',full_page=True)
    seen = page.evaluate("""async () => {
        const q = s => document.querySelector(s);
        const visible = new Set();
        const check = (ok, why) => { if (!ok) throw new Error(why); };
        for (const tab of document.querySelectorAll('[data-place]')) {
          tab.click();
          const salt = tab.dataset.place === 'salt';
          for (const mode of document.querySelectorAll('[data-view]')) {
            mode.click();
            const select = q('#trial');
            for (const option of select.options) {
              select.value = option.value;
              select.dispatchEvent(new Event('change'));
              check(q('#saved').textContent.includes('շուտ') === (salt ? option.index === 0 : option.index !== 2), 'timing');
              for (const button of document.querySelectorAll('[data-step]')) {
                button.click();
                const p = samples[index];
                check(button.getAttribute('aria-pressed') === 'true' && button.dataset.step === String(p.step), 'selected');
                for (const side of ['before','after']) {
                  const image = q('#'+side);
                  await image.decode();
                  check(image.naturalWidth === 640 && image.naturalHeight === 360, 'frame size');
                  check(image.src.endsWith(p[side]) && image.parentElement.href === image.src, 'photo source');
                }
                check(document.documentElement.scrollWidth <= innerWidth, 'width');
                check(p.view === mode.dataset.view, 'engine');
                visible.add(p.before);
              }
              check(q('#next').disabled, 'last frame');
              q('#back').click();
              check(!q('#next').disabled, 'previous frame');
            }
          }
        }
        return visible.size;
    }""")
    assert seen == 48 and not errors, (seen, errors)
    page.close()
    return dict(width=size[0],height=size[1],pairs=seen,errors=errors)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--screenshots',type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        results = dict(chrome=browser.version,files={f:sha256((ROOT/f).read_bytes()).hexdigest() for f in FILES},
                       tests=[test(browser, size, args.screenshots) for size in [(1280,880),(760,900),(320,640)]])
    (ROOT/'viewer.json').write_bytes((json.dumps(results, indent=2)+'\n').encode())
    print(results['tests'])
