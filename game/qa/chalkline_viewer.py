"""Check all Chalkline photo controls and the Salt Archive comparison offline."""
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/chalkline'
FILES = ['index.html', 'chalkline.css', 'chalkline.js', 'lamp/frames.js', 'records.js']
CHECK = """async () => {
  const check = (ok,msg) => {if(!ok) throw Error(msg)};
  const press = name => document.querySelector('[data-section="'+name+'"]').click();
  const select = (id,value) => {
    el(id).value=value;
    el(id).dispatchEvent(new Event('change'));
  };
  function fit() {
    check(document.documentElement.scrollWidth<=innerWidth,'horizontal overflow');
  }
  const pairs = new Set();
  for (const page of ['street','cross']) {
    press(page);
    check(!el('clinic').hidden && el('traffic').hidden,'tab');
    for (const mode of ['webgl','canvas','narrow']) {
      if (mode==='narrow' && page==='street') continue;
      select('mode', mode);
      for (const option of [...el('pose').options]) {
        select('pose',option.value);
        const steps=page==='street' ? [0] : [...el('steps').children].map(b=>b.value);
        for (const value of steps) {
          if(value) {
            el('steps').querySelector('[value="'+value+'"]').click();
            check(row.tick===Number(value),'step');
          }
          await Promise.all([el('after').decode(),el('before').decode()]);
          for (const id of ['after','before']) {
            const photo=el(id);
            check(photo.naturalWidth===row.width && photo.naturalHeight===row.height,'size');
            check(photo.getAttribute('src')===row[id].path,'path');
          }
          check(!pairs.has(row.after.path),'duplicate');
          pairs.add(row.after.path);
          const spans=records.spans[row.after.path];
          check(spans.filter((v,i)=>i%3===2).reduce((a,b)=>a+b,0)===row.strong,'paint');
          fit();
        }
      }
      el('zoom').click();
      el('mark').click();
      check(!el('marks').hidden && el('stage').classList.contains('magnified'),'magnify');
      for (const value of [0,50,100]) {
        document.querySelector('[data-split="'+value+'"]').click();
        check(el('bar').hidden===(value!==50),'split');
        check(el('left').hidden===(value===0) && el('right').hidden===(value===100),'labels');
      }
      el('mark').click();
      el('zoom').click();
    }
  }
  check(pairs.size===66,'pairs');
  press('salt');
  const n=records.tracks.original.length;
  for (let i=0;i<n;i++) {
    el('time').value=i;
    el('time').dispatchEvent(new Event('input'));
    check(Number(el('step').value)===i,'clock');
    for (const id of ['side','original']) {
      const f=records.tracks[id][i];
      check(el(id+'Info').textContent.startsWith(f[4].toFixed(3)), 'distance');
      check(el(id+'Info').textContent.includes('հասավ')===f[5],'arrival');
    }
  }
  for(const button of el('events').children) {
    button.click();
    check(el('time').value===button.value,'event');
    fit();
  }
  press('street');
  return {width:innerWidth,pairs:pairs.size,steps:n,events:el('events').children.length};
}"""


def test():
    results = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for width in (1280, 760, 320):
            page = browser.new_page(viewport=dict(width=width, height=840))
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('requestfailed', lambda r: errors.append(r.url))
            page.goto((ROOT/'index.html').as_uri())
            page.locator('#split').focus()
            page.keyboard.press('ArrowRight')
            assert page.locator('#split').input_value() == '47'
            result = page.evaluate(CHECK)
            assert not errors, errors
            results.append(result)
            print(result)
            page.close()
        report = dict(chrome=browser.version, results=results,
                      files={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES})
    (ROOT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__ == '__main__':
    test()
