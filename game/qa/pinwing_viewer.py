"""Check Pinwing's local comparison page, full photos and synchronized crops offline."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/pinwing'


def verify(browser, width, output):
    page=browser.new_page(viewport=dict(width=width,height=870),offline=True)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda req:errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    assert page.locator('html').get_attribute('lang')=='hy'
    photos=set()
    for mode in range(2):
        page.locator('#renderer button').nth(mode).click()
        for t,count in enumerate([6,3,3]):
            page.locator('#tabs button').nth(t).click()
            assert page.locator('#shots button').count()==count
            for i in range(count):
                page.locator('#shots button').nth(i).click()
                record=page.evaluate("""async()=>{
                  const all=[...document.images];
                  await Promise.all(all.map(p=>p.decode()));
                  const byId=id=>document.getElementById(id);
                  for(const [big,small] of [['after','cropNew'],['before','cropOld']]){
                    const photo=byId(small),f=photo.getBoundingClientRect(),p=photo.parentElement.getBoundingClientRect();
                    if(byId(big).src!==photo.src || f.left>p.left||f.right<p.right||f.top>p.top||f.bottom<p.bottom)
                      throw Error('Incomplete crop');
                  }
                  if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
                  return [byId('before'),byId('after')].map(p=>p.getAttribute('src'));
                }""")
                assert all(n.endswith(('-canvas.webp' if mode else '-webgl.webp')) for n in record)
                photos.update(record)
                if mode==0 and i==0 and output:
                    output.mkdir(parents=True,exist_ok=True)
                    page.screenshot(path=str(output/f'{width}-{t}.png'),full_page=True)
        for btn,n in [('old',100),('fresh',0)]:
            page.locator('#'+btn).click()
            assert page.locator('#slider').input_value()==str(n)
        page.locator('#slider').press('ArrowRight')
        assert page.locator('#slider').input_value()=='1'
        page.locator('#next').click()
        assert page.locator('#count').inner_text()=='1 / 3'
        page.locator('#prev').click()
        assert page.locator('#count').inner_text()=='3 / 3'
    assert len(photos)==48 and not errors,errors
    for name in photos:
        folder,side,filename=name.split('/')
        check=json.loads((ROOT/folder/'comparison.json').read_bytes())
        states=check['photos'][side] if folder=='motion' else check['editions'][side]['shots']
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==states[filename]['sha256']
    page.close()
    print(width,len(photos),'verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1220,320):
            verify(browser,width,args.output)
