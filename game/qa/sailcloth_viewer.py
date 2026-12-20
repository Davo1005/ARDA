"""Exercise the downloaded Spindle Quay album without a network."""
from pathlib import Path
import argparse
import hashlib
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/sailcloth'


def verify(browser,width,output):
    page=browser.new_page(offline=True,viewport=dict(width=width,height=940))
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('requestfailed',lambda req:errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    def check():
        page.wait_for_selector('.pictures[data-ready]:not([data-ready=""])',timeout=5000)
        return page.evaluate("""async ()=>{
          await Promise.all([...document.images].map(img=>img.decode()));
          const by=id=>document.getElementById(id),key=document.querySelector('.pictures').dataset.ready;
          if(document.documentElement.scrollWidth>innerWidth)throw Error('horizontal overflow');
          if(by('full').href!==by('after').src||!by('before').src.includes(key+'-'))throw Error('mismatched photo');
          if(document.querySelectorAll('#frames button[aria-pressed=true]').length!==1)throw Error('selection');
          return ['before','after'].map(i=>by(i).getAttribute('src'));
        }""")
    check()
    if output:
        output.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=str(output/f'{width}-album.png'),full_page=True)
    photos=set()
    for j in range(2):
        page.locator('#modes button').nth(j).click()
        for k in range(2):
            page.locator('#paths button').nth(k).click()
            for i in range(7):
                page.locator('#frames button').nth(i).click()
                for name in check():
                    assert name.endswith('-canvas.webp' if j else '-webgl.webp')
                    photos.add(name)
            page.locator('#next').click()
            assert page.locator('#number').inner_text()=='1 / 7'
            page.locator('#prev').click()
            assert page.locator('#number').inner_text()=='7 / 7'
    assert len(photos)==56
    meta=json.loads((ROOT/'views/comparison.json').read_bytes())
    for name in photos:
        _,side,file=name.split('/')
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==meta['editions'][side]['files'][file]
    for name in ('eye','boat','drop'):
        page.locator(f'[data-mark="{name}"]').click()
        assert all('/'+name+'-' in photo for photo in check())
    for label,val in [('old',100),('new',0)]:
        page.locator('#'+label).click()
        assert int(page.locator('#wipe').input_value())==val
    page.locator('#wipe').press('ArrowRight')
    assert page.locator('#wipe').input_value()=='1'
    page.locator('summary').click()
    check()
    with page.expect_download(timeout=6000) as item:
        page.locator('a.print').click()
    assert Path(item.value.path()).read_bytes()==(ROOT/'Spindle-Quay.svg').read_bytes()
    assert not errors,errors
    print(width,len(photos),'photos and SVG',flush=True)
    page.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1220,320):
            verify(browser,width,args.output)
