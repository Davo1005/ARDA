"""Check the five nursery flowers, the butterfly flight and both exits from the rail."""
import argparse
import hashlib
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from afterrain_tour_check import run as check_pump
from frontline_render_check import write
from platform_tour_check import OBSERVE


def nursery(browser, url, output, width, software=False, motion=False, baseline=False, underleaf=False):
    touch = width == 320
    mode = 'canvas' if software else 'webgl'
    page = browser.new_page(viewport=dict(width=width, height=568 if touch else 790),
                            has_touch=touch, is_mobile=touch,
                            reduced_motion='no-preference' if motion else 'reduce')
    page.set_default_timeout(15000)
    if software:
        page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext=function(k,...args){
            return k.includes("webgl") ? null : get.call(this,k,...args);
          }""")
    errors = []
    photos = {}
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.goto(url.rstrip('/')+'/?world=rain-gardens', wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    if underleaf:
        from world_scenic_check import observe
        observe(page)
    page.evaluate(OBSERVE.replace('window.arena =', 'window.viewer=this;window.bed=p.underleaf??null;window.flow=p.irrigation??null;window.arena ='))

    def control(name):
        return page.locator('#inspect-'+name)

    def choose(name, label=None):
        button = control(name)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        button.tap() if touch else button.press('Enter')

    def photo(name):
        path = output / f'{mode}-{width}-{name}.jpg'
        photo = page.screenshot(path=path, quality=94)
        photos[path.name] = hashlib.sha256(photo).hexdigest()

    def count(n):
        page.wait_for_function('n=>flow?.pollen?.length===n', arg=n)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    def point(slot):
        # Project the centre of the mature flower, independently of the picker.
        rect = control('view').bounding_box()
        assert rect['height'] >= 120
        scale = min(.77*rect['width'], 1.25*rect['height']) / (15.74-11.237)
        if page.evaluate('visit.zoom'):
            scale *= 2
        i = 2-slot
        sway = math.sin(4.4*3+i*1.37)
        return (rect['x']+rect['width']/2-(.449*i+.027*sway)*scale,
                rect['y']+rect['height']/2+(.993+1.33-(2.464-.081*abs(i)+.024*sway))*scale)

    def pick(slot):
        x, y = point(slot)
        if touch:
            page.touchscreen.tap(x, y)
        else:
            page.mouse.click(x, y)

    choose('lobby')
    page.wait_for_function('()=>window.visit && !visit.zoom')
    start = page.evaluate('visit')
    assert page.evaluate('!!viewer.depot') != software
    for button, label in [('thread','Divert rain'), ('story-other','Cross'), ('story-other','Right'),
                          ('story','Water'), ('story','Pink')]:
        choose(button, label)
    page.wait_for_function('flow?.stage==="bloom" && visit.zoom')
    report = dict(width=width, mode=mode, motion=motion, pose=page.evaluate('visit'), photos=photos)
    if baseline:
        assert page.evaluate('!flow.pollen')
        photo('before')
    else:
        count(0)
        expect(control('arrival-text')).to_contain_text('0/3')
        if not motion:
            photo('after')
        x, y = point(2)
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x, y+19)
        page.mouse.move(x, y)
        page.mouse.up()
        page.wait_for_timeout(110)
        count(0)
        pick(2)
        count(1)
        pick(2)
        expect(control('arrival-text')).to_contain_text('Already visited')
        count(1)
        if motion:
            page.wait_for_function('flow.elapsed/1000-flow.pollen[0].at>.22')
            photo('flight')
        for slot in [0, 4]:
            pick(slot)
        count(3)
        expect(control('arrival-text')).to_contain_text('Three flowers pollinated')
        queue = page.evaluate('flow.pollen')
        assert [s['slot'] for s in queue] == [2, 0, 4]
        assert all(b['at']-a['at'] >= .74999 for a, b in zip(queue, queue[1:]))
        if motion:
            page.wait_for_function('flow.elapsed/1000-flow.pollen[2].at>1.8')
        else:
            page.wait_for_timeout(110)
        report['taps'] = queue
        photo('landed' if motion else 'complete')
        pick(3)
        assert page.evaluate('flow.pollen') == queue
        choose('story-other', 'Replay')
        page.wait_for_function('flow?.stage==="water" && !flow.pollen')
        choose('story', 'Pink')
        count(0)
        choose('magnify')
        page.wait_for_function('!visit.zoom')
        for slot in [1, 3, 2]:
            pick(slot)
        count(3)
        report['unzoomed'] = page.evaluate('flow.pollen.map(x=>x.slot)')
        assert report['unzoomed'] == [1, 3, 2]
        choose('story-other', 'Replay')
        choose('story', 'Pink')
        count(0)
        for key in ['Digit5', 'Numpad3', 'Digit1']:
            page.keyboard.press(key)
        count(3)
        report['keys'] = page.evaluate('flow.pollen.map(x=>x.slot)')
        assert report['keys'] == [4, 2, 0]
        choose('story', 'Tray')
        page.wait_for_function('!flow')
        choose('tray', 'Lift cloth')
        expect(control('tray')).to_have_text('Lower cloth')
        if underleaf:
            from underleaf_tour import check_bed
            report['bed'] = check_bed(page, output, report, control, choose, pick, count)
    choose('frontline', 'Return to start')
    page.wait_for_function('p=>!flow && Object.keys(p).every(k=>visit[k]===p[k])', arg=start)
    page.close()
    assert not errors, errors
    print(width, mode, motion, list(photos), flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous')
    parser.add_argument('current')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        before = [nursery(browser, args.previous, args.output, w, baseline=True) for w in (1120, 320)]
        after = [nursery(browser, args.current, args.output, *row) for row in (
            (1120,), (320,), (1120, False, True), (320, True), (1120, True))]
        for old, new in zip(before, after[:2], strict=True):
            assert old['pose'] == new['pose']
            assert set(old['photos'].values()).isdisjoint(new['photos'].values())
        pump = [check_pump(browser, args.current, args.output, *row)
                for row in [(1120, False, True), (320, False), (320, True), (1120, True)]]
    write(args.output/'tour.json', dict(before=before, after=after, pump=pump))


if __name__ == '__main__':
    main()
