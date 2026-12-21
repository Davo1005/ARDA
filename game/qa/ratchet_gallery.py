"""Exercise the offline weapon catalog, comparison controls and local media in Chrome."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/ratchet'


def check(out):
    out.mkdir(exist_ok=False,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as b:
        p=b.new_page()
        errors=[]
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.goto((ROOT/'compare.html').resolve().as_uri())
        for w,h in [(320,568),(568,320),(1280,900)]:
            p.set_viewport_size(dict(width=w,height=h))
            assert p.locator('button').count()==8
            for btn in p.locator('button').all():
                btn.click()
                p.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth>0)')
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
                rect=p.locator('#drag').bounding_box()
                p.mouse.move(rect['x']+rect['width']*.1,rect['y']+10)
                p.mouse.down()
                p.mouse.move(rect['x']+rect['width']*.85,rect['y']+10,steps=4)
                p.mouse.up()
                assert 83<=int(p.locator('input').input_value())<=87
                p.locator('input').press('Home')
                assert p.locator('input').input_value()=='0'
                assert not errors
            p.locator("button").first.click()
            p.screenshot(path=out/f'gallery-{w}.png')
            print(w,'all eight OK')

        p.goto((ROOT/'index.html').resolve().as_uri())
        for w,h in [(320,568),(568,320),(736,430),(1280,900)]:
            p.set_viewport_size(dict(width=w,height=h))
            p.wait_for_function('[...document.images].filter(i=>i.src).every(i=>i.complete&&i.naturalWidth>0)')
            assert p.locator('#list button').count()==17
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            p.evaluate('window.scrollTo(0,0)')
            p.screenshot(path=out/f'catalog-{w}.png')
            for i,n in [(1,5),(2,5),(3,7),(0,17)]:
                p.locator('.group button').nth(i).click()
                assert p.locator('#list button').count()==n
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if w==1280:
                for button in p.locator('#list button').all():
                    button.click()
                    p.locator('#side').click()
                    assert p.locator('#model').inner_text() in button.inner_text()
                    assert p.locator('#paint option').count()==11
                    p.wait_for_function('document.querySelector("#profile img").naturalWidth===2112')
                    b=p.evaluate("""()=>{
                            let styles=new Set();
                            for(let i=0;i<11;i++){
                                document.getElementById('forward').click();
                                styles.add(getComputedStyle(document.querySelector('#profile img')).transform);
                            }
                            return styles.size;
                    }""")
                    assert b==11
                    height=p.locator('.stage').bounding_box()['height']
                    p.locator('#game').click()
                    p.wait_for_function('document.querySelector("#fps").naturalWidth>0')
                    assert p.locator('#fps').is_visible()
                    assert p.locator('.stage').bounding_box()['height']==height
            p.locator('#side').click()
            p.locator('#list button').first.click()
            p.locator('#forward').click()
            p.evaluate("window.scrollTo(0,0)")
            p.screenshot(path=out/f'painted-{w}.png')
            p.locator('#back').click()
            assert not errors,errors
            print(w,'catalog OK',flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    check(args.out)
