"""Open the offline Sailframe gallery and exercise each camera at two page widths."""
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from sailframe_times import HERE

JOURNEY = """async ()=>{
  const images=new Set();
  const one=id=>document.getElementById(id);
  const controls=[...one('views').children];
  const verify=async()=>{
    await one('photo').decode();
    if(document.documentElement.scrollWidth>innerWidth || one('full').href!==one('photo').src)
      throw Error('Overflow or photo link');
    images.add(one('photo').src);
    if(!one('timings').hidden){
      for(const i of [0,1]){
        const mode=one('kind');
        mode.selectedIndex=i;
        mode.dispatchEvent(new Event('change'));
        for(const tick of [1,36,37,72]){
          one('frame').value=tick;
          one('frame').dispatchEvent(new Event('input'));
          if(!one('readout').value.includes('մվ')||one('plot').querySelectorAll('polyline').length!==4)
            throw Error('Missing measurements');
        }
      }
    }
  };
  for(const engine of ['canvas','webgl']){
    document.querySelector('input[value="'+engine+'"]').click();
    for(const w of [800,360]){
      document.querySelector('input[value="'+w+'"]').click();
      for(const b of controls){
        b.click();
        await verify();
        if(one('photo').naturalWidth!==w || b.getAttribute('aria-pressed')!=='true')throw Error('Wrong capture');
      }
    }
  }
  one('next').click();
  if(controls[0].getAttribute('aria-pressed')!=='true')throw Error('Next camera');
  one('prev').click();
  if(controls.at(-1).getAttribute('aria-pressed')!=='true')throw Error('Previous camera');
  return images.size;
}"""


def check():
    work = HERE.parents[3] / '.local-check/sailframe-gallery'
    work.mkdir(parents=True, exist_ok=True)
    counts = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for width, height in [(1280, 880), (320, 640)]:
            page = browser.new_page(viewport=dict(width=width,height=height))
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.goto((HERE / 'index.html').as_uri())
            page.locator('#photo').evaluate('img=>img.decode()')
            page.screenshot(path=work/f'page-{width}.png', full_page=True)
            counts[width] = page.evaluate(JOURNEY)
            if counts[width] != 28 or errors:
                raise RuntimeError((counts, errors))
            page.close()
        result = dict(chrome=browser.version, photos=counts, files={
            name: hashlib.sha256((HERE/name).read_bytes()).hexdigest()
            for name in ('index.html', 'samples.js', 'quay.js', 'quay.css')})
    (work/'gallery.json').write_bytes((json.dumps(result, indent=2)+'\n').encode())
    print(counts)


if __name__ == '__main__':
    check()
