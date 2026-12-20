"""Check pump, dial, latch, both entrances, rapid strokes and the restored camera."""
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
                          'y:.29,z:pose.z,yaw:pose.yaw,bellows:pose.bellows};view.exploreMagnified=true;')
    shots = {}
    for era, url in [('before', previous), ('after', current)]:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
                                 .replace('view.art.skyline', 'view.art?.skyline'), 'cloudbell-conservatory')
        for stage, level in [('wheel',0), ('idle',0), ('pump',3), ('under',1), ('over',5), ('bloom',3)]:
            if era == 'before' and stage != 'wheel':
                continue
            pose = dict(x=-3.66, y=.29, z=14.9, yaw=3.141592653589793, name=stage)
            if stage != 'wheel':
                pose['bellows'] = dict(stage=stage, level=level, elapsed=5000, still=True)
                pose['bellows']['from'] = 2 if stage=='pump' else level
            encoded, hues = page.evaluate(frame, dict(pose=pose, modern=True))
            image = base64.b64decode(encoded)
            path = f'{era}-{stage}.webp'
            (output/path).write_bytes(image)
            shots[path] = dict(revision=revision, pose=pose, hues=hues,
                               sha256=hashlib.sha256(image).hexdigest())
        page.close()
    before, after = shots['before-wheel.webp'], shots['after-wheel.webp']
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
    page.goto(url.rstrip('/')+'/?world=cloudbell-conservatory', wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
                                 'window.viewer=this;window.gauge=p.bellows??null;window.arena ='))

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

    def state(stage, level):
        page.wait_for_function('([s,i])=>gauge?.stage===s && gauge.level===i', arg=[stage,level])
        view = page.evaluate('visit')
        assert abs(view['x']+3.66)<.001 and abs(view['z']-14.9)<.001 and abs(view['y']-.29)<.001, view
        expand = control('expand').bounding_box()
        rect = control('view').bounding_box()
        if expand:
            assert expand['y'] >= rect['y'] + rect['height']*.61, (expand,rect)
        assert page.evaluate('gauge.still') == (not motion)
        assert rect['height'] >= 170 and rect['width'] >= 260, rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if stage!='bloom':
            bounds = []
            labels = ['Pump','Lock','Bleed']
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
        pressure = page.evaluate('viewer.scene.bellowsPressure(gauge)')
        assert 0 <= pressure <= 5 and (motion or abs(pressure-level)<.0001)
        report['visits'].append(dict(stage=stage,level=level,camera=view,frame=rect))

    def point(slot):
        box = control('view').bounding_box()
        x,y,z = page.evaluate('i=>viewer.scene.bellowsSites[i]',slot)
        # Looking north at the wheel, positive world x is the left of the frame.
        scale = min(.77*box['width'], 1.25*box['height']) / (14.9-z)
        if page.evaluate('visit.zoom'):
            scale *= 2
        return box['x']+box['width']/2-(x+3.66)*scale, box['y']+box['height']/2+(1.62-y)*scale

    def restore():
        press('frontline','Return to start')
        page.wait_for_function('p=>!gauge && Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
        expect(control('story')).to_have_text('Free the vent')
        expect(control('thread')).to_have_text('Pump air')
        expect(control('story-third')).to_be_hidden()

    expect(control('lobby')).to_have_attribute('data-world-key','cloudbell-conservatory',timeout=30000)
    press('lobby')
    page.wait_for_function("()=>window.arena?.world==='cloudbell-conservatory' && window.visit?.zoom===false",
                           timeout=30000)
    origin = page.evaluate('visit')
    assert page.evaluate('!!viewer.depot') != software
    press('thread','Pump air')
    state('idle',0)
    snap('idle')
    x,y = point(1)
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x,y+26)
    page.mouse.move(x,y)
    page.mouse.up()
    state('idle',0)

    def pick(slot):
        x,y = point(slot)
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)

    pick(1)
    state('under',0)
    pick(2)
    state('bleed',0)
    pick(0)
    state('pump',1)
    press('magnify')
    page.wait_for_function('!visit.zoom')
    pick(0)
    state('pump',2)
    pick(1)
    state('under',2)
    assert not page.evaluate('visit.zoom')
    snap('wide')
    pick(2)
    state('bleed',1)
    press('magnify')
    page.wait_for_function('visit.zoom')
    for target in (2,3,4,5):
        page.keyboard.press('Digit1')
        state('pump',target)
    press('story','Pump')
    state('pump',5)
    page.keyboard.press('Numpad2')
    state('over',5)
    page.wait_for_function('gauge.still || gauge.elapsed>=900')
    snap('over')
    press('story-third','Bleed')
    state('bleed',4)
    page.keyboard.press('Digit3')
    state('bleed',3)
    page.wait_for_function('gauge.still || gauge.elapsed>=760')
    snap('gold')
    pick(1)
    state('bloom',3)
    if motion:
        page.wait_for_function('gauge.elapsed>=1780')
        snap('opening')
        page.wait_for_function('gauge.elapsed>=4500')
    snap('bloom')
    if motion or (touch and not software):
        report['postcard'] = download(page,'cloudbell-conservatory','Fresh air',output/f'{prefix}-postcard.png')
    press('story','Replay')
    state('bloom',3)
    if motion:
        assert page.evaluate('gauge.elapsed<2000')
    press('story-other','Again')
    state('idle',0)
    # Multiple inputs can arrive before a frame completes. Check both the graph
    # and the initial needle position on the next stroke.
    strokes = page.evaluate('''()=>{
        const seq=[];
        for(const control of ['story','story','story','story-other']){
            document.getElementById('inspect-'+control).click();
            seq.push([gauge.stage,gauge.level,gauge.from]);
        }
        return seq;
    }''')
    assert [(s,l) for s,l,_ in strokes] == [('pump',1),('pump',2),('pump',3),('bloom',3)]
    assert all(0 <= start <= n for n,(_,_,start) in enumerate(strokes))
    if not motion:
        assert [start for _,_,start in strokes]==[0,1,2,3]
    report['rapidStrokes']=strokes
    state('bloom',3)
    restore()

    # The legacy story ends at First flight. Keep both existing return actions.
    for name,label in [('story','Free the vent'),('story','Wall'),('story','Gate'),
                       ('story-other','Two'),('story','Dials'),('story','Blue'),('story','Wheel'),
                       ('story-other','Three'),('story','Wind'),('story-other','Vent'),('story','Wind')]:
        press(name,label)
    expect(control('story')).to_have_text('Again')
    expect(control('story-other')).to_have_text('Vent')
    press('thread','Pump air')
    state('idle',0)
    for level in (1,2,3):
        press('story','Pump')
        state('pump',level)
    press('story-other','Lock')
    state('bloom',3)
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
