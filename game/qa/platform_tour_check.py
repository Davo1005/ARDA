"""Check the Rosevault panel loop, saved approach, zoom, and postcard on keyboard and touch."""
import argparse
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from frontline_render_check import write
from platform_cover_check import STOPS

# Two photographs sit close to a ramp or return edge. The interactive
# cameras leave a full metre of unobstructed travel in front of the lens.
WALK_INS = {(0, False): (-7.7, 0), (1, True): (1.6, 14.2)}


NAMES = ['Platform relay', 'Station name', 'Departure board', 'Points levers',
         'Left luggage', 'Platform 02', 'Ticket punch', 'Optical gate']

OBSERVE = """async () => {
    const {ArenaView} = await import('/arena.js');
    const draw = ArenaView.prototype.render;
    ArenaView.prototype.render = function(p,...args) {
        const frame = draw.call(this,p,...args);
        if (this.canvas.id === 'inspect-view') {
            window.visit = {x:p.x,y:p.y,z:p.z,yaw:p.yaw,crouch:!!p.crouching,zoom:this.exploreMagnified};
            window.arena = this.layout;
        }
        return frame;
    };
}"""

WALK = """async () => {
    const {SoloCamera} = await import('/solo-camera.js');
    const camera = new SoloCamera(arena,visit);
    const clearance = Math.min(...arena.blocks.map(b =>
        Math.max(Math.abs(b.x-visit.x)-b.w/2,Math.abs(b.z-visit.z)-b.d/2)));
    camera.setKey('KeyW',true);
    let pose = visit;
    for(let i=0;i<10;i++) pose = camera.step(1/60);
    return {clearance,metres:Math.hypot(visit.x-pose.x,visit.z-pose.z),rise:pose.y};
}"""


def inspect(browser, url, output, width):
    touch = width == 320
    page = browser.new_page(viewport={'width':width, 'height':568 if touch else 790},
                            is_mobile=touch, has_touch=touch, accept_downloads=True)
    errors, visits = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(9000)
    page.goto(url.rstrip('/') + '/?world=yerevan', wait_until='domcontentloaded')

    def click(name):
        button = page.locator('#' + name)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            expect(button).to_be_enabled()
            button.press('Enter')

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
        for i, name in enumerate(NAMES):
            target = 'Rosevault' if i == 1 else name
            expect(clue).to_contain_text(target + ' · ')
            expect(panel).to_have_attribute('title', NAMES[(i+1) % len(NAMES)])
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            frame = pose()
            assert frame['y'] == 0 and not frame['crouch']
            if i == 1:
                assert frame['x'] == -.5 and frame['z'] == (23.8 if reverse else 2.2)
                assert abs(math.cos(frame['yaw']) - (-1 if reverse else 1)) < 1e-6
            elif i > 1:
                screen = (1, 6, 2, 0, 3, 5)[i-2]
                assert (frame['x'], frame['z']) == WALK_INS.get((screen, reverse), STOPS[screen][int(reverse)])
            travel = page.evaluate(WALK)
            assert travel['clearance'] >= .45 and travel['metres'] > .999 and abs(travel['rise']) < 1e-6, (name, travel)
            record = dict(name=name, reverse=reverse, pose=frame, travel=travel)
            suffix = ('return' if reverse else 'first') + '-' + str(width)
            label = {'Departure board': 'board', 'Ticket punch': 'ticket', 'Optical gate': 'lens',
                     'Points levers': 'points', 'Left luggage': 'bell', 'Platform 02': 'letter'}.get(name)
            if name == 'Left luggage':
                expect(clue).to_contain_text('two bare ends' if reverse else 'copper coil')
            if name in ('Points levers', 'Platform 02'):
                expect(clue).to_contain_text(('clamps' if reverse else 'keys') if name == 'Points levers'
                                             else ('barcode' if reverse else 'wax seal'))
            if label:
                record['clue'] = clue.inner_text()
                record['photo'] = f'{label}-{suffix}.jpg'
                page.screenshot(path=output / record['photo'], quality=91)
            if i == 1:
                record['photo'] = f'visit-{suffix}.jpg'
                page.screenshot(path=output / record['photo'], quality=91)
            if i == 1 or name == 'Left luggage':
                with page.expect_download() as download:
                    click('inspect-postcard')
                assert download.value.failure() is None
                expect(page.locator('#journal-postcard-label')).to_have_text(f'Rosevault · {name}')
            click('inspect-magnify')
            detail = pose(True)
            if i == 1:
                assert detail['y'] == 2.12
                record['zoomPhoto'] = f'zoom-{suffix}.jpg'
                page.screenshot(path=output / record['zoomPhoto'], quality=91)
                click('inspect-scenic')
                expect(panel).to_be_hidden()
                click('inspect-scenic-return')
                assert pose(True) == detail
            elif i > 1:
                assert detail['crouch']
                if label:
                    record['zoomPhoto'] = f'{label}-zoom-{suffix}.jpg'
                    page.screenshot(path=output / record['zoomPhoto'], quality=91)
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
    expect(clue).to_contain_text('Field radio')
    assert not errors, errors
    revision = page.evaluate('arena.mapRevision')
    page.close()
    return dict(width=width, touch=touch, revision=revision, visits=visits,
                savedReturns=2, postcards=4, scenicReturns=2, nextStop='Field radio', pageErrors=errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        results = [inspect(browser, args.url, args.output, width) for width in (320, 1120)]
        write(args.output / 'panels.json', results)
        print('PASS both approaches, 32 camera checks, 8 postcards, 4 saved returns and direct advance')
