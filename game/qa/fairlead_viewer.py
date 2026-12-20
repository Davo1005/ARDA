"""Exercise the local rail comparison and the private shelf clock controls."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/fairlead'
FILES = ['index.html', 'fairlead.js', 'fairlead.css', '../undertow/undertow.css',
         'views/frames.js', 'views/turn.js', 'salt/clock.js']


def check(browser, width, height, screenshots):
    page = browser.new_page(viewport={'width':width,'height':height})
    errors = []
    page.on('requestfailed', lambda r: errors.append(r.url))
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto((HERE/'index.html').as_uri())
    assert page.locator('#gap').inner_text().endswith('1 → 0')
    page.keyboard.press('ArrowRight')
    assert page.locator('#index').inner_text().endswith('210')
    page.keyboard.press('ArrowLeft')
    page.locator('#zoom').click()
    assert page.locator('.zoom img').count() == 2
    page.locator('#zoom').click()
    if screenshots:
        screenshots.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=screenshots/f'rail-{width}.png',full_page=True)
    page.locator('summary').click()
    assert page.locator('#joint').is_visible()
    photos = page.evaluate("""async visits => {
        const q = sel => document.querySelector(sel);
        const guard = (ok, why) => { if (!ok) throw new Error(why); };
        const pairs = new Set();
        for (const duration of document.querySelectorAll('[data-ms]')) {
          duration.click();
          guard(q('#left').textContent === number(railForecasts[duration.dataset.ms].left,3)+' մմ','drift');
          const visit = visits.find(t => t.replacement == duration.dataset.ms);
          guard(visit.beforeMs === visit.afterMs && q('#detail').textContent.includes(number(visit.afterMs/1000,3)), 'arrival');
          for (const engine of document.querySelectorAll('[data-view]')) {
            engine.click();
            for (const button of document.querySelectorAll('[data-step]')) {
              button.click();
              const p = samples[index];
              guard(p.replacement === visit.replacement && p.step == button.dataset.step && p.view === engine.dataset.view, 'order');
              guard(button.getAttribute('aria-pressed') === 'true','step');
              for (const side of ['before','after']) {
                const img = q('#'+side+' img');
                await img.decode();
                guard(img.src.endsWith(p[side]) && img.naturalWidth===640 && img.naturalHeight===360,'image');
                const mm = p[side+'RailMm'];
                guard(q('#'+side+' b').textContent.includes(mm===0?'Հպում':number(mm,2)), 'gap');
              }
              guard(q('#gap').textContent.endsWith(p.beforeContacts+' → 0'), 'contact count');
              guard(document.documentElement.scrollWidth<=innerWidth,'screen width');
              pairs.add(p.before);
            }
            guard(q('#next').disabled,'last step');
            q('#back').click();
            guard(!q('#next').disabled,'step navigation');
          }
        }
        return pairs.size;
    }""",json.loads((HERE/'views/comparison.json').read_bytes())['visits'])
    page.locator('[data-place="salt"]').click()
    if screenshots:
        page.screenshot(path=screenshots/f'shelf-{width}.png',full_page=True)
    clocks = page.evaluate("""() => {
        let cases = 0;
        for (const [tick,options] of Object.entries(shelfTrials)) {
          get('trial').value=tick;
          get('trial').dispatchEvent(new Event('change'));
          for (const [dt, rows] of Object.entries(options)) {
            if (+tick) get('duration').value = dt;
            get('duration').dispatchEvent(new Event('input'));
            const cards = Array.from(document.querySelectorAll('article'));
            if (cards.length !== 3 || cards.some((el,i) => {
                const [t,contacts] = rows[i];
                return !el.textContent.includes(number(t/3000,3)) || el.classList.contains('clear') !== !contacts.length;
            })) throw new Error('timing mismatch');
            if (cases % 10 === 0 && document.documentElement.scrollWidth > innerWidth) throw new Error('shelf width');
            cases++;
          }
        }
        return cases;
    }""")
    assert photos == 48 and clocks == 434 and not errors, (photos,clocks,errors)
    page.locator('[data-place="lift"]').click()
    paint = json.loads((HERE/'lift/paint/results.json').read_bytes())['samples']
    page.locator('#enlarge').click()
    images = set()
    for option in ('trial','amber','bands'):
        page.select_option('#paint',option)
        for eye in ('c6','a1'):
            page.locator(f'[data-eye="{eye}"]').click()
            large = option == 'trial'
            key = f'webgl-{eye}-340' if large else f'narrow-{eye}-338'
            count = paint[key][option]['strong']
            assert int(page.locator('#strong').inner_text().replace(' ','')) == count
            for selector in ('#liveLamp','#testLamp'):
                elem = page.locator(selector)
                elem.evaluate('img => img.decode()')
                assert elem.evaluate('img => img.naturalWidth') == (800 if large else 360)
                images.add(elem.get_attribute('src'))
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert len(images) == 10 and not errors
    if screenshots:
        page.screenshot(path=screenshots/f'lamp-{width}.png',full_page=True)
    page.locator('[data-place="loft"]').click()
    assert page.locator('#loft').is_visible()
    page.close()
    return dict(width=width,height=height,pairs=photos,clocks=clocks,lampImages=len(images),errors=errors)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--screenshots',type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report = dict(chrome=browser.version,files={f:sha256((HERE/f).read_bytes()).hexdigest() for f in FILES},
                      tests=[check(browser,w,h,args.screenshots) for w,h in [(1280,900),(760,900),(320,640)]])
    (HERE/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['tests'])
