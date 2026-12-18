"""Check Rime Ferry's receiver, frozen gate and quay loop with touch and keyboard."""
import argparse
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from frontline_render_check import write
from platform_tour_check import OBSERVE, WALK


LOOP = [('Ferry receiver', 'Trace signal'), ('Frozen gate', 'Quay view'), ('Waiting ferry', 'Receiver')]


def inspect(browser, url, output, width):
    touch = width == 320
    page = browser.new_page(viewport={'width': width, 'height': 568 if touch else 790},
                            is_mobile=touch, has_touch=touch, accept_downloads=True)
    page.set_default_timeout(10000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url.rstrip('/') + '/?world=stockholm', wait_until='domcontentloaded')
    panel = page.locator('#inspect-platform')
    clue = page.locator('#inspect-arrival-text')
    magnifier = page.locator('#inspect-magnify')

    def activate(control):
        button = page.locator('#' + control)
        expect(button).to_be_visible()
        if touch:
            expect(button).to_be_in_viewport()
            button.tap()
        else:
            if control == 'inspect-platform':
                for _ in range(100):
                    if page.evaluate('document.activeElement.id') == control:
                        break
                    page.keyboard.press('Tab')
                expect(button).to_be_focused()
            else:
                button.focus()
            page.keyboard.press('Enter')

    def pose(zoom=False):
        page.wait_for_function('z=>window.visit?.zoom === z', arg=zoom)
        expect(magnifier).to_have_attribute('aria-pressed', str(zoom).lower())
        return page.evaluate('visit')

    def postcard(stop):
        with page.expect_download() as download:
            activate('inspect-postcard')
        photo = download.value
        assert photo.failure() is None and photo.suggested_filename == 'arda-stockholm-postcard.png'
        expect(page.locator('#journal-postcard-label')).to_have_text('Rime Ferry · ' + stop)

    activate('arda-intro-skip')
    page.evaluate(OBSERVE)
    activate('inspect-lobby')
    expect(panel).to_be_hidden()
    expect(page.locator('#inspect-frontline')).to_have_text('Visit front line')
    activate('inspect-frontline')
    expect(page.locator('#inspect-frontline')).to_have_text('Visit crossing')
    activate('inspect-frontline')
    visits, initial = [], {}
    for reverse in (False, True):
        if reverse:
            activate('inspect-reverse')
        expect(panel).to_be_hidden()
        saved_clue = clue.inner_text()
        activate('inspect-magnify')
        saved = pose(True)
        activate('inspect-cover')
        for stop, action in LOOP:
            expect(clue).to_contain_text(stop + ' · ')
            expect(panel).to_have_text(action)
            frame = pose()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert all(math.isfinite(frame[key]) for key in ('x', 'z', 'yaw', 'y'))
            if stop == 'Ferry receiver':
                assert (frame['x'], frame['z']) == (5.661, -4.914)
            if stop == 'Frozen gate':
                assert (frame['x'], frame['z']) == (0, -22.25) and abs(math.cos(frame['yaw']) + 1) < 1e-6
            if reverse:
                assert frame == initial[stop], (stop, frame, initial[stop])
            else:
                initial[stop] = frame
            if stop == 'Waiting ferry':
                assert (frame['x'], frame['z']) == (6, -27)
                assert abs(math.cos(frame['yaw'] - math.atan2(-6.35, -19)) - 1) < 1e-8
            movement = page.evaluate(WALK)
            assert movement['clearance'] >= .45 and movement['metres'] > .999, (stop, movement)
            image = f"{stop.lower().replace(' ', '-')}-{'return' if reverse else 'first'}-{width}.jpg"
            page.screenshot(path=output / image, quality=91)
            if stop != 'Ferry receiver':
                postcard(stop)
            activate('inspect-magnify')
            detail = pose(True)
            assert (detail['x'], detail['z'], detail['yaw']) == (frame['x'], frame['z'], frame['yaw'])
            if stop == 'Waiting ferry':
                activate('inspect-scenic')
                expect(panel).to_be_hidden()
                activate('inspect-scenic-return')
                assert pose(True) == detail
                expect(clue).to_contain_text(stop + ' · ')
            visits.append(dict(stop=stop, reverse=reverse, pose=frame, walk=movement, photo=image))
            activate('inspect-platform')
        expect(clue).to_contain_text('Ferry receiver · ')
        assert pose() == initial['Ferry receiver']
        activate('inspect-platform')
        expect(clue).to_contain_text('Frozen gate · ')
        activate('inspect-district')
        expect(panel).to_be_hidden()
        expect(clue).to_have_text(saved_clue)
        assert pose(True) == saved
    # Advancing the main tour from the detour must dismiss the optional loop.
    activate('inspect-cover')
    activate('inspect-platform')
    activate('inspect-frontline')
    expect(panel).to_be_hidden()
    expect(clue).not_to_contain_text('Frozen gate · ')
    next_stop = clue.inner_text()
    assert not errors, errors
    revision = page.evaluate('arena.mapRevision')
    page.close()
    return dict(width=width, touch=touch, revision=revision, visits=visits, savedReturns=2,
                postcards=4, scenicReturns=2, nextStop=next_stop, pageErrors=errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        results = [inspect(browser, args.url, args.output, width) for width in (320, 1120)]
    write(args.output / 'ferry-tour.json', results)
    print('PASS two approaches on both layouts, 12 regular-zoom photographs, 8 postcards, 4 scenic and 4 crossing returns.')
