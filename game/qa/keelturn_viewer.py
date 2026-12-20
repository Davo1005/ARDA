"""Walk the whole offline clearance gallery and verify the paired readings."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/keelturn'


def test(browser, width, output):
    page = browser.new_page(offline=True, viewport=dict(width=width,height=900))
    errors = []
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.on("requestfailed",lambda req:errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    rows = json.loads((ROOT/'views/comparison.json').read_bytes())['rows']
    seen = set()
    place = page.locator('#place')
    assert page.locator('#place option').count()==11
    for i,mode in enumerate(('webgl','canvas')):
        page.locator('#modes button').nth(i).click()
        for tag,row in rows.items():
            place.select_option(tag)
            props = page.evaluate("""async () => {
              await Promise.all([...document.images].map(img=>img.decode()));
              return [document.documentElement.scrollWidth<=innerWidth, ...[...document.images].map(
                img=>[img.getAttribute('src'),img.naturalWidth,img.naturalHeight])];
            }""")
            assert props[0],(width,tag)
            for j,side in enumerate(('before','after')):
                path='views/'+side+'/'+mode+'-'+tag+'.webp'
                assert props[j+1]==[path,640,360]
                seen.add(path)
            assert page.locator('#step').inner_text().endswith(str(row['tick']))
            if tag=='c2-south' and not i and output:
                output.mkdir(parents=True,exist_ok=True)
                page.screenshot(path=str(output/f'gallery-{width}.png'),full_page=True)
            slider=page.locator('#time')
            slider.press('Home')
            assert slider.input_value()=='0'
            slider.press('End')
            assert slider.input_value()==slider.get_attribute('max')
            page.locator('#reset').click()
            for element,side in [('oldValue','before'),('newValue','after')]:
                mm=row[side]['clearanceMm']
                value=page.locator('#'+element).inner_text().split()[0].replace(',','.')
                assert abs(float(value)-mm)<.006
        place.select_option(index=0)
        page.locator('#prev').click()
        assert place.input_value()=='a6-spawn'
        page.locator('#next').click()
        assert place.input_value()=='c2-south'
    assert not errors and len(seen)==44, errors
    page.close()
    print(width,'all photos, 22 measured pairs, keyboard input and reset passed')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    dest=parser.parse_args().output
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1220,320):
            test(browser,width,dest)
