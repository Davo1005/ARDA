"""Validate the offline Bridgeview comparison in Chrome at four viewport widths."""
from hashlib import sha256
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bridgeview'
OUT=Path('.local-check/bridgeview-final/view')


def check(browser,w,h,seen):
    page=browser.new_page(viewport=dict(width=w,height=h),offline=True,
                          is_mobile=w<500,has_touch=w<500)
    page.set_default_timeout(6000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'index.html').as_uri())
    choose=page.locator('#frames')
    rows=0
    paths=page.evaluate("""async()=>{
        const read=id=>document.getElementById(id), results=[];
        const buttons=[...read('steps').children];
        if(buttons.length!==7)throw Error('Step count');
        for(let i=0;i<24;i++){
            read('frames').selectedIndex=i;
            read('frames').dispatchEvent(new Event('change'));
            for(const side of document.querySelectorAll('[data-dir]')){
                side.click();
                if(read('note').textContent!==scenes[i].notes[side.dataset.dir])throw Error('Wrong hint');
                for(const [index,b] of buttons.entries()){
                    b.click();
                    const image=read('view');
                    await image.decode();
                    await b.firstChild.decode();
                    if(image.src!==b.firstChild.src||b.getAttribute('aria-pressed')!=='true')throw Error('Step');
                    if(image.naturalWidth!==640||image.naturalHeight!==360)throw Error('Image size');
                    if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow at '+i);
                    if(!read('stem').getAttribute('d')||read('line').getAttribute('d').includes('NaN'))
                        throw Error('Profile');
                    results.push(image.getAttribute('src'));
                }
            }
        }
        return results;
    }""")
    assert len(paths)==len(set(paths))==336
    seen.update(paths)
    choose.select_option(index=2)
    page.locator('[data-dir]').first.click()
    first=page.locator('#steps button').first
    first.press('ArrowRight')
    assert page.locator('#position').text_content()=='2 / 7'
    page.locator('#steps button').nth(1).press('Home')
    assert page.locator('#position').text_content()=='1 / 7'
    page.locator('#view').evaluate('img=>img.decode()')
    page.evaluate('window.scrollTo(0,0)')
    page.screenshot(path=OUT/f'{w}-0.jpg',full_page=True,quality=90)
    for section,n in [(1,24),(2,24)]:
        page.locator('[data-set]').nth(section).click()
        assert page.locator('#frames option').count()==n
        for k in range(n):
            choose.select_option(index=k)
            pair=page.evaluate("""async()=>{
                const pics=[...document.querySelectorAll("#pictures img")];
                await Promise.all(pics.map(el=>el.decode()));
                const read=p=>[p.getAttribute('src'),p.naturalWidth,p.naturalHeight];
                return [document.documentElement.scrollWidth, ...pics.map(read)];
            }""")
            width,a,b=pair
            if w>675 and section==1:
                top=page.locator('figure').evaluate_all('els=>els.map(el=>el.offsetTop)')
                assert top[0]==top[1]
            assert width<=w,(w,k,width)
            assert a[1:]==b[1:] and a[0].replace('before-','after-')==b[0]
            assert a[1]>0 and a[2]>0
            seen.update([a[0],b[0]])
            rows+=1
            if (section,k) in [(0,2),(1,0),(2,1)]:
                page.evaluate("window.scrollTo(0,0)")
                page.screenshot(path=OUT/f'{w}-{section}.jpg',full_page=True,quality=90)
        page.locator('#next').click()
        assert choose.evaluate('el=>el.selectedIndex')==0
        page.locator('#prev').click()
        assert choose.evaluate('el=>el.selectedIndex')==n-1
        for mode,count in [('before',1),('after',1),('both',2)]:
            page.locator('[data-mode="'+mode+'"]').click()
            assert page.locator('figure:visible').count()==count
            if count==1:
                assert page.locator('#'+mode).is_visible()
    page.locator('[data-set]').first.click()
    choose.select_option(index=16)
    page.locator('[data-set]').nth(1).click()
    assert choose.evaluate('el=>el.selectedIndex')==16
    page.locator('[data-set]').first.click()
    if w>675:
        for j in range(24):
            page.locator('#sectors button').nth(j).click()
            assert choose.evaluate('el=>el.selectedIndex')==j
    assert not errors,errors
    page.close()
    return dict(width=w,height=h,pairs=rows,pictures=len(seen),steps=len(paths))


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    results=[]
    files={'index.html','scenes.js','bridgeview.js','bridgeview.css'}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        for size in [(1280,900),(760,900),(390,844),(320,568)]:
            seen=set()
            result=check(browser,*size,seen)
            assert len(seen)==432
            files.update(seen)
            results.append(result)
            print(result,flush=True)
    record=dict(files={p:sha256((ROOT/p).read_bytes()).hexdigest()for p in sorted(files)},results=results)
    (ROOT/'viewer.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
