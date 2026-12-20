"""Verify the paired lamp photographs, zoom controls and full-size links offline."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

from playwright.sync_api import sync_playwright

QA = Path(__file__).resolve().parent
ROOT = QA.parent/'verification/arda-worlds/fanlight'


def verify(browser,width,output):
    page=browser.new_page(viewport=dict(width=width,height=940),offline=True)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda req:errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    photos=set()
    for mode in range(2):
        page.locator('#series button').first.click()
        page.locator('#renderer button').nth(mode).click()
        for series,count in enumerate([5,4,5]):
            page.locator('#series button').nth(series).click()
            assert page.locator('#shots button').count()==count
            for z in range(2):
                page.locator('#zoom button').nth(z).click()
                for i in range(count):
                    page.locator('#shots button').nth(i).click()
                    record=page.evaluate("""async ()=>{
                      const by=id=>document.getElementById(id);
                      const visible=[...document.images].filter(img=>img.offsetParent);
                      await Promise.all(visible.map(p=>p.decode()));
                      for(const [frame,sub] of [['after','cropNew'],['before','cropOld']]){
                        const photo=by(sub),f=photo.getBoundingClientRect(),p=photo.parentElement.getBoundingClientRect();
                        if(f.left>p.left+.1||f.right<p.right-.1||f.top>p.top+.1||f.bottom<p.bottom-.1)
                          throw Error('Incomplete inspection image');
                      }
                      if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
                      if(by('save').href!==by('after').src)throw Error('Full-size link');
                      return ['before','after','cropOld','cropNew'].map(id=>by(id).getAttribute('src'));
                    }""")
                    photos.update(record)
                    if series==2:
                        assert all(p.endswith('-crop.png') for p in record[2:])
                        assert page.locator('#renderer').is_hidden()
                        assert page.locator('#cropNew').evaluate('img=>img.style.left')==('0%' if z else '100%')
                        frame=Path(record[1]).stem
                        meta=json.loads((ROOT/'edges/comparison.json').read_bytes())['photos'][frame]['800-off']
                        assert f"{meta['before']} → {meta['after']}" in page.locator('#foot').inner_text()
                    else:
                        assert record[:2]==record[2:]
                        assert all(n.endswith(('-canvas.webp' if mode else '-webgl.webp')) for n in record)
                    if mode==0 and z==0 and i==0 and output:
                        output.mkdir(parents=True,exist_ok=True)
                        page.screenshot(path=str(output/f'{width}-{series}.png'),full_page=True)
        page.locator('#next').click()
        assert page.locator('#count').inner_text().endswith('1 / 5')
        page.locator('#prev').click()
        assert page.locator('#count').inner_text().endswith('5 / 5')
        for btn,n in [('old',100),('fresh',0)]:
            page.locator('#'+btn).click()
            assert page.locator('#slider').input_value()==str(n)
        page.locator('#slider').press('ArrowRight')
        assert page.locator('#slider').input_value()=='1'
    assert len(photos)==56 and not errors,(len(photos),errors)
    for name in photos:
        folder,side,filename=name.split('/')
        if folder=='edges':
            image=Image.open(ROOT/name)
            assert image.size==((480,240) if name.endswith('.png') else (800,450))
            image.verify()
            continue
        check=json.loads((ROOT/folder/'comparison.json').read_bytes())
        digest=check['editions'][side]['files'][filename]
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for series,filename in enumerate(('corner','fan')):
        page.locator('#series button').nth(series).click()
        with page.expect_popup() as event:
            page.locator('#save').click()
        assert event.value.url==(ROOT/f'views/after/{filename}-canvas.webp').as_uri()
        event.value.close()
    page.close()
    print(width,len(photos),'photographs',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1220,320):
            verify(browser,width,args.output)
