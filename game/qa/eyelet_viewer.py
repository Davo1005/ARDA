"""Check the three printed signs, all layer pairs and 38 photos offline."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/eyelet'
FILES=('index.html','eyelet.js','eyelet.css','layers.js')
CHECK="""async () => {
  const check=(x,text)=>{if(!x)throw Error(text)};
  let diagrams=0, pictures=0;
  for(const selector of document.querySelectorAll('[data-sign]')){
    selector.click();
    const key=selector.dataset.sign;
    check(get('photo').value===key&&selector.getAttribute('aria-pressed')==='true','selector');
    get('layer').value=1;
    get('layer').dispatchEvent(new Event('input'));
    const parts=svg=>[...svg.children].reduce((n,p)=>n+p.getAttribute('d').split('M').length-1,0);
    for(let n=1;n<=5;n++){
      const left=get('before'),right=get('after');
      check(layer===n&&left.childElementCount>0&&right.childElementCount>0,'empty diagram');
      check(parts(right)-parts(left)===3*Math.min(n,3),'ring polygons');
      for(const svg of [left,right]){
        const r=svg.getBBox();
        check(r.width===1058&&r.height===862,'bounds');
        check(!svg.innerHTML.match(/NaN|undefined/),'invalid coordinate');
      }
      diagrams++;
      if(n<5)get('next').click();
    }
    const centre=svg=>[...svg.children].some(p=>p.isPointInFill(new DOMPoint(0,0)));
    check(centre(get('before'))&&centre(get('after')),'filled centre');
    get('full').click();
    check(layer===3&&centre(get('before'))&&!centre(get('after')),'open centre');
    get('prev').click();
    check(layer===2,'previous layer');
    get('full').click();
    check(layer===5,'top print');
  }
  for(const button of document.querySelectorAll('[data-mode]')){
    button.click();
    const engine=button.dataset.mode;
    check(button.getAttribute('aria-pressed')==='true','mode');
    for(const option of get('photo').options){
      get('photo').value=option.value;
      get('photo').dispatchEvent(new Event('change'));
      const a=get('original'),img=a.querySelector('img');
      await img.decode();
      check(img.src.endsWith('/'+option.value+'-'+engine+'.webp')&&img.src===a.href,'photo');
      check(img.naturalHeight===(option.index<14?540:204)&&img.naturalWidth===(option.index<14?960:360),img.src);
      check(document.documentElement.scrollWidth===window.innerWidth,'overflow');
      pictures++;
    }
    get('forward').click();
    check(photo===0,'wrap');
    get('back').click();
    check(photo===18,'return');
  }
  return {diagrams,pictures};
}"""


def exercise(browser,width,height,shots):
    page=browser.new_page(viewport=dict(width=width,height=height))
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto((HERE/'index.html').as_uri())
    assert not errors,errors
    if shots:
        shots.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=shots/f'{width}.png',full_page=True)
        page.locator('#full').click()
        page.locator('.prints').screenshot(path=shots/f'{width}-full.png')
    result=page.evaluate(CHECK)
    assert result==dict(diagrams=15,pictures=38) and not errors,(result,errors)
    page.close()
    return dict(width=width,height=height,errors=errors,**result)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--screenshots',type=Path)
    args=cli.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        tests=[exercise(browser,w,h,args.screenshots) for w,h in [(1260,900),(720,860),(320,568)]]
        report=dict(chrome=browser.version,files={k:sha256((HERE/k).read_bytes()).hexdigest() for k in FILES},
                    tests=tests)
    (HERE/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(tests)
