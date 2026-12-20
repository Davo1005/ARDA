"""Exercise both photo engines, all synchronized C5 steps and the controls offline."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1]/'verification/arda-worlds/keelson'
FILES = ('index.html','keelson.js','keelson.css','../spoke/bend.css','views/frames.js','traces/route.js')
CHECK = """async () => {
  const check=(ok,label)=>{if(!ok)throw Error(label)};
  let pairs=0, steps=0;
  for(const b of document.querySelectorAll('[data-mode]')){
    b.click();
    check(b.getAttribute('aria-pressed')==='true','engine');
    for(const r of window.keelsonViews[b.dataset.mode]){
      el('route').selectedIndex=r.n-1;
      el('route').dispatchEvent(new Event('change'));
      for(const side of ['before','after']){
        const a=el(side).querySelector('a'),img=a.querySelector('img');
        await img.decode();
        check(img.naturalWidth===640&&img.naturalHeight===360&&img.src.endsWith(r[side].path),img.src);
        check(img.src===a.href&&Number(el('frame').value)===r.tick,'clock');
        check(el(side).textContent.includes(r.ms+' մվ'),'stamp');
      }
      pairs++;
    }
  }
  for (const n of [2,5]){
   select(n);
   const book=run();
   check(Number(el('frame').min)===book.first-6&&Number(el('frame').max)===book.first+10,'bounds');
   for(let t=book.first-6;t<=book.first+10;t++){
    el('frame').value=t;
    el('frame').dispatchEvent(new Event('input'));
    charts.forEach((box,i)=>{
      const f=book.series[sides[i]][t-book.first+6];
      check(box.querySelector('.values b').textContent===format(f.gap)+' մմ','gap');
      check((box.querySelector('.step').textContent==='Հպում')===(i===0&&t===book.contact),'contact');
      const dot=box.querySelector('.dot').transform.baseVal[0].matrix;
      check(dot.e>=0&&dot.f>=0&&dot.e<480&&dot.f<=234,'off chart '+t+' '+i+' '+dot.e+' '+dot.f);
      check(box.querySelector('.velocity strong').textContent===format(f.speed,3)+' մ/վ','speed');
      check(el('coords').textContent.includes(f.ms+' մվ'),'time');
      check(!box.innerHTML.match(/NaN|undefined/),'numbers');
    });
    steps++;
   }
  }
  select(7);
  el('next').click();
  check(el('route').selectedIndex===0,'wrap');
  el('prev').click();
  check(el('route').selectedIndex===7,'return');
  el('zoom').click();
  check(document.querySelector('.pictures').classList.contains('zoomed'),'zoom');
  el('zoom').click();
  for(const b of document.querySelectorAll('[data-t]')){
    b.click();
    check(el('frame').value===b.dataset.t,'jump');
  }
  el('route').selectedIndex=7;
  el('route').dispatchEvent(new Event('change'));
  return {pairs,steps};
}"""


def test(browser,width,height,shots):
    page = browser.new_page(viewport=dict(width=width,height=height))
    errors = []
    page.on('pageerror', lambda err:errors.append(str(err)))
    page.goto((HERE/'index.html').as_uri())
    assert not errors, errors
    if shots:
        shots.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=shots/f'{width}.png',full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth') == width
    result = page.evaluate(CHECK)
    assert result==dict(pairs=16,steps=34)
    page.locator('#play').click()
    page.wait_for_function("Number(el('frame').value)>=218 && Number(el('frame').value)<224")
    page.locator('#play').click()
    assert page.evaluate('timer===undefined')
    page.locator('#reset').click()
    assert page.locator('#frame').input_value()=='217'
    assert not errors, errors
    page.close()
    return dict(width=width,height=height,errors=errors,**result)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--screenshots',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=dict(chrome=browser.version,files={k:sha256((HERE/k).read_bytes()).hexdigest() for k in FILES},
                    tests=[test(browser,w,h,args.screenshots) for w,h in [(1260,900),(720,860),(320,568)]])
    (HERE/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['tests'])
