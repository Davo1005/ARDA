"""Walk the Switchyard interlock and both drawer faces using touch and keyboard."""
import argparse
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from frontline_render_check import write
from platform_tour_check import OBSERVE, WALK


STOPS = {
    'Tram interlock': (.04, -4.94),
    'Hand switch': (-10.47, 0),
    'Flag locker': (10.5, -.31),
    'Track reader': (10.47, 0),
    'Flag scan': (10.5, .31),
}


def inspect(browser, url, output, width, twinfare=False, spindle=False):
    stops = {}
    for name, position in STOPS.items():
        stops[name] = position
        if twinfare and name == 'Hand switch':
            stops.update({'Ticket punch': (-10.5, -.31), 'Fare scan': (-10.5, .31)})
    touch = width == 320
    page = browser.new_page(viewport={'width': width, 'height': 568 if touch else 790},
                            is_mobile=touch, has_touch=touch, accept_downloads=True)
    page.set_default_timeout(10000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url.rstrip('/') + '/?world=depot', wait_until='domcontentloaded')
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
        assert photo.failure() is None and photo.suggested_filename == 'arda-depot-postcard.png'
        expect(page.locator('#journal-postcard-label')).to_have_text('Switchyard · ' + stop)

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
        panels = list(stops)[1:]
        if reverse:
            panels.reverse()
        route = ['Tram interlock', *panels]
        for stop, action in zip(route, [*panels, 'Interlock'], strict=True):
            expect(clue).to_contain_text(stop + ' · ')
            if spindle and stop in ('Ticket punch', 'Fare scan'):
                expect(clue).to_contain_text('red crank' if stop == 'Ticket punch' else 'bare pin')
            expect(panel).to_have_text(action)
            frame = pose()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert all(math.isfinite(frame[key]) for key in ('x', 'z', 'yaw', 'y'))
            assert (frame['x'], frame['z']) == stops[stop] and frame['y'] == 0, (stop, frame)
            if reverse:
                assert frame == initial[stop], (stop, frame, initial[stop])
            else:
                initial[stop] = frame
            movement = page.evaluate(WALK)
            assert movement['clearance'] >= .45 and movement['metres'] > .999, (stop, movement)
            image = f"{stop.lower().replace(' ', '-')}-{'return' if reverse else 'first'}-{width}.jpg"
            page.screenshot(path=output / image, quality=91)
            if stop != 'Tram interlock':
                postcard(stop)
            activate('inspect-magnify')
            detail = pose(True)
            assert (detail['x'], detail['z'], detail['yaw']) == (frame['x'], frame['z'], frame['yaw'])
            if stop != 'Tram interlock':
                assert detail['crouch'], (stop, detail)
            closeup = image[:-4] + '-2x.jpg'
            page.screenshot(path=output / closeup, quality=91)
            if stop == 'Flag scan' or stop == 'Fare scan':
                activate('inspect-scenic')
                expect(panel).to_be_hidden()
                activate('inspect-scenic-return')
                assert pose(True) == detail
                expect(clue).to_contain_text(stop + ' · ')
            visits.append(dict(stop=stop, clue=clue.inner_text(), reverse=reverse, pose=frame, walk=movement, photo=image, detail=closeup))
            activate('inspect-platform')
        expect(clue).to_contain_text('Tram interlock · ')
        assert pose() == initial['Tram interlock']
        activate('inspect-platform')
        expect(clue).to_contain_text(panels[0] + ' · ')
        activate('inspect-district')
        expect(panel).to_be_hidden()
        expect(clue).to_have_text(saved_clue)
        assert pose(True) == saved
    # Advancing the main tour from the detour must dismiss the optional loop.
    activate('inspect-cover')
    activate('inspect-platform')
    activate('inspect-frontline')
    expect(panel).to_be_hidden()
    expect(clue).not_to_contain_text(panels[0] + ' · ')
    next_stop = clue.inner_text()
    assert not errors, errors
    revision = page.evaluate('arena.mapRevision')
    page.close()
    return dict(width=width, touch=touch, revision=revision, visits=visits, savedReturns=2,
                postcards=len(visits)-2, scenicReturns=4 if twinfare else 2, nextStop=next_stop, pageErrors=errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--twinfare', action='store_true', help='Include the west ticket benches')
    parser.add_argument('--spindle', action='store_true', help='Check both cord clues on the complete ticket walk')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        results = [inspect(browser, args.url, args.output, width, args.twinfare or args.spindle, args.spindle) for width in (320, 1120)]
    report = 'twinfare-tour.json' if args.twinfare else 'flagman-tour.json'
    if args.spindle:
        report = 'spindle-tour.json'
    write(args.output / report, results)
    print('PASS both directions on both layouts,', sum(len(r['visits']) for r in results), 'visits')
