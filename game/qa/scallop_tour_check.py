"""Replay the swallow and lantern route in Explore and photograph the same sights on two builds."""
import argparse
import base64
import hashlib
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from frontline_render_check import OPEN, write
from glint_capture import FRAME, LOAD
from platform_tour_check import OBSERVE

STAGES = (None, None, None, 'idle', 'catch', 'pass', 'lit', 'lit')
BRANCHES = (
    {'Turn': 1, 'Train': 2}, {'Cradle': 3, 'Train': 2}, {'Turn': 1, 'Restart': 0},
    {'Left': 4, 'Right': 5}, {'Retry': 3, 'Right': 5}, {'Two': 6, 'Three': 7},
    {'Replay': 5, 'Three': 7}, {'Again': 0, 'Replay': 5},
)
ROUTE = ('Train Restart Turn Train Turn Cradle Left Retry Left Right Two Replay Two '
         'Three Again Turn Cradle Right Three Replay Three').split()

GEOMETRY = """async () => {
  const {withScallop}=await import('/assets/worlds/opal-viaduct/scallop.js');
  const scene=withScallop({viewFaces:()=>[]}), canvas={};
  const read=(stage,elapsed,still=false,active=false)=>scene.viewFaces(null,null,{
    player:{lantern:{stage,elapsed,still}},canvas,active});
  const sizes={};
  for(const stage of ['idle','catch','pass','lit']){
    if(read(stage,0,false,true).length)throw Error('Visible in a match');
    const start=read(stage,0), mid=read(stage,600), end=read(stage,5300);
    if(JSON.stringify(end)!==JSON.stringify(read(stage,0,true)))throw Error('Motion preference ignored');
    if(!start.length || !end.length)throw Error('Empty '+stage);
    const changing=['catch','pass'].includes(stage);
    if((JSON.stringify(start)!==JSON.stringify(mid))!==changing ||
       (JSON.stringify(mid)!==JSON.stringify(end))!==changing)throw Error('Animation '+stage);
    for(let i=0;i<=130;i++)for(const f of read(stage,i*40))
      if(!f.points.flat().every(Number.isFinite))throw Error('Invalid point');
    sizes[stage]=[start.length,mid.length,end.length];
  }
  return sizes;
}"""


def compare(browser, urls, output):
    shots = {}
    frame = FRAME.replace('x:pose.x,y:0', 'x:pose.x,y:pose.y').replace(
        'yaw:pose.yaw};', 'yaw:pose.yaw,lantern:pose.lantern};')
    for era, url in zip(('before', 'after'), urls, strict=True):
        page = browser.new_page(viewport=dict(width=960, height=540))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev = page.evaluate(LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
                            .replace('view.art.skyline', 'view.art?.skyline'), 'opal-viaduct')
        for name, elapsed in [('wire', 2250), ('lanterns', 5300)]:
            pose = dict(name=name, x=6.6, y=9, z=-19, yaw=math.pi)
            if era == 'after':
                pose['lantern'] = dict(stage='pass', elapsed=elapsed, still=False)
            encoded, hues = page.evaluate(frame, dict(pose=pose, modern=True))
            image = base64.b64decode(encoded)
            (output/f'{name}-{era}.webp').write_bytes(image)
            shots.setdefault(name, {})[era] = dict(pose=pose, revision=rev, hues=hues,
                                                   sha256=hashlib.sha256(image).hexdigest())
        page.close()
    for shot in shots.values():
        for key in ('sha256', 'revision'):
            assert shot['before'][key] != shot['after'][key], shot
    assert shots['wire']['after']['sha256'] != shots['lanterns']['after']['sha256']
    return shots


def run(browser, url, output, width, software, motion=False):
    touch = width == 320
    page = browser.new_page(viewport=dict(width=width, height=568 if touch else 790),
                            is_mobile=touch, has_touch=touch,
                            reduced_motion='no-preference' if motion else 'reduce')
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    if software:
        page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext=function(k,...args){
            return k.includes("webgl") ? null : get.call(this,k,...args);
          }""")
    page.goto(url.rstrip('/')+'/?world=opal-viaduct', wait_until='domcontentloaded')
    page.set_default_timeout(14000)
    mode = 'canvas' if software else 'webgl'
    prefix = f"{mode}-{width}-{'motion' if motion else 'still'}"
    report = dict(width=width, mode=mode, motion=motion, errors=errors, visits=[])
    seen = set()

    def control(name):
        return page.locator('#inspect-'+name)

    def press(button, label=None):
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def photograph(name):
        if not software and name not in seen:
            seen.add(name)
            page.screenshot(path=output/f'{prefix}-{name}.jpg', quality=94)

    press(page.locator('#arda-intro-skip'))
    page.evaluate(OBSERVE.replace('window.arena =',
                                  'window.flow=p.lantern??null; window.viewer=this; window.arena ='))
    expect(control('lobby')).to_have_attribute('data-world-key', 'opal-viaduct')
    press(control('lobby'))
    page.wait_for_function('()=>window.visit && !visit.zoom')
    start = page.evaluate('visit')
    assert page.evaluate('!!viewer.depot') != software
    report['faces'] = page.evaluate(GEOMETRY)
    press(control('hall'), 'Light span')
    step = 0
    edges = set()
    for label in ROUTE+[None]:
        stage = STAGES[step]
        page.wait_for_function('s=>(flow?.stage??null)===s && visit.zoom===!s',
                               arg=stage)
        state = page.evaluate("""()=>({pose:visit, flow, overflow:document.documentElement.scrollWidth-innerWidth,
                                height:viewer.canvas.getBoundingClientRect().height})""")
        assert state['overflow'] <= 0 and state['height'] >= 120, state
        if stage:
            assert state['flow']['still'] != motion
        report['visits'].append(dict(step=step, **state))
        buttons = [control('story'), control('story-other')]
        for button, text in zip(buttons, BRANCHES[step], strict=True):
            expect(button).to_have_text(text)
            expect(button).to_be_in_viewport()
        if step in (0, 1, 3, 4, 5) and not software:
            tag = stage or ('crew' if step else 'scanner')
            if tag not in seen:
                if motion and step == 5:
                    page.wait_for_function('flow.elapsed>=2130')
                    photograph('halfway')
                if motion and stage in ('catch', 'pass'):
                    page.wait_for_function('t=>flow.elapsed>=t', arg=5200 if step == 5 else 2200)
                page.wait_for_timeout(240)
                photograph(tag)
        if label:
            edges.add((step, label))
            press(buttons[list(BRANCHES[step]).index(label)], label)
            step = BRANCHES[step][label]
    assert len(edges) == 16, edges
    report['edges'] = len(edges)
    press(control('frontline'), 'Return to start')
    page.wait_for_function('p=>!flow && Object.keys(p).every(k=>visit[k]===p[k])', arg=start)
    expect(control('hall')).to_have_text('Light span')
    expect(control('story')).to_have_text('Find the kite')
    for name, label in [('thread', 'Fly signal'), ('story-other', 'Gold'), ('story-other', 'Fly'),
                        ('story-other', 'Right'), ('story-other', 'Star'), ('hall', 'Light span'),
                        ('story', 'Turn'), ('story', 'Cradle'), ('story-other', 'Right')]:
        press(control(name), label)
    page.wait_for_function("flow?.stage==='pass' && !visit.zoom")
    press(control('frontline'), 'Return to start')
    page.wait_for_function('p=>!flow && Object.keys(p).every(k=>visit[k]===p[k])', arg=start)
    report['fromKite'] = True
    assert not errors, errors
    page.close()
    print(prefix, '16 choices, kite link and two returns verified', flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous')
    parser.add_argument('current')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        shots = compare(browser, (args.previous, args.current), args.output)
        passes = [run(browser, args.current, args.output, *config) for config in (
            (1120, False, True), (320, False), (320, True), (1120, True), (1120, False))]
    write(args.output/'tour.json', dict(photos=shots, runs=passes))


if __name__ == '__main__':
    main()
