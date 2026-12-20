"""Exercise the offline lamp comparison, frame playback, crop choices and width controls."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/filigree'
FILES = ('index.html', 'review.js', 'review.css', 'gauges.js', 'motion/frames.js')
SCREENS = ((1260, 900), (320, 568))

PHOTOS = """async () => {
  let count=0;
  for(let s=0;s<2;s++)for(let m=0;m<2;m++){
    select(s,0,m,0);
    const shots=el('shots').children;
    if(shots.length!==6)throw Error('Missing shots');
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
  const check=(b,what)=>{if(!b)throw Error(what)};
  for(let s=0;s<4;s++)for(let e=0;e<2;e++){
    await choose(s,e);
    check(!!pair,'Missing sequence');
    const name=['south','across','wall','north'][s]+(e?'-canvas':'-webgl');
    for(let i=0;i<61;i++){
      el('walk').value=i+1;
      el('walk').dispatchEvent(new Event('input'));
      check(tick===i&&el('tick').textContent===(i+1)+' / 61','Frame index');
      check(el('strength').textContent===motion.counts[name][i]+' փիքսել','Changed pixels');
      check(el('profile').children[i].classList.contains('current'),'Current bar');
      for(const [j,id] of ['first','second'].entries()){
        const [file,...bounds]=el(id).lastDraw;
        check(file.endsWith(motion.names[name][j]),'Wrong file');
        check(String(bounds)===String([i%8*160,Math.floor(i/8)*112,160,112,0,0,160,112]),'Frame crop');
      }
      n++;
    }
    el('least').click();
    if(s<3)check(pair.counts[tick]===Math.min(...pair.counts),'Weakest frame');
  }
  for(const b of el('widths').children){
    b.click();
    const w=Number(b.textContent);
    check(Number(el('upright').getAttribute('width'))===w,'Diagram');
    check(el('added').textContent===String(gauges[w][0]),'Count');
    check(el('margin').textContent===String(gauges[w][1]).replace('.',',')+' մմ','Margin');
  }
  return n;
}"""


def test(browser, width, height, output):
    page = browser.new_page(viewport=dict(width=width, height=height))
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.add_init_script("""const paint=CanvasRenderingContext2D.prototype.drawImage;
      CanvasRenderingContext2D.prototype.drawImage=function(src,...args){
        this.canvas.lastDraw=[src.src,...args];
        return paint.call(this,src,...args);
      };""")
    page.goto((HERE / 'index.html').as_uri())
    page.wait_for_function('!document.getElementById("run").disabled')
    if output:
        output.mkdir(exist_ok=True, parents=True)
        page.screenshot(path=output / f'{width}.png', full_page=True)
    page.locator('#slider').focus()
    page.keyboard.press('ArrowRight')
    assert page.locator('#slider').input_value() == '27'
    assert page.evaluate(PHOTOS) == 24
    assert page.evaluate(MOTION) == 488
    page.locator('#center').click()
    page.locator('#run').click()
    page.wait_for_function('tick >= 32', timeout=5000)
    page.locator('#run').click()
    assert page.evaluate('timer===undefined')
    assert page.evaluate('document.documentElement.scrollWidth') == width
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, photoPairs=24, motionPairs=488, gauges=8, errors=errors)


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
