"""Offline Drydock check with both camera feeds, overlay pixels and synchronized controls."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from drydock_chart import payload
from drydock_views import ENGINES, OUT, SIDES, TICKS, VIEWS, WORK, sha

HOME=OUT.parent
ASSETS=('index.html','frames.js','quay.css','quay.js')
CHECK="""async ()=>{
  const list=[];
  for (const mode of ['webgl','canvas']){
    document.querySelector('[data-choice="'+mode+'"]').click();
    for(const o of route.options){
      route.value=o.value;
      route.dispatchEvent(new Event('change'));
      for(let i=0;i<3;i++){
        slider.value=i;
        await show();
        const names=[];
        for(const side of sides){
          const el=$(side),img=el.querySelector('img');
          await img.decode();
          const path='views/'+row()[side];
          if(img.naturalWidth!==640 || img.naturalHeight!==360 ||
             !img.src.endsWith(path)||el.querySelector('a').getAttribute('href')!==path||
             !img.alt.includes(String(row().ms)))throw Error(path);
          const ctx=el.querySelector('canvas').getContext('2d'),px=ctx.getImageData(0,0,640,360).data;
          const yellow=[];
          for(let j=0;j<px.length;j+=4)if(px[j]===255&&px[j+1]===227&&px[j+2]===69)yellow.push(j/4);
          if(yellow.join()!==weather.masks[row()[side]].join()||
              parseInt(el.querySelector('strong').textContent)!==yellow.length)throw Error('Weather mask '+path);
          names.push(row()[side]);
        }
        if(document.documentElement.scrollWidth>innerWidth||!$('moment').textContent.includes(String(row().ms)))
          throw Error(o.value+' '+mode);
        list.push([mode+'-'+o.value+'-'+row().t,...names]);
      }
    }
  }
  return list;
}"""


def exercise(browser,w,h,screenshot):
    p=browser.new_page(offline=True,viewport=dict(width=w,height=h))
    errors=[]
    calls=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('requestfailed',lambda r:errors.append(r.url))
    p.on('request',lambda r:calls.append(r.url))
    p.goto((HOME/'index.html').as_uri())
    p.wait_for_selector('.pictures[aria-busy="false"]')
    if screenshot:
        WORK.mkdir(parents=True,exist_ok=True)
        p.screenshot(path=str(WORK/f'viewer-{w}.png'),full_page=True)
    data=json.loads((OUT/'comparison.json').read_bytes())
    rows=p.evaluate(CHECK)
    seen=set()
    assert len(rows)==len(VIEWS)*len(ENGINES)*len(TICKS)
    for tag,a,b in rows:
        for side,name in zip(SIDES,(a,b)):
            r=data['rows'][tag][side]
            assert r['file']==name and r['sha256']==sha((OUT/name).read_bytes())
            seen.add(name)
    p.locator('#route').select_option('entry')
    p.locator('[data-choice=webgl]').click()
    f=p.locator('#frame')
    f.press('Home')
    f.press('ArrowRight')
    assert f.input_value()=='1'
    p.wait_for_function("$('moment').textContent.includes('16618')")
    p.locator('#zoom').click()
    p.locator('#mark').click()
    assert p.evaluate("""()=>{
      const [a,b]=Array.from(document.querySelectorAll('.layer'),el=>getComputedStyle(el));
      return a.transform===b.transform&&a.transform.startsWith('matrix(4,')&&a.transformOrigin===b.transformOrigin&&
        Array.from(document.querySelectorAll('canvas')).every(c=>getComputedStyle(c).display==='block')&&
        document.documentElement.scrollWidth<=innerWidth;
    }""")
    if screenshot:
        p.screenshot(path=str(WORK/f'viewer-zoom-{w}.png'),full_page=True)
    start=p.locator('.pictures').get_attribute('data-centre')
    p.locator('#after .photo').click(position=dict(x=40,y=55))
    assert start!=p.locator('.pictures').get_attribute('data-centre')
    p.locator('#play').click()
    p.wait_for_function('slider.value!=="1" && photos.getAttribute("aria-busy")==="false"')
    p.locator('#play').click()
    assert p.locator('#play').get_attribute('aria-pressed')=='false'
    p.locator('#mark').click()
    p.locator('#zoom').click()
    assert p.locator('.pictures').get_attribute('class')=='pictures'
    assert all(url.startswith('file:') for url in calls) and not errors,errors
    p.close()
    return dict(viewport=[w,h],pairs=len(rows),photos=len(seen),offline=True,horizontalOverflow=False,
                weatherMasks=2*len(rows),clock=True,keyboard=True,zoom=True,errors=errors)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--screenshots',action='store_true')
    args=ap.parse_args()
    assert (HOME/'frames.js').read_bytes()==payload().encode()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        result=dict(chrome=browser.version,files={n:sha((HOME/n).read_bytes()) for n in ASSETS},
                    tests=[exercise(browser,w,h,args.screenshots) for w,h in [(1200,900),(320,568)]])
    (OUT/'viewer.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['tests'])
