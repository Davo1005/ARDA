"""Validate the offline Chartfold comparison in Chrome at four viewport widths."""
from hashlib import sha256
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/chartfold'
OUT=Path('.local-check/chartfold-final/view')


def check(browser,w,h,seen):
    page=browser.new_page(viewport=dict(width=w,height=h),offline=True,
                          is_mobile=w<500,has_touch=w<500)
    page.set_default_timeout(6000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'index.html').as_uri())
    choose=page.locator('#frames')
    rows=0
    for section,n in enumerate([24,24,13]):
        page.locator('[data-set]').nth(section).click()
        assert page.locator('#frames option').count()==n
        for k in range(n):
            choose.select_option(index=k)
            pair=page.evaluate("""async()=>{
                const pics=[...document.images];
                await Promise.all(pics.map(el=>el.decode()));
                const read=p=>[p.getAttribute('src'),p.naturalWidth,p.naturalHeight];
                return [document.documentElement.scrollWidth, ...pics.map(read)];
            }""")
            width,a,b=pair
            wide=page.locator('#pictures').evaluate("el=>el.classList.contains('wide')")
            assert wide==(a[1]>a[2])
            if w>675 and not wide:
                left,right=page.locator('figure').evaluate_all('els=>els.map(el=>el.offsetTop)')
                assert left==right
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
    return dict(width=w,height=h,pairs=rows,pictures=len(seen))


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    results=[]
    files={'index.html','scenes.js','chartfold.js','chartfold.css'}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        for size in [(1280,900),(760,900),(390,844),(320,568)]:
            seen=set()
            result=check(browser,*size,seen)
            assert len(seen)==122
            files.update(seen)
            results.append(result)
            print(result,flush=True)
    record=dict(files={p:sha256((ROOT/p).read_bytes()).hexdigest()for p in sorted(files)},results=results)
    (ROOT/'viewer.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
