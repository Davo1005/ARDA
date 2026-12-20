"""Follow both routes to the paper moth. Verify touch, keyboard, beam, reply and saved camera."""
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
    # Keep the lens and exposure fixed. The old camera faces the same courtyard without a model.
    frame = FRAME.replace('yaw:pose.yaw};', 'yaw:pose.yaw,paperMoth:pose.paperMoth};view.exploreMagnified=true;')
    shots = {}
    for era, url in [('before', previous), ('after', current)]:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
                                 .replace('view.art.skyline', 'view.art?.skyline'), 'cinder-library')
        for name, stage in [('room', None), ('wings', 'fold'), ('sent', 'sent')]:
            if era == 'before' and stage:
                continue
            pose = dict(x=16, z=4, yaw=0, name=name)
            if stage:
                pose['paperMoth'] = dict(stage=stage, slot=1 if stage == 'sent' else None, elapsed=4900, still=True)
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
    page.goto(url.rstrip('/')+'/?world=cinder-library', wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
                                 'window.viewer=this;window.moth=p.paperMoth??null;window.arena ='))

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

    def state(stage, slot=None, settled=False):
        page.wait_for_function('([s,i,r])=>moth?.stage===s && moth.slot===i && moth.still===r',
                               arg=[stage,slot,settled or not motion])
        view = page.evaluate('visit')
        assert abs(view['x']-16)<.001 and abs(view['z']-4)<.001, view
        assert page.evaluate('moth.still') == (settled or not motion)
        rect = control('view').bounding_box()
        assert rect['height'] >= 170 and rect['width'] >= 260, rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if stage == 'fold':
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
        elif stage == 'sent' and not settled:
            expect(control('story-third')).to_have_text('Replay')
        else:
            expect(control('story-third')).to_be_hidden()
        report['visits'].append(dict(stage=stage,slot=slot,settled=settled,camera=view,frame=rect))

    def point(slot):
        box = control('view').bounding_box()
        scale = min(.77*box['width'], 1.25*box['height']) / (2.44)
        if page.evaluate('visit.zoom'):
            scale *= 2
        return (box['x']+box['width']/2+(slot-1)*.51*scale, box['y']+box['height']/2+.189*scale)

    def pick(slot):
        x,y = point(slot)
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)

    def restore():
        press('frontline', 'Return to start')
        page.wait_for_function('p=>!moth && Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
        expect(control('story')).to_have_text('Find book five')
        expect(control('thread')).to_have_text('Fold moth')
        expect(control('story-third')).to_be_hidden()

    expect(control('lobby')).to_have_attribute('data-world-key','cinder-library',timeout=30000)
    press('lobby')
    page.wait_for_function("()=>window.arena?.world==='cinder-library' && window.visit?.zoom===false",
                           timeout=30000)
    origin = page.evaluate('visit')
    assert page.evaluate('!!viewer.depot') != software
    press('thread','Fold moth')
    state('fold')
    assert page.evaluate('visit.zoom')
    snap('fold')
    x,y = point(1)
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x,y+22)
    page.mouse.move(x,y)
    page.mouse.up()
    state('fold')
    pick(0)
    state('wrong',0)
    page.wait_for_function('moth.still || moth.elapsed>=400')
    snap('wrong')
    press('story','Retry')
    state('fold')
    press('magnify')
    page.wait_for_function('!visit.zoom')
    pick(2)
    state('wrong',2)
    press('story','Retry')
    state('fold')
    assert not page.evaluate('visit.zoom')
    pick(1)
    state('ready',1)
    press('magnify')
    page.wait_for_function('visit.zoom')
    if motion:
        page.wait_for_function('moth.elapsed>=650')
        snap('unfold')
        page.wait_for_function('moth.elapsed>=1500')
    snap('ready')
    press('story-other','Fly')
    state('caught',1)
    page.wait_for_function('moth.still || moth.elapsed>1450')
    snap('caught')
    press('story-other','Retry')
    state('ready',1)
    press('story','Tilt glass')
    state('shield',1)
    page.wait_for_function('moth.still || moth.elapsed>1450')
    snap('clear')
    press('story','Fly')
    state('sent',1)
    if motion:
        page.wait_for_function('moth.elapsed>=1860')
        snap('flight')
        page.wait_for_function('moth.elapsed>4900')
    snap('lanterns')
    if motion or (touch and not software):
        report['postcard'] = download(page,'cinder-library','Night watch',output/f'{prefix}-postcard.png')
    press('story','Two')
    expect(control('arrival-text')).to_contain_text('Count again')
    state('sent',1,True)
    press('story','Replay')
    state('sent',1)
    press('story-third','Replay')
    state('sent',1)
    press('story-other','Three')
    expect(control('arrival-text')).to_contain_text('Signal received')
    state('sent',1,True)
    press('story-other','Again')
    state('fold')
    for key,index in [('Digit1',0), ('Numpad3',2)]:
        page.keyboard.press(key)
        state('wrong',index)
        press('story','Retry')
        state('fold')
    page.keyboard.press('Digit2')
    state('ready',1)
    press('story-other','Fly')
    state('caught',1)
    press('story','Tilt glass')
    state('shield',1)
    press('story-other','Again')
    state('fold')
    restore()
    for name,label in [('story','Find book five'),('story','Shelf'),('story','Four'),('story','Ring'),
                       ('story','Signal'),('story','Window'),('story','Send'),('thread','Fold moth')]:
        press(name,label)
    state('fold')
    for ident,text,slot in [('story','Left',0),('story-third','Right',2)]:
        press(ident,text)
        state('wrong',slot)
        press('story','Retry')
        state('fold')
    press('story-other','Middle')
    state('ready',1)
    press('story','Tilt glass')
    state('shield',1)
    press('story','Fly')
    state('sent',1)
    press('story-other','Three')
    state('sent',1,True)
    press('story','Replay')
    state('sent',1)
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
