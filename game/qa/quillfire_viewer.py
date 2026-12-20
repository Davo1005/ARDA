"""Verify the nine printable inlays and the matched photographs without a server."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

QA = Path(__file__).resolve().parent
ROOT = QA.parent/'verification/arda-worlds/quillfire'


def verify(browser,width,output):
    page=browser.new_page(viewport=dict(width=width,height=940),offline=True)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda req:errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    photos=set()
    tiles=set()
    for mode in range(2):
        page.locator('#renderer button').nth(mode).click()
        for series,count in enumerate([9,5]):
            page.locator('#series button').nth(series).click()
            assert page.locator('#shots button').count()==count
            for z in range(2 if series else 1):
                if series:
                    page.locator('#zoom button').nth(z).click()
                for i in range(count):
                    page.locator('#shots button').nth(i).click()
                    record=page.evaluate("""async series=>{
                      const by=id=>document.getElementById(id);
                      const visible=[...document.images].filter(img=>img.offsetParent);
                      await Promise.all(visible.map(p=>p.decode()));
                      if(series)for(const [frame,sub] of [['after','cropNew'],['before','cropOld']]){
                        const photo=by(sub),f=photo.getBoundingClientRect(),p=photo.parentElement.getBoundingClientRect();
                        if(by(frame).src!==photo.src||f.left>p.left||f.right<p.right||f.top>p.top||f.bottom<p.bottom)
                          throw Error('Incomplete inspection image');
                      }
                      if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
                      if(!series&&by('tile').src!==by('one').href)throw Error('Tile link');
                      return ['before','after','tile'].map(id=>by(id).getAttribute('src'));
                    }""",series)
                    photos.update(record[:2])
                    assert all(n.endswith(('-canvas.webp' if mode else '-webgl.webp')) for n in record[:2])
                    if series:
                        assert ('-'+str(z+1)+'x-') in record[0]
                    else:
                        tiles.add(record[2])
                    if mode==0 and z==0 and i==(0 if series else 4) and output:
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
    assert len(photos)==76 and len(tiles)==9 and not errors,(len(photos),errors)
    for name in photos:
        folder,side,filename=name.split('/')
        check=json.loads((ROOT/folder/'comparison.json').read_bytes())
        digest=(check['pairs'][filename][side]['sha256'] if folder=='edges'
                else check['editions'][side]['files'][filename])
        data=Image.open(ROOT/name).convert('RGB').tobytes() if folder=='edges' else (ROOT/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==digest,name
    page.locator('#series button').first.click()
    with page.expect_download(timeout=5000) as single:
        page.locator('#one').click()
    assert single.value.path().read_bytes()==(ROOT/'tiles/hoopoe.svg').read_bytes()
    with page.expect_download(timeout=5000) as event:
        page.locator('.save').click()
    assert event.value.path().read_bytes()==(ROOT/'tiles/Coalclay.svg').read_bytes()
    page.close()
    print(width,len(photos),'photographs',len(tiles),'tiles',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as out:
        subprocess.run(['node',str(QA/'quillfire_tiles.mjs'),out],check=True)
        files=list(Path(out).iterdir())
        assert len(files)==11
        for f in files:
            assert f.read_bytes()==(ROOT/'tiles'/f.name).read_bytes(),f
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1220,320):
            verify(browser,width,args.output)
