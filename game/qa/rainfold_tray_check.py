"""Visit the ninth tray with keyboard and touch, including open and restore."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from frontline_render_check import write
from platform_tour_check import OBSERVE


def verify(browser, url, output, width, software):
    mobile = width == 320
    page = browser.new_page(viewport=dict(width=width, height=568 if mobile else 790),
                            has_touch=mobile, is_mobile=mobile, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    if software:
        page.add_init_script("""const get = HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext = function(kind,...args) {
            return kind.includes("webgl") ? null : get.call(this,kind,...args);
          }""")
    page.goto(url.rstrip('/')+'/?world=rain-gardens', wait_until='domcontentloaded')
    page.set_default_timeout(15000)

    def control(name):
        return page.locator('#inspect-'+name)

    def activate(button, label=None):
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if mobile:
            button.tap()
        else:
            button.press('Enter')

    activate(page.locator('#arda-intro-skip'))
    page.evaluate(OBSERVE.replace('window.arena =', 'window.viewer = this; window.arena ='))
    expect(control('lobby')).to_have_attribute("data-world-key","rain-gardens")
    activate(control('lobby'))
    page.wait_for_function("()=>window.visit && visit.zoom===false")
    mode = 'canvas' if software else 'webgl'
    name = f'{mode}-{width}'
    cloth = control('tray')
    start = page.evaluate('visit')
    report = dict(width=width, mode=mode, start=start, checks=[], errors=errors)

    def read():
        result = page.evaluate("""()=>({
          pose:visit, hardware:!!viewer.depot,
          triangles:viewer.scene.meshes.find(m=>m.id==='frontline-screen-0')
            .faces.reduce((n,f)=>n+f.indices.length-2,0),
          overflow:document.documentElement.scrollWidth-innerWidth,
          height:document.querySelector('#inspect-view').getBoundingClientRect().height
        })""")
        assert result['hardware'] != software and result['overflow'] <= 0 and result['height'] >= 120, result
        return result

    def go():
        expect(cloth).to_be_hidden()
        activate(control('story'), 'Find tray nine')
        activate(control('story'), 'Lens')
        activate(control('story'), 'Wall')
        expect(cloth).to_be_hidden()
        activate(control('story-other'), 'Low')
        expect(cloth).to_be_visible()
        expect(control('arrival-text')).to_contain_text('stitched cover')
        if mobile:
            assert cloth.bounding_box()['height'] >= 44

    for zoom in (True, False):
        go()
        if not zoom:
            activate(control('magnify'))
        page.wait_for_function("z=>visit.zoom===z", arg=zoom)
        closed = read()
        for opened in (True, False, True):
            activate(cloth, 'Lift cloth' if opened else 'Lower cloth')
            expect(cloth).to_have_attribute('aria-pressed', str(opened).lower())
            state = read()
            assert state['pose'] == closed['pose']
            assert (state['triangles'] != closed['triangles']) == opened
            if zoom and len(report['checks']) < 2:
                if mobile:
                    page.wait_for_timeout(350)
                page.screenshot(path=output/(name+('-open.jpg' if opened else '-covered.jpg')), quality=94)
            report['checks'].append(state)
        activate(control('story'), 'Look')
        expect(cloth).to_be_hidden()
        expect(cloth).to_have_attribute('aria-pressed','false')
        assert read()['triangles'] == closed['triangles']
        activate(control('frontline'), 'Return to start')
        page.wait_for_function('p=>Object.keys(p).every(k=>visit[k]===p[k])', arg=start)
    assert not errors, errors
    page.close()
    print(name, 'both zooms and two returns passed', flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        reports = [verify(browser, args.url, args.output, w, sw)
                   for w in (320, 1120) for sw in (False, True)]
    write(args.output/'switch.json', reports)


if __name__ == '__main__':
    main()
