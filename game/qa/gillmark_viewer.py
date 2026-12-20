"""Verify the paired gate photographs, zoom controls and full-size links offline."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

from playwright.sync_api import sync_playwright

QA = Path(__file__).resolve().parent
ROOT = QA.parent/'verification/arda-worlds/gillmark'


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
        for series,count in enumerate([5,4]):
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
        assert page.locator('#count').inner_text().endswith('1 / 4')
        page.locator('#prev').click()
        assert page.locator('#count').inner_text().endswith('4 / 4')
        for btn,n in [('old',100),('fresh',0)]:
            page.locator('#'+btn).click()
            assert page.locator('#slider').input_value()==str(n)
        page.locator('#slider').press('ArrowRight')
        assert page.locator('#slider').input_value()=='1'
    assert len(photos)==36 and not errors,(len(photos),errors)
    for name in photos:
        folder,side,filename=name.split('/')
        assert folder=='views'
        with Image.open(ROOT/name) as image:
            assert image.size==(960,540)
            image.verify()
        check=json.loads((ROOT/folder/'comparison.json').read_bytes())
        digest=check['editions'][side]['files'][filename]
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for series,filename in enumerate(('signal','south')):
        page.locator('#series button').nth(series).click()
        with page.expect_popup() as event:
            page.locator('#save').click()
        assert event.value.url==(ROOT/f'views/after/{filename}-canvas.webp').as_uri()
        event.value.close()
    # Verify all points and labels against both observed intersections.
    import gzip
    old=ROOT.parent/'skythread/routes/depth.json.gz'
    data=json.loads(gzip.decompress(old.read_bytes()))
    import math
    projected=[]
    rows=[]
    for key in data['cases']:
        hit=data['rows'][key]
        a,b=hit['shot']['before']
        r=hit['native']['ray']
        projected.append(1000*math.hypot(a[5]-b[5],a[7]-b[7]))
        assert abs(math.dist(a[5:8],b[5:8])-(b[3]-a[3]))<1e-9
        rows.append([round((45.36-a[5])*1000,6),round(r[2]/r[0],9),round((b[3]-a[3])*1000,6)])
    assert page.evaluate("shots")==rows and len(rows)==30
    current=ROOT/'routes/comparison.json'
    if current.exists():
        saved=json.loads(current.read_bytes())['headings']
        assert [c['key'] for c in saved]==data['cases']
        assert all((c['clearanceMm'],c['woodMm'])==(x,z) for c,(x,_,z) in zip(saved,rows))
    for button in ('timberOld','timberNew'):
        page.locator('#'+button).click()
        page.locator('#case').press('Home')
        for n,(gap,slope,wood) in enumerate(rows,1):
            if n>1:
                page.locator('#case').press('ArrowRight')
            result=page.evaluate("""()=>{
              const v=id=>document.getElementById(id);
              const line=v('contact');
              return [+line.getAttribute('x2'),line.getTotalLength(),v('sample').textContent,
                      v('result').textContent,getComputedStyle(line).display==='none',
                      document.documentElement.scrollWidth<=innerWidth];
            }""")
            value=wood if button=='timberOld' else gap
            assert abs(result[0]-(425-gap*170))<.001
            assert abs(result[1]/170-projected[n-1])<.0001,(result,wood)
            assert result[2]==f'{n} / 30' and f'{value:.3f}'.replace('.',',') in result[3]
            assert result[4]==(button=='timberNew') and result[5]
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
