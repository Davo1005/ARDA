"""Inspect both directions of Coil Market's locker circuit and its two end prints."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from coil_start_check import LOAD
from frontline_render_check import OPEN, write
from platform_tour_check import OBSERVE, WALK

STOPS = {'Paper crane': (.05, -17.55), 'Pinwheel': (-3.78, -21.5),
         'Wing scan': (.05, -25.45), 'Missing blade': (4.03, -21.5)}


def inspect(browser, url, output, width):
    touch = width == 320
    page = browser.new_page(viewport={'width':width, 'height':568 if touch else 790},
                            is_mobile=touch, has_touch=touch, accept_downloads=True)
    errors, visits = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(9000)
    page.goto(url.rstrip('/') + '/?world=tokyo', wait_until='domcontentloaded')

    def click(name):
        button = page.locator('#' + name)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.focus()
            page.keyboard.press('Enter')

    def pose(zoom=False):
        page.wait_for_function('on=>window.visit?.zoom===on', arg=zoom)
        return page.evaluate('visit')

    click('arda-intro-skip')
    page.evaluate(OBSERVE)
    click('inspect-lobby')
    panel = page.locator('#inspect-platform')
    clue = page.locator('#inspect-arrival-text')
    expect(panel).to_be_hidden()
    click('inspect-frontline')
    click('inspect-frontline')
    for reverse in (False, True):
        if reverse:
            click('inspect-reverse')
        click('inspect-magnify')
        saved = pose(True)
        old_clue = clue.inner_text()
        click('inspect-cover')
        relay = pose()
        names = ['Courier lockers', *(reversed(STOPS) if reverse else STOPS)]
        for name, action in zip(names, [*names[1:], 'Locker bank']):
            expect(clue).to_contain_text(name + ' · ')
            expect(panel).to_have_text(action)
            expect(panel).to_have_attribute('title', 'Courier lockers' if action == 'Locker bank' else action)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            frame = pose()
            assert frame['y'] == 0 and not frame['crouch']
            if name in STOPS:
                assert (frame['x'], frame['z']) == STOPS[name]
            travel = page.evaluate(WALK)
            assert travel['clearance'] >= .45 and travel['metres'] > .999 and abs(travel['rise']) < 1e-6, (name, travel)
            record = dict(name=name, reverse=reverse, pose=frame, travel=travel)
            click('inspect-magnify')
            detail = pose(True)
            assert detail['crouch'] == (name in STOPS)
            if name == ('Missing blade' if reverse else 'Pinwheel'):
                record['photo'] = f'visit-{"east" if reverse else "west"}-{width}.jpg'
                page.screenshot(path=output / record['photo'], quality=93)
                with page.expect_download() as download:
                    click('inspect-postcard')
                assert download.value.failure() is None
                expect(page.locator('#journal-postcard-label')).to_have_text('Coil Market · ' + name)
                click('inspect-scenic')
                expect(panel).to_be_hidden()
                click('inspect-scenic-return')
                assert pose(True) == detail
            visits.append(record)
            click('inspect-platform')
        assert pose() == relay
        # Leave midway through a second circuit, with a different camera active.
        click('inspect-platform')
        click('inspect-district')
        expect(panel).to_be_hidden()
        assert pose(True) == saved
        expect(clue).to_have_text(old_clue)
    click('inspect-cover')
    click('inspect-platform')
    click('inspect-frontline')
    expect(panel).to_be_hidden()
    expect(clue).to_contain_text('Survey array')
    assert not errors, errors
    revision = page.evaluate('arena.mapRevision')
    page.close()
    return dict(width=width, touch=touch, revision=revision, visits=visits,
                savedReturns=2, postcards=2, scenicReturns=2, nextStop='Survey array', pageErrors=errors)


CAMERAS = """async () => {
    const {platformViews,coverView} = await import('/frontline-tour.js');
    return platformViews('tokyo',view.scene,coverView('tokyo',view.scene),false).slice(1);
}"""

PHOTO = """async ({cam,zoom}) => {
    view.environmentDetail = 1;
    view.exploreMagnified = zoom;
    for (let i=0; i<3; i++) {
        view.render({...cam,id:'observer',team:'amber',modelId:'wayfinder',activeSlot:19,
            grounded:true,walkPhase:0,walkAmount:0,y:0,crouching:zoom},[],cam.yaw,4500,false);
        await new Promise(requestAnimationFrame);
    }
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def pictures(browser, before, after, output):
    results = {}
    for version, url in [('after', after), ('before', before)]:
        page = browser.new_page(viewport={'width': 800, 'height': 450})
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD, 'tokyo')['revision']
        if version == 'after':
            cameras = page.evaluate(CAMERAS)
            assert [cam['name'] for cam in cameras] == list(STOPS)
        photos = []
        for engine in ['webgl', 'canvas']:
            if engine == 'canvas':
                page.evaluate('()=>{view.depot=null}')
            for tag, cam in zip(['crane', 'west', 'sorter', 'east'], cameras):
                for zoom in [False, True]:
                    if tag in ('crane', 'sorter') and (not zoom or engine == 'canvas'):
                        continue
                    if engine == 'canvas' and not zoom:
                        continue
                    data = page.evaluate(PHOTO, dict(cam=cam, zoom=zoom))
                    file = f'{engine}-{version}-{tag}-{2 if zoom else 1}x.png'
                    (output / file).write_bytes(base64.b64decode(data))
                    photos.append(dict(name=cam['name'], file=file, engine=engine, zoom=zoom))
        page.close()
        results[version] = dict(revision=revision, photos=photos)
    return dict(cameras=cameras, **results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        data = pictures(browser, args.before, args.after, args.output)
        data['tours'] = [inspect(browser, args.after, args.output, w) for w in (320, 1120)]
        assert all(t['revision'] == data['after']['revision'] for t in data['tours'])
        write(args.output / 'panels.json', data)
        print('PASS both approaches, 20 stops, 4 postcards, 4 scenic and crossing returns, 8 photo pairs.')
