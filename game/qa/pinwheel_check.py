"""Inspect the locker and loft circuits in both directions and compare the artwork."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from coil_start_check import LOAD
from frontline_render_check import OPEN, write
from platform_tour_check import OBSERVE, WALK

CIRCUITS = {
    'tokyo': dict(
        name='Coil Market', start='Courier lockers', end='Locker bank', advance='Survey array',
        stops={'Paper crane': (.05, -17.55), 'Pinwheel': (-3.78, -21.5),
               'Wing scan': (.05, -25.45), 'Missing blade': (4.03, -21.5)},
        tags=['crane', 'west', 'sorter', 'east'], postcards=['Pinwheel', 'Missing blade'],
        low=['Paper crane', 'Pinwheel', 'Wing scan', 'Missing blade']),
    'harbor': dict(
        name='Breakwater', start='Life ring locker', end='Life ring', advance='Charge bank',
        stops={'Water run': (-10, -8.48), 'Brass key': (-3.42, 0),
               'Patrol eye': (-3.42, 0), 'Paper boat': (-10, 8.48)},
        tags=['tug', 'key', 'eye', 'boat'], postcards=['Water run', 'Paper boat'],
        low=['Water run', 'Paper boat']),
}


def inspect(browser, url, output, width, world):
    circuit = CIRCUITS[world]
    stops = circuit['stops']
    touch = width == 320
    page = browser.new_page(viewport={'width':width, 'height':568 if touch else 790},
                            is_mobile=touch, has_touch=touch, accept_downloads=True)
    errors, visits = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(9000)
    page.goto(url.rstrip('/') + '/?world=' + world, wait_until='domcontentloaded')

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
        names = [circuit['start'], *(reversed(stops) if reverse else stops)]
        for name, action in zip(names, [*names[1:], circuit['end']]):
            expect(clue).to_contain_text(name + ' · ')
            expect(panel).to_have_text(action)
            expect(panel).to_have_attribute('title', circuit['start'] if action == circuit['end'] else action)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            frame = pose()
            assert frame['y'] == 0 and not frame['crouch']
            if name in stops:
                assert (frame['x'], frame['z']) == stops[name]
            travel = page.evaluate(WALK)
            assert travel['clearance'] >= .45 and travel['metres'] > .999 and abs(travel['rise']) < 1e-6, (name, travel)
            record = dict(name=name, reverse=reverse, pose=frame, travel=travel)
            click('inspect-magnify')
            detail = pose(True)
            assert detail['crouch'] == (name in circuit['low'])
            if name == circuit['postcards'][int(reverse)]:
                record['photo'] = f'visit-{circuit["tags"][list(stops).index(name)]}-{width}.jpg'
                page.screenshot(path=output / record['photo'], quality=93)
                with page.expect_download() as download:
                    click('inspect-postcard')
                assert download.value.failure() is None
                expect(page.locator('#journal-postcard-label')).to_have_text(circuit['name'] + ' · ' + name)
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
    expect(clue).to_contain_text(circuit['advance'])
    assert not errors, errors
    revision = page.evaluate('arena.mapRevision')
    page.close()
    return dict(width=width, touch=touch, revision=revision, visits=visits,
                savedReturns=2, postcards=2, scenicReturns=2, nextStop=circuit['advance'], pageErrors=errors)


CAMERAS = """async world => {
    const {platformViews,coverView} = await import('/frontline-tour.js');
    return platformViews(world,view.scene,coverView(world,view.scene),false).slice(1);
}"""

PHOTO = """async ({cam,zoom}) => {
    view.environmentDetail = 1;
    view.exploreMagnified = zoom;
    for (let i=0; i<3; i++) {
        view.render({...cam,id:'observer',team:'amber',modelId:'wayfinder',activeSlot:19,
            grounded:true,walkPhase:0,walkAmount:0,y:0,crouching:zoom && cam.lowPanel},[],cam.yaw,4500,false);
        await new Promise(requestAnimationFrame);
    }
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def pictures(browser, before, after, output, world):
    circuit = CIRCUITS[world]
    results = {}
    for version, url in [('after', after), ('before', before)]:
        page = browser.new_page(viewport={'width': 800, 'height': 450})
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD, world)['revision']
        if version == 'after':
            cameras = page.evaluate(CAMERAS, world)
            assert [cam['name'] for cam in cameras] == list(circuit['stops'])
        photos = []
        for engine in ['webgl', 'canvas']:
            if engine == 'canvas':
                page.evaluate('()=>{view.depot=null}')
            for tag, cam in zip(circuit['tags'], cameras):
                for zoom in [False, True]:
                    if cam['name'] not in circuit['postcards'] and (not zoom or engine == 'canvas'):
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
    parser.add_argument('--world', choices=CIRCUITS, default='tokyo')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        data = pictures(browser, args.before, args.after, args.output, args.world)
        data['tours'] = [inspect(browser, args.after, args.output, w, args.world) for w in (320, 1120)]
        assert all(t['revision'] == data['after']['revision'] for t in data['tours'])
        write(args.output / 'panels.json', data)
        print('PASS both approaches, 20 stops, 4 postcards, 4 scenic and crossing returns, 8 photo pairs.')
