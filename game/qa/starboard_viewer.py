"""Exercise the offline market photographs and the synchronized walkthrough."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/starboard'
FILES = ('index.html', 'review.js', 'review.css', 'sight/frames.js', '../bluewire/review.css')
SCREENS = ((1260, 900), (320, 568))

PHOTOS = """async () => {
  let count=0;
  for(let s=0;s<3;s++)for(let m=0;m<2;m++){
    select(s,0,m,0);
    const shots=el('shots').children;
    if(shots.length!==[5,4,9][s])throw Error('Missing shots');
    for(let i=0;i<shots.length;i++){
      shots[i].click();
      const id=entries()[i][0];
      for(let z=0;z<2;z++){
        el('zoom').children[z].click();
        for(const [name,tag] of [['before','before'],['after','after'],['cropOld','before'],['cropNew','after']]){
          const pic=el(name);
          await pic.decode();
          if(pic.naturalWidth!==960||pic.naturalHeight!==540||!pic.src.endsWith(path(id,tag)))
            throw Error(name+' '+pic.src);
        }
      }
      if(!el('save').href.endsWith(path(id,'after')))throw Error('Save link');
      count++;
    }
  }
  el('fresh').click();
  if(el('slider').value!=='0')throw Error('Reveal');
  el('old').click();
  if(el('slider').value!=='100')throw Error('Hide');
  return count;
}"""

MOTION = """async () => {
  let n=0;
  for(let e=0;e<2;e++)for(let z=0;z<2;z++){
    el('engine').children[e].click();
    el('lens').children[z].click();
    const device=e?'canvas':'webgl';
    for(let i=0;i<5;i++){
      el('samples').children[i].click();
      const data=i?[starboardStills[device][z+1][kinds[i]]]:starboardSight[device][z+1];
      for(const pair of data){
        if(!i){
          el('walk').value=pair.n;
          el('walk').dispatchEvent(new Event('input'));
        }
        const open=i?i<=2:pair.open;
        if(el('line').classList.contains('shut')===open)throw Error('Wrong line');
        for(const [id,record] of [['first',pair.before],['last',pair.after]]){
          const img=el(id);
          await img.decode();
          if(img.naturalWidth!==360||img.naturalHeight!==204||!img.src.endsWith(record.path)||
             el(id+'Link').href!==img.src||!el(id+'Num').textContent.startsWith(record.onBody+' '))
            throw Error(record.path);
        }
        n++;
      }
    }
  }
  return n;
}"""


def test(browser, width, height, output):
    page = browser.new_page(viewport=dict(width=width, height=height))
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.goto((HERE / 'index.html').as_uri())
    page.wait_for_function('!document.getElementById("run").disabled')
    if output:
        output.mkdir(exist_ok=True, parents=True)
        page.screenshot(path=output / f'{width}.png', full_page=True)
    page.locator('#slider').focus()
    page.keyboard.press('ArrowRight')
    assert page.locator('#slider').input_value() == '27'
    assert page.evaluate(PHOTOS) == 36
    assert page.evaluate(MOTION) == 84
    page.locator('#center').click()
    page.locator('#run').click()
    page.wait_for_function('tick >= 12', timeout=5000)
    page.locator('#run').click()
    assert page.evaluate('timer===undefined')
    assert page.evaluate('document.documentElement.scrollWidth') == width
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, photoPairs=36, motionPairs=68, stillPairs=16, errors=errors)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--screenshots', type=Path)
    options = parser.parse_args()
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        report = dict(chrome=browser.version, files={k:sha256((HERE/k).read_bytes()).hexdigest() for k in FILES},
                      tests=[test(browser, w, h, options.screenshots) for w,h in SCREENS])
    (HERE/'viewer.json').write_bytes((json.dumps(report, indent=2)+'\n').encode())
    print(report['tests'])
