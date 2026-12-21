"""Exercise the offline comparison with keyboard, click and emulated touch."""
from hashlib import sha256
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/foldsignal'
OUT=ROOT.parents[3]/'.local-check/foldsignal-final/view'


def check(browser,width):
    errors=[]
    page=browser.new_page(offline=True,viewport=dict(width=width,height=830),has_touch=width<800)
    page.set_default_timeout(4000)
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda req:errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    press=lambda item: item.tap() if width<800 else item.click()
    press(page.locator('#prev'))
    press(page.locator('#next'))
    page.locator('#range').focus()
    page.keyboard.press('ArrowRight')
    assert page.locator('#range').input_value()=='1'
    result=page.evaluate("""async()=>{
      const visited=new Set(),photos=new Set(),check=x=>{if(!x)throw Error("Broken gallery control")};
      for (let i=0;i<views.length;i++) {
        menu.children[i].click();
        check(menu.children[i].getAttribute('aria-pressed')==="true");
        const file=views[i][0];
        visited.add(file);
        for(const tag of ['after','before']){
          await el(tag).decode();
          const img=el(tag);
          check(img.src.endsWith('/'+file+'-'+tag+'.webp'));
          check(img.naturalWidth>900 && img.naturalWidth/img.naturalHeight===16/9);
          photos.add(img.src);
        }
        el('old').click();
        check(el('range').value==='100');
        el('range').value=47;
        el('range').dispatchEvent(new Event('input'));
        check(!el('divider').hidden && el('frame').style.getPropertyValue('--split')==='47%');
        el('now').click();
        check(el('range').value==='0' && el('divider').hidden);
        check(document.documentElement.scrollWidth<=innerWidth);
        check([...document.querySelectorAll('button')].every(b=>b.offsetHeight>=44 && b.offsetWidth>=44));
      }
      return {width:innerWidth,photos:photos.size,locations:[...visited]};
    }""")
    assert result['photos']==14 and len(result['locations'])==7
    press(page.locator('#next'))
    page.screenshot(path=OUT/(str(width)+'-after.jpg'),quality=93,full_page=True)
    assert not errors,errors
    page.close()
    return result


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as sp, sp.chromium.launch(channel='chrome') as browser:
        rows=[check(browser,w) for w in [1280,900,760,390,320]]
    files={name:sha256((ROOT/name).read_bytes()).hexdigest()
           for name in ('index.html','market.css','market.js')}
    (ROOT/'guide.json').write_bytes((json.dumps(dict(results=rows,files=files),indent=2)+'\n').encode())
    print(len(rows),'offline layouts verified')
