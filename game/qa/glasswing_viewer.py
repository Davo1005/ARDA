"""Exercise all street photos, duel viewpoints and moving camera positions offline."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/glasswing'
FILES=['index.html','glasswing.css','glasswing.js','motion/frames.js','lamp/frames.js']
TEST="""async () => {
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const press=async b=>{b.click();while(ready!==pending)await new Promise(r=>setTimeout(r,5))};
  let pairs=0,steps=0;
  for(const engine of modes) {
    await press(document.querySelector('[data-mode='+engine+']'));
    for(const name of ['lamp','actors','walk']){
      await press(document.querySelector('[data-tab='+name+']'));
      check(tab===name&&engine===mode,'tab');
      const limit={lamp:12,actors:18,walk:4}[tab];
      check(scene().length===limit,'rows');
      indices[tab]=0;
      for(let i=0;i<limit;i++){
        el('scene').selectedIndex=i;
        el('scene').dispatchEvent(new Event('change'));
        while(ready!==pending)await new Promise(r=>setTimeout(r,5));
        check(index()===i&&document.documentElement.scrollWidth===innerWidth,'screen '+name+i);
        check(canvases.every(c=>c.width&&c.height),'photo');
        if(tab==='walk'){
          for(let n=0;n<=60;n++){
            el('frame').value=n;
            el('frame').dispatchEvent(new Event('input'));
            check(labels[1].textContent.startsWith(counts[n]+' '),'bar');
            check(canvases.every(c=>c.width===208&&c.height===136),'walk');
            steps++;
          }
          el('weak').click();
          check(counts[tick]===Math.min(...counts),'weak');
        }else{
          if(tab==='actors'){
            const item=gallery()[i];
            check(versions.every((k,j)=>labels[j].textContent.startsWith(item[k].body+' ')),'mask');
          }
          check(zoom&&canvases[0].width<640,'detail');
          await press(el('zoom'));
          check(!zoom&&canvases[1].width===(name==='lamp'?960:gallery()[i].width),'full');
          await press(el('zoom'));
          pairs++;
        }
      }
      await press(el('next'));
      check(index()===0,'wrap');
      await press(el('prev'));
      check(index()===limit-1,'back');
      if(tab==='actors'){
        const a=gallery()[index()];
        await press(el('reverse'));
        check(gallery()[index()].observer===a.target,'reverse');
      }
    }
  }
  await press(el('compare'));
  check(tab==='walk'&&mode==='canvas'&&index()===2&&counts[tick]===4,'minimum');
  return {pairs,steps};
}"""


def visit(browser,width,height,shots):
    page=browser.new_page(viewport={'width':width,'height':height})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((HERE/'index.html').as_uri())
    page.wait_for_function('ready>0 && ready===pending')
    if shots:
        shots.mkdir(exist_ok=True,parents=True)
        page.screenshot(path=shots/f'{width}.png',full_page=True)
        page.evaluate("openTab('actors')")
        page.screenshot(path=shots/f'{width}-actors.png',full_page=True)
    result=page.evaluate(TEST)
    assert result==dict(pairs=60,steps=488)
    if shots:
        page.screenshot(path=shots/f'{width}-walk.png',full_page=True)
    page.locator('#play').click()
    page.wait_for_function("timer!==undefined && tick>4")
    page.locator('#play').click()
    assert page.evaluate('timer===undefined') and not errors,errors
    page.close()
    return dict(width=width,height=height,errors=errors,**result)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--screenshots',type=Path)
    args=cli.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=dict(chrome=browser.version,files={k:sha256((HERE/k).read_bytes()).hexdigest() for k in FILES},
                    tests=[visit(browser,w,h,args.screenshots) for w,h in [(1260,900),(720,860),(320,568)]])
    (HERE/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['tests'])
