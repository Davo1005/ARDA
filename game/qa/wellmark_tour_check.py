"""Put the missing well back on the village survey using Explore controls and the actual 3D sheet."""
import argparse
import base64
import hashlib
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from frontline_render_check import OPEN, write
from glint_capture import FRAME, LOAD
from platform_tour_check import OBSERVE
from place_postcard_check import download
from world_scenic_check import observe


def compare(browser, previous, current, output):
    # Keep the lens and exposure fixed. The old build has no survey at this point.
    frame = FRAME.replace('yaw:pose.yaw};', 'yaw:pose.yaw,survey:pose.survey};view.exploreMagnified=true;')
    shots = {}
    for era, url in [('before', previous), ('after', current)]:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
                                 .replace('view.art.skyline', 'view.art?.skyline'), 'salt-archive')
        for name, stage in [('room', None), ('survey', 'map'), ('water', 'water')]:
            if era == 'before' and stage:
                continue
            pose = dict(x=6.6, z=19.25, yaw=0, name=name)
            if stage:
                pose['survey'] = dict(stage=stage, slot=2 if stage == 'water' else None, elapsed=4200, still=True)
            encoded, hues = page.evaluate(frame, dict(pose=pose, modern=True))
            image = base64.b64decode(encoded)
            path = f'{era}-{name}.webp'
            (output/path).write_bytes(image)
            shots[path] = dict(revision=revision, pose=pose, hues=hues,
                               sha256=hashlib.sha256(image).hexdigest())
        page.close()
    assert shots['before-room.webp']['revision'] != shots['after-room.webp']['revision']
    assert shots['before-room.webp']['sha256'] == shots['after-room.webp']['sha256']
    assert len({s['sha256'] for s in shots.values()}) == 3
    return shots


def run(browser, url, output, width, software=False, motion=False, *, orchard=False):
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
    page.goto(url.rstrip('/')+'/?world=salt-archive', wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
                                 'window.viewer=this;window.sheet=p.survey??null;window.arena ='))

    def control(name):
        return page.locator('#inspect-'+name)

    def press(name, label=None):
        button = control(name)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        button.tap() if touch else button.press('Enter')

    def snap(tag):
        path = output / f'{prefix}-{tag}.jpg'
        data = page.screenshot(path=path, quality=94)
        report['photos'][path.name] = hashlib.sha256(data).hexdigest()

    def state(stage, slot=None):
        page.wait_for_function('([s,i])=>sheet?.stage===s && sheet.slot===i', arg=[stage,slot])
        view = page.evaluate('visit')
        assert abs(view['x']-6.6)<.001 and abs(view['z']-19.25)<.001, view
        assert page.evaluate('sheet.still') != motion
        rect = control('view').bounding_box()
        assert rect['height'] >= 120 and rect['width'] >= 260, rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if stage == 'map':
            bounds = []
            for ident, text in [('story','Left'),('story-other','Middle'),('story-third','Right')]:
                button = control(ident)
                expect(button).to_have_text(text)
                expect(button).to_be_in_viewport()
                box = button.bounding_box()
                if touch:
                    assert min(box['width'],box['height'])>=44, box
                bounds.append(box)
            assert all(a['x']+a['width']<=b['x'] and abs(a['y']-b['y'])<1
                       for a,b in zip(bounds,bounds[1:])), bounds
        elif stage in ('water','packets','harvest') and orchard:
            buttons = [control(name) for name in ('story','story-other','story-third')]
            labels = {'water':['Replay','Again','Seeds'], 'packets':['Pear','Cherry','Plum'],
                      'harvest':['Replay','Again','Map']}
            for button, label in zip(buttons, labels[stage]):
                expect(button).to_have_text(label)
                expect(button).to_be_in_viewport()
                box = button.bounding_box()
                if touch:
                    assert min(box['width'],box['height'])>=44, box
        elif stage == 'water' and control('story-third').is_visible():
            # The original 20-state run can also exercise the updated survey.
            expect(control('story-third')).to_have_text('Seeds')
        else:
            expect(control('story-third')).to_be_hidden()
        report['visits'].append(dict(stage=stage,slot=slot,camera=view,frame=rect))

    def point(slot):
        box = control('view').bounding_box()
        scale = min(.77*box['width'], 1.25*box['height']) / (21.86-19.25)
        if page.evaluate('visit.zoom'):
            scale *= 2
        return (box['x']+box['width']/2+(slot-1)*.52*scale, box['y']+box['height']/2-.095*scale)

    def pick(slot):
        x,y = point(slot)
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)

    def restore():
        press('frontline', 'Return to start')
        page.wait_for_function('p=>!sheet && Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
        expect(control('story')).to_have_text('Find the well')
        expect(control('thread')).to_have_text('Mark well')
        expect(control('story-third')).to_be_hidden()

    press('lobby')
    page.wait_for_function('()=>window.visit && !visit.zoom')
    origin = page.evaluate('visit')
    assert page.evaluate('!!viewer.depot') != software
    press('thread', 'Mark well')
    state('map')
    assert page.evaluate('visit.zoom')
    snap('map')
    x,y = point(2)
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x,y+18)
    page.mouse.move(x,y)
    page.mouse.up()
    state('map')
    pick(0)
    state('wrong',0)
    page.wait_for_function('sheet.still || sheet.elapsed>=400')
    snap('dry')
    press('story','Retry')
    state('map')
    press('magnify')
    page.wait_for_function('!visit.zoom')
    pick(1)
    state('wrong',1)
    press('story','Retry')
    state('map')
    assert not page.evaluate('visit.zoom')
    pick(2)
    state('water',2)
    press('magnify')
    page.wait_for_function('visit.zoom')
    if motion:
        page.wait_for_function('sheet.elapsed>1350')
        snap('rising')
        page.wait_for_function('sheet.elapsed>3900')
    snap('well')
    if motion or (touch and not software):
        report['postcard'] = download(page,'salt-archive','Well restored',output/f'{prefix}-postcard.png')
    if orchard:
        def tap_site(x, y, depth):
            box = control('view').bounding_box()
            scale = min(.77*box['width'],1.25*box['height']) / (2.63+.32*y-depth)
            if page.evaluate('visit.zoom'):
                scale *= 2
            u = box['x']+box['width']/2 + x*scale
            v = box['y']+box['height']/2 - y*scale
            page.touchscreen.tap(u,v) if touch else page.mouse.click(u,v)

        press('story-third','Seeds')
        state('packets')
        snap('packets')
        tap_site(-.464,-.051,.058)
        state('sealed',0)
        press('story','Retry')
        state('packets')
        press('magnify')
        page.wait_for_function('!visit.zoom')
        tap_site(.464,-.201,.058)
        state('sealed',2)
        press('story','Retry')
        state('packets')
        tap_site(0,-.051,.058)
        state('wheel',1)
        tap_site(-.517,-.074,.122)
        state('harvest',1)
        press('magnify')
        page.wait_for_function('visit.zoom')
        press('story','Replay')
        state('harvest',1)
        page.wait_for_function('sheet.still || sheet.elapsed>=4800')
        snap('harvest')
        if motion or (touch and not software):
            report['orchard'] = download(page,'salt-archive','First harvest',output/f'{prefix}-harvest.png')
        press('story-other','Again')
        state('packets')
        page.keyboard.press('Digit3')
        state('sealed',2)
        press('story','Retry')
        state('packets')
        page.keyboard.press('Numpad2')
        state('wheel',1)
        press('story-other','Seeds')
        state('packets')
        press('story-other','Cherry')
        state('wheel',1)
        snap('wheel')
        press('story','Draw water')
        state('harvest',1)
        press('story-third','Map')
        state('map')
        press('story-third','Right')
        state('water',2)
    press('story','Replay')
    state('water',2)
    press('story-other','Again')
    state('map')
    for key, index in [('Digit1',0), ('Numpad2',1)]:
        page.keyboard.press(key)
        state('wrong',index)
        press('story','Retry')
        state('map')
    page.keyboard.press('Digit3')
    state('water',2)
    restore()
    for name,label in [('story','Find the well'),('story-other','Wall'),('story-other','Fox'),
                       ('story','Case'),('story-other','Three'),('story','Rust'),('thread','Mark well')]:
        press(name,label)
    state('map')
    for ident,text,slot in [('story','Left',0),('story-other','Middle',1)]:
        press(ident,text)
        state('wrong',slot)
        press('story','Retry')
        state('map')
    press('story-third','Right')
    state('water',2)
    if orchard:
        press('story-third','Seeds')
        state('packets')
        press('story-other','Cherry')
        state('wheel',1)
        page.keyboard.press('Digit1')
        state('harvest',1)
    restore()
    assert not errors, errors
    page.close()
    print(prefix,len(report['visits']),'states passed',flush=True)
    return report


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous')
    parser.add_argument('current')
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        comparisons = compare(browser, args.previous, args.current, args.output)
        runs = [run(browser,args.current,args.output,*case) for case in [
            (320,), (1120,False,True), (320,True), (1120,True), (1120,)]]
    write(args.output/'tour.json', dict(photos=comparisons,runs=runs))
