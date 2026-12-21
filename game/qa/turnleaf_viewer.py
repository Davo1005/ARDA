"""Open the local guide without a network and replay the stored branching decisions."""
from hashlib import sha256
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/turnleaf'
OUT=ROOT.parents[3]/'.local-check/turnleaf-final/view'


def examine(page,width):
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('requestfailed',lambda r:errors.append(r.url))
    page.goto((ROOT/'index.html').as_uri())
    page.set_default_timeout(3000)
    page.locator('#forward').click()
    page.locator('#back').click()
    assert page.locator('#name').inner_text()=='Cloudbell Conservatory'
    info=page.evaluate("""async()=>{
        const check=x=>{if(!x)throw Error('missing page detail')};
        const pictures=new Set(),visited=new Set();
        const inspect=async()=>{
            for(const image of document.images){
                if(!image.offsetWidth)continue;
                await image.decode();
                check(image.naturalWidth>0);
                pictures.add(image.src);
            }
            check(document.documentElement.scrollWidth<=innerWidth);
        };
        for(let i=0;i<book.length;i++){
            el("grid").children[i].click();
            check(place.selectedIndex===i);
            document.querySelector('[data-tab="0"]').click();
            await inspect();
            for(const job of book[i].cases){
                route.value=job.launch;
                route.dispatchEvent(new Event("change"));
                for(const pick of job.answers){
                    [...el("options").children].find(b=>b.textContent===pick).click();
                }
                check(el("result").dataset.id===job.id && el("result").textContent.includes(job.clue));
                check(document.documentElement.scrollWidth<=innerWidth);
                visited.add(job.id);
                el("steps").children[1].querySelector("button").click();
                check(el("steps").children.length===1 && !el("result").dataset.id);
            }
            for(const tab of [1,2]){
                document.querySelector('[data-tab="'+tab+'"]').click();
                for(const side of ['before','after','both']){
                    document.querySelector('[data-mode="'+side+'"]').click();
                    await inspect();
                }
            }
        }
        return {width:innerWidth,pictures:pictures.size,visited:visited.size};
    }""")
    assert not errors,errors
    assert info==dict(width=width,pictures=144,visited=256),info
    page.locator('#place').select_option('11')
    for tab in ('0','1','2'):
        page.locator(f'[data-tab="{tab}"]').click()
        page.evaluate("Promise.all([...document.images].map(i=>i.decode()))")
        page.screenshot(path=OUT/(str(width)+'-'+tab+'.jpg'),quality=91,full_page=True)
    return info


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        for width in (1280,760,390,320):
            page=browser.new_page(viewport=dict(width=width,height=810),offline=True)
            results.append(examine(page,width))
            page.close()
            print(results[-1])
    files={f.relative_to(ROOT).as_posix():sha256(f.read_bytes()).hexdigest()
           for f in sorted(ROOT.rglob('*')) if f.suffix in ('.html','.css','.js','.jpg') and
           (f.parent==ROOT or f.parent.name in ('touch','story','log')) and
           (f.parent.name!='story' or f.name.startswith(('before-','after-')))}
    (ROOT/'viewer.json').write_bytes((json.dumps(dict(results=results,files=files),indent=2)+'\n').encode())
