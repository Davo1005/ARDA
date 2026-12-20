"""Verify the paired lamp photographs, zoom controls and full-size links offline."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

from playwright.sync_api import sync_playwright

QA = Path(__file__).resolve().parent
ROOT = QA.parent/'verification/arda-worlds/northreed'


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
        for series,count in enumerate([5,6]):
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
                    assert record[:2]==record[2:]
                    assert all(n.endswith(('-canvas.webp' if mode else '-webgl.webp')) for n in record)
                    if mode==0 and z==0 and i==0 and output:
                        output.mkdir(parents=True,exist_ok=True)
                        page.screenshot(path=str(output/f'{width}-{series}.png'),full_page=True)
        page.locator('#next').click()
        assert page.locator('#count').inner_text().endswith('1 / 6')
        page.locator('#prev').click()
        assert page.locator('#count').inner_text().endswith('6 / 6')
        for btn,n in [('old',100),('fresh',0)]:
            page.locator('#'+btn).click()
            assert page.locator('#slider').input_value()==str(n)
        page.locator('#slider').press('ArrowRight')
        assert page.locator('#slider').input_value()=='1'
    assert len(photos)==44 and not errors,(len(photos),errors)
    for name in photos:
        folder,side,filename=name.split('/')
        assert folder=='views'
        with Image.open(ROOT/name) as image:
            assert image.size==(960,540)
            image.verify()
        check=json.loads((ROOT/folder/'comparison.json').read_bytes())
        digest=check['editions'][side]['files'][filename]
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for series,filename in enumerate(('return','tie')):
        page.locator('#series button').nth(series).click()
        with page.expect_popup() as event:
            page.locator('#save').click()
        assert event.value.url==(ROOT/f'views/after/{filename}-canvas.webp').as_uri()
        event.value.close()
    for n,tick in enumerate((413,413,426,426)):
        page.locator('#moments button').nth(n).click()
        assert page.locator('#impact').inner_text().startswith(str(tick))
        assert page.locator('#moments button[aria-pressed=true]').count()==1
        assert page.evaluate("""async i=>{
          for(const img of document.querySelectorAll('.targets img')){
            await img.decode();
            const box=img.getBoundingClientRect(), clip=img.parentNode.getBoundingClientRect();
            if(img.naturalWidth!==1024 || img.naturalHeight!==512 ||
               Math.abs(box.left+i*clip.width-clip.left)>1||Math.abs(box.width-4*clip.width)>1)return false;
          }
          return document.documentElement.scrollWidth<=innerWidth;
        }""",n)
    page.wait_for_selector('#motion[data-ready=yes]')
    for m,minimum in enumerate((18,5)):
        page.locator('#engine button').nth(m).click()
        got=page.evaluate('''()=>{
          const input=document.getElementById('walk'),readings=[];
          for(let tick=0;tick<=60;tick++){
            input.value=tick;input.dispatchEvent(new Event('input'));
            const figs=document.querySelectorAll('.triptych small');
            if(document.getElementById('tick').textContent!==tick+' / 60')throw Error('wrong step');
            readings.push([parseInt(figs[1].textContent),parseInt(figs[2].textContent)]);
          }
          return readings;
        }''')
        assert min(n for _,n in got)==minimum
        assert [t for t,(n,_) in enumerate(got) if n==0]==([6,7,14] if m else [])
        for b in page.locator('.jump button').all():
            b.click()
            assert page.locator('#walk').input_value()==b.inner_text()
        page.locator('#run').click()
        page.wait_for_function('parseInt(document.querySelector("#walk").value)>=2&&parseInt(document.querySelector("#walk").value)<60')
        page.locator('#run').click()
        page.locator('.jump button').nth(1).click()
    if output:
        page.locator('#motion').screenshot(path=str(output/f'{width}-return.png'))
    assert not errors,errors
    page.close()
    print(width,len(photos),'photographs',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1220,320):
            verify(browser,width,args.output)
