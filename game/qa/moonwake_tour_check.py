"""Try both shutter angles, the exposed flight and all three flowers from both routes."""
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
    frame = FRAME.replace('y:0,z:pose.z,yaw:pose.yaw};',
                          'y:.9,z:pose.z,yaw:pose.yaw,moonwake:pose.moonwake};view.exploreMagnified=true;')
    shots = {}
    for era, url in [('before', previous), ('after', current)]:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
                                 .replace('view.art.skyline', 'view.art?.skyline'), 'reedline-conservatory')
        for stage, slot in [('bed', None), ('watch', None), ('glare', None), ('caught', 2),
                            ('shade', None), ('wrong', 1), ('bloom', 2)]:
            if era == 'before' and stage != 'bed':
                continue
            pose = dict(x=-20, y=.9, z=-2.4, yaw=3.141592653589793, name=stage)
            if stage != 'bed':
                pose['moonwake'] = dict(stage=stage, slot=slot, elapsed=5000, still=True)
            encoded, hues = page.evaluate(frame, dict(pose=pose, modern=True))
            image = base64.b64decode(encoded)
            path = f'{era}-{stage}.webp'
            (output/path).write_bytes(image)
            shots[path] = dict(revision=revision, pose=pose, hues=hues,
                               sha256=hashlib.sha256(image).hexdigest())
        page.close()
    before, after = shots['before-bed.webp'], shots['after-bed.webp']
    assert before['revision'] != after['revision'] and before['sha256'] == after['sha256']
    assert len({s['sha256'] for s in shots.values()}) == len(shots)-1
    return shots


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
    page.goto(url.rstrip('/')+'/?world=reedline-conservatory', wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
                                 'window.viewer=this;window.lamp=p.moonwake??null;window.arena ='))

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
        page.wait_for_function('([s,i])=>lamp?.stage===s && lamp.slot===i', arg=[stage,slot])
        view = page.evaluate('visit')
        assert abs(view['x']+20)<.001 and abs(view['z']+2.4)<.001 and abs(view['y']-.9)<.001, view
        expand = control('expand').bounding_box()
        rect = control('view').bounding_box()
        if expand:
            assert expand['y'] >= rect['y'] + rect['height']*.61, (expand,rect)
        assert page.evaluate('lamp.still') == (not motion)
        assert rect['height'] >= 170 and rect['width'] >= 260, rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if stage in ('shade','watch'):
            bounds = []
            labels = ['Left','Middle','Right'] if stage=='shade' else ['Up','Down','Fly']
            for ident,text in zip(('story','story-other','story-third'),labels):
                button = control(ident)
                expect(button).to_have_text(text)
                expect(button).to_be_in_viewport()
                box = button.bounding_box()
                if touch:
                    assert min(box['width'],box['height'])>=44, box
                bounds.append(box)
            assert all(a['x']+a['width']<=b['x'] and abs(a['y']-b['y'])<1
                       for a,b in zip(bounds,bounds[1:])), bounds
        else:
            expect(control('story-third')).to_be_hidden()
        report['visits'].append(dict(stage=stage,slot=slot,camera=view,frame=rect))

    def point(slot):
        box = control('view').bounding_box()
        x,y,z = page.evaluate('i=>viewer.scene.moonwakeSites[i]',slot)
        # Looking north at the bed, positive world x is the left of the frame.
        scale = min(.77*box['width'], 1.25*box['height']) / (-2.4-z)
        if page.evaluate('visit.zoom'):
            scale *= 2
        return box['x']+box['width']/2-(x+20)*scale, box['y']+box['height']/2+(2.23-y)*scale

    def restore():
        press('frontline','Return to start')
        page.wait_for_function('p=>!lamp && Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
        expect(control('story')).to_have_text('Save a bloom')
        expect(control('thread')).to_have_text('Guide moth')
        expect(control('story-third')).to_be_hidden()

    expect(control('lobby')).to_have_attribute('data-world-key','reedline-conservatory',timeout=30000)
    press('lobby')
    page.wait_for_function("()=>window.arena?.world==='reedline-conservatory' && window.visit?.zoom===false",
                           timeout=30000)
    origin = page.evaluate('visit')
    assert page.evaluate('!!viewer.depot') != software
    press('thread','Guide moth')
    state('watch')
    assert page.evaluate('visit.zoom')
    snap('watch')
    press('story-third','Fly')
    state('caught',2)
    press('story','Up')
    state('glare')
    press('story','Down')
    state('shade')
    page.wait_for_function('lamp.still || lamp.elapsed>1450')
    snap('shade')
    x,y = point(1)
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x,y+22)
    page.mouse.move(x,y)
    page.mouse.up()
    state('shade')
    for slot in [0,1,2]:
        if slot==1:
            press('magnify')
            page.wait_for_function('!visit.zoom')
            snap('wide')
        x,y = point(slot)
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)
        if slot<2:
            state('wrong',slot)
            press('story','Retry')
            state('shade')
            assert page.evaluate('visit.zoom') == (slot==0)
    state('bloom',2)
    press('magnify')
    page.wait_for_function('visit.zoom')
    if motion:
        page.wait_for_function('lamp.elapsed>=1800')
        snap('flight')
        page.wait_for_function('lamp.elapsed>4700')
    snap('bloom')
    if motion or (touch and not software):
        report['postcard'] = download(page,'reedline-conservatory','First pollen',output/f'{prefix}-postcard.png')
    press('story','Replay')
    state('bloom',2)
    if motion:
        assert page.evaluate('lamp.elapsed<2000')
    press('story-other','Again')
    state('watch')
    press('story','Up')
    state('glare')
    press('story-other','Again')
    press('story-other','Down')
    for key,slot in [('Digit1',0),('Numpad2',1),('Digit3',2)]:
        state('shade')
        page.keyboard.press(key)
        if slot<2:
            state('wrong',slot)
            press('story','Retry')
    state('bloom',2)
    restore()
    for name,label in [('story','Save a bloom'),('story','Notice'),('story','Pipe'),('story','Wings'),
                       ('story','Two'),('story-other','Bells'),('story','Vault'),('story','Light'),
                       ('story-other','Vault'),('story','Light')]:
        press(name,label)
    expect(control('story')).to_have_text('Replay')
    press('thread','Guide moth')
    state('watch')
    press('story-other','Down')
    for slot,ident in enumerate(['story','story-other','story-third']):
        state('shade')
        press(ident)
        if slot<2:
            state('wrong',slot)
            press('story','Retry')
    state('bloom',2)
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
            (320,), (1120,False,True), (320,True), (1120,True), (1120,), (320,False,True)]]
    write(args.output/'tour.json', dict(photos=comparisons,runs=runs))
