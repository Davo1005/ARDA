"""Check the offline arrow prompt and its guide ring at every image size."""
from hashlib import sha256
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waystitch'
TEST="""async () => {
  const check=(value,msg)=>{if(!value)throw Error(msg)};
  let cases=0;
  for(const option of el('screen').options){
    el('screen').value=option.value;
    el('screen').dispatchEvent(new Event('change'));
    for(const button of zooms){
      button.click();
      const key=option.value+'-'+button.dataset.z;
      const frame=el('frame');
      await frame.decode();
      check(frame.src.endsWith('after-'+key+'.webp'),'current image');
      check(getComputedStyle(frame).filter.includes('grayscale'),'no grayscale');
      el('left').click();
      check(ring.hidden && el('hint').textContent.includes('կոճակ'),'retry');
      el('right').click();
      check(!ring.hidden && el('hint').textContent.includes('Blue'),'answer');
      const a=frame.getBoundingClientRect(), b=ring.getBoundingClientRect();
      const [x,y,u,v]=boxes[key];
      check(b.left<=a.left+x*a.width/frame.naturalWidth&&b.right>=a.left+u*a.width/frame.naturalWidth,'x bounds');
      check(b.top<=a.top+y*a.height/frame.naturalHeight&&b.bottom>=a.top+v*a.height/frame.naturalHeight,'y bounds');
      el('past').click();
      await frame.decode();
      check(frame.src.endsWith('before-'+key+'.webp')&&ring.hidden&&el('left').disabled&&el('right').disabled,'earlier');
      el('gray').click();
      check(getComputedStyle(frame).filter==='none','colour');
      check(document.documentElement.scrollWidth<=innerWidth,'page overflow');
      el('again').click();
      check(z===1&&!past&&gray&&ring.hidden&&!answer,'reset');
      cases++;
    }
  }
  return cases;
}"""

if __name__=='__main__':
    report=json.loads((ROOT/'arrow/report.json').read_bytes())
    marks={k:v['bounds'] for k,v in report['measurements'].items()}
    checks=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (320,390,760,1280):
            page=browser.new_page(viewport=dict(width=width,height=800))
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto((ROOT/'index.html').as_uri())
            page.locator('#mono').click()
            assert 'grayscale' in page.locator('#window').evaluate('node=>getComputedStyle(node).filter')
            page.locator('a[href="arrow/index.html"]').click()
            assert page.evaluate('boxes')==marks
            result=page.evaluate(TEST)
            assert result==10 and not errors,errors
            checks.append(dict(width=width,cases=result))
            page.close()
    checks=dict(results=checks,sha256=sha256((ROOT/'arrow/index.html').read_bytes()).hexdigest())
    (ROOT/'arrow/browser.json').write_bytes((json.dumps(checks,indent=2)+'\n').encode())
    print(checks)
