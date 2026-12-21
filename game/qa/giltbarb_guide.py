"""Test the offline fake-seal game with keyboard, emulated touch and mouse."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/giltbarb/notch'


def exercise(page,mode,screenshot):
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((OUT/'index.html').as_uri())
    def press(button):
        if mode=='keyboard':
            button.press('Enter')
        elif mode=='touch':
            button.tap()
        else:
            button.click()
    for turn in range(3):
        page.evaluate('Promise.all(Array.from(document.images,img=>img.decode()))')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('#advance').is_disabled()
        assert page.evaluate('Array.from(document.querySelectorAll("button")).every(b=>b.offsetHeight>=44&&b.offsetWidth>=44)')
        if turn==0:
            press(page.locator('#hint'))
            assert page.locator('#hint').get_attribute('aria-pressed')=='true'
            if screenshot:
                page.screenshot(path=screenshot/f'{mode}.jpg',quality=94,full_page=True)
            press(page.locator('.jar:has(img[src^="cut-"])'))
            assert page.locator('#advance').is_disabled()
        press(page.locator('.jar:has(img[src^="filled-"])'))
        assert page.locator('#advance').is_enabled()
        assert page.locator('.jar[data-correct="yes"]').count()==1
        if turn==2:
            assert page.locator('#score').inner_text().endswith('2 / 3')
        press(page.locator('#advance'))
    assert page.locator('#score').inner_text().endswith('0 / 3')
    assert not errors
    return dict(width=page.viewport_size['width'],input=mode,rounds=3,errors=errors)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--screens',type=Path)
    args=ap.parse_args()
    outcomes=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for width,height,mode in [(320,568,'touch'),(760,600,'keyboard'),(1120,780,'mouse')]:
            page=browser.new_page(viewport=dict(width=width,height=height),has_touch=mode=='touch')
            outcomes.append(exercise(page,mode,args.screens))
            page.close()
    data=dict(sha256=sha256((OUT/'index.html').read_bytes()).hexdigest(),outcomes=outcomes)
    (OUT/'viewer.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print(outcomes)
