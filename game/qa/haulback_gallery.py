"""Open the rescue comparison from disk and check all offline controls."""
import argparse
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from frontline_render_check import write

PAGE = Path(__file__).resolve().parents[1]/'verification/arda-worlds/haulback/index.html'


def check(browser, width, output):
    page = browser.new_page(viewport=dict(width=width, height=820), has_touch=width == 320)
    errors, images = [], set()
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.context.set_offline(True)
    page.goto(PAGE.as_uri())
    page.screenshot(path=output/f'page-{width}.png', full_page=True)
    for option in page.locator('#mode option').all():
        page.select_option('#mode', option.get_attribute('value'))
        for button in page.locator('nav button').all()[1:]:
            button.click()
            photos = page.evaluate("""async()=>{
               await Promise.all([...document.images].map(img=>img.decode()));
               if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow');
               if(![...document.images].every(i=>i.naturalWidth===960 && i.naturalHeight===540))
                   throw Error('size');
               return [...document.images].map(i=>i.src.split('/film/')[1]);
            }""")
            assert photos[0].split('-')[:2] == photos[1].split('-')[:2]
            images.update(photos)
    for cut in (100, 50, 0):
        page.locator(f'[data-cut="{cut}"]').click()
        assert page.locator('#divider').input_value() == str(cut)
        assert page.locator('#rail').is_visible() == (cut == 50)
    page.locator('#divider').press('ArrowRight')
    assert page.locator('#divider').input_value() == '1'
    page.locator('nav button').first.click()
    page.evaluate('document.querySelector("#picture").decode()')
    assert page.locator('#picture').get_attribute('src') == 'film/haulback.webp'
    assert page.locator('#divider').is_hidden()
    page.locator('#again').click()
    page.locator('#freeze').click()
    assert page.locator('#divider').is_visible()
    assert not errors and len(images) == 24, (errors, images)
    page.close()
    return dict(width=width, stills=len(images), errors=errors, controls=[100, 50, 0, 1], movie=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with Image.open(PAGE.parent/'film/haulback.webp') as movie:
        assert movie.is_animated and movie.size == (960, 540)
        frames = movie.n_frames
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--disable-gpu']) as browser:
        results = [check(browser, width, args.output) for width in (320, 1120)]
    print(frames, results)
    write(args.output/'gallery.json', dict(frames=frames, widths=results))
