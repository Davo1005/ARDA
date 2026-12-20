"""Use the public Explore controls to brake, haul, replay and restore the Kestrel camera."""
import argparse
import hashlib
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from frontline_render_check import write
from place_postcard_check import download
from platform_tour_check import OBSERVE
from world_scenic_check import observe

WORLD = 'kestrel-cableway'
BUTTONS = ['story', 'story-other', 'story-third']


def run(browser, url, output, width, software=False, motion=False):
    touch = width == 320
    mode = 'canvas' if software else 'webgl'
    prefix = f"{mode}-{width}-{'motion' if motion else 'still'}"
    page = browser.new_page(viewport=dict(width=width, height=568 if touch else 790),
                            is_mobile=touch, has_touch=touch, reduced_motion='no-preference' if motion else 'reduce')
    errors = []
    report = dict(mode=mode, width=width, motion=motion, visits=[], photos={}, errors=errors)
    page.set_default_timeout(16000)
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    if software:
        page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(k,...args){
          return k.includes("webgl") ? null : get.call(this,k,...args);
        }""")
    page.goto(url.rstrip('/')+'/?world='+WORLD, wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
        'window.viewer=this;window.car=p.haulback??null;window.arena ='))

    def control(name):
        return page.locator('#inspect-'+name)

    def press(name):
        button = control(name)
        expect(button).to_be_in_viewport()
        button.tap() if touch else button.press('Enter')

    def snap(name):
        path = output / f'{prefix}-{name}.jpg'
        data = page.screenshot(path=path, quality=94)
        report['photos'][path.name] = hashlib.sha256(data).hexdigest()

    def pick(label, slot=0, via='button'):
        button = control(BUTTONS[slot])
        expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if via == 'button':
            press(BUTTONS[slot])
        elif via == 'key':
            control('view').press(str(slot+1))
        else:
            rect = control('view').bounding_box()
            x, y = via
            px, py = rect['x'] + rect['width'] * x, rect['y'] + rect['height'] * y
            page.touchscreen.tap(px, py) if touch else page.mouse.click(px, py)
        height = control('view').bounding_box()['height']
        assert height >= 120, (label, height)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        report['visits'].append([label, slot, via, height])

    def stage(key, code=None):
        page.wait_for_function('([key,code])=>car?.stage===key && (code==null || car.code===code)', arg=[key, code])
        pose = page.evaluate('visit')
        assert (pose['x'], pose['z'], pose['y']) == (-5, -36, 5.96), pose
        assert page.evaluate('car.still') != motion
        assert page.evaluate('!!viewer.depot') != software
        assert page.evaluate('viewer.scene!==parked && viewer.scene.haulbackDuration===6100')
        if touch:
            for name in BUTTONS:
                box = control(name).bounding_box()
                assert not box or min(box['width'], box['height']) >= 44, box

    expect(control('lobby')).to_have_attribute('data-world-key', WORLD)
    press('lobby')
    page.wait_for_function("window.arena?.world==='kestrel-cableway' && window.visit?.zoom===false")
    page.evaluate('window.parked=viewer.scene')
    origin = page.evaluate('visit')
    for label in ('Signal car', 'Read lamp', 'Find cases', 'Check lens', 'Twin peaks', 'Short', 'Long', 'Short', 'Check car'):
        pick(label, int(label == 'Long'))
    expect(control('story')).to_have_text('Send again')
    expect(control('story-other')).to_have_text('New watch')
    snap('watch')
    pick('Bring home', 2)
    stage('ready', '')
    snap('ready')
    # At 2x the passenger lamp sits right of the shutter. At 1x use its button.
    rect = control('view').bounding_box()
    magnification = min(1.54, 2.5*rect['height']/rect['width'])
    pick('Read lamp', 2, (.5 + .297 * magnification, .49))
    stage('ready', 'sls')
    pick('Back to brake')
    pick('Long', 1)
    stage('alarm')
    snap('alarm')
    pick('Reset brake')
    pick('Short')
    pick('Short')
    stage('alarm')
    pick('Read lamp', 1)
    pick('Back to brake')
    pick('Short')
    pick('Long', 1)
    pick('Long', 1)
    stage('alarm')
    pick('Reset brake')
    press('magnify')
    page.wait_for_function('!visit.zoom')
    snap('wide')
    press('magnify')
    page.wait_for_function('visit.zoom')
    for label, slot, code in [('Short', 0, 's'), ('Long', 1, 'sl'), ('Short', 0, 'sls')]:
        pick(label, slot, 'button' if touch else 'key')
        stage('clear' if code == 'sls' else 'ready', code)
    if motion:
        page.wait_for_timeout(920)
    snap('clear')
    rect = control('view').bounding_box()
    magnification = min(1.54, 2.5*rect['height']/rect['width'])
    pick('Winch in', 0, (.5 - .34*magnification, .416))
    if motion:
        stage('travel')
        page.wait_for_function('car.elapsed>2820')
        snap('crossing')
    stage('home')
    expect(control('arrival-text')).to_contain_text('Safe landing')
    snap('home')
    if not software:
        report['postcard'] = download(page, WORLD, 'Safe landing', output/f'{prefix}-postcard.png')
    pick('Replay')
    stage('travel' if motion else 'home')
    pick('Again', 1)
    stage('ready', '')
    for label in ('Short', 'Long', 'Short', 'Winch in'):
        pick(label, int(label == 'Long'))
    stage('travel' if motion else 'home')
    pick('New watch', 2)
    expect(control('story')).to_have_text('Read lamp')
    page.wait_for_function('!car && viewer.scene===parked')
    press('frontline')
    expect(control('story')).to_have_text('Signal car')
    page.wait_for_function('p=>Object.keys(p).every(k=>typeof p[k]==="number" ? Math.abs(p[k]-visit[k])<1e-9 : p[k]===visit[k])', arg=origin)
    assert not errors, errors
    page.close()
    print(prefix, len(report['visits']), 'passed', flush=True)
    return report


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('output', type=Path)
    cli.add_argument('--single', choices=['320', '1120'])
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for software, motion in [(False, False), (False, True), (True, False)]:
            if args.single and (software or motion):
                continue
            for width in (320, 1120):
                if not args.single or int(args.single) == width:
                    results.append(run(browser, args.url, args.output, width, software, motion))
                    write(args.output/'controls.json', results)
