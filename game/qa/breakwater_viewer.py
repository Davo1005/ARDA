"""Walk Breakwater entirely offline, including every paired photograph and map sample."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from breakwater_views import OUT, ENGINES, VIEWS, sha
from breakwater_chart import payload

HOME=OUT.parent
PAGE=HOME/'index.html'
ASSETS=('index.html','stairs.css','stairs.js','passage.js')
SCREENSHOT=Path('.local-check/breakwater-views')

CHECK="""async ()=>{
  await Promise.all(Array.from(document.images,el=>el.decode()));
  return {fits:document.documentElement.scrollWidth<=innerWidth,
    photos:Array.from(document.images,img=>[img.getAttribute('src'),
      img.naturalWidth,img.naturalHeight,img.parentElement.getAttribute('href')]),
    selected:document.querySelectorAll('[aria-pressed=true]').length,
    stamp:document.getElementById('stamp').textContent,
    stats:Array.from(document.querySelectorAll('figcaption strong'),el=>parseFloat(el.textContent.replace(',','.'))),
    steps:track().before.map((point,i)=>{
      frame.value=i;
      frame.dispatchEvent(new Event('input',{bubbles:true}));
      const old=$('oldBox').getAttribute('transform');
      const next=$('newBox').getAttribute('transform');
      const mark=p=>'translate('+xy(p).join(' ')+')';
      const idx=scene().wall===26?2:3;
      return old===mark(point)&&next===mark(track().after[i])&&
        $('first').textContent===distance(point[idx])&&$('last').textContent===distance(track().after[i][idx])&&
        $('moment').textContent.includes(String(track().time[i]));
    })};
}"""


def exercise(browser,w,h,images):
    p=browser.new_page(offline=True,viewport={'width':w,'height':h})
    errors=[]
    requests=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('requestfailed',lambda req:errors.append(req.url))
    p.on('request',lambda req:requests.append(req.url))
    p.goto(PAGE.as_uri())
    seen=set()
    total=0
    doc=json.loads((OUT/'comparison.json').read_bytes())
    for engine in ENGINES:
        p.locator(f'[data-choice="{engine}"]').click()
        for key in VIEWS:
            seat,corner=key.split('-')
            p.locator(f'[data-choice="{seat}"]').click()
            p.locator(f'[data-choice="{corner}"]').click()
            r=doc['rows'][key]
            test=p.evaluate(CHECK)
            assert test['fits'] and test['selected']==3
            for i,side in enumerate(('before','after')):
                name=f'views/{side}/{engine}-{key}.webp'
                assert test['photos'][i]==[name,640,360,name]
                assert sha((HOME/name).read_bytes())==r[side][engine]['sha256']
                assert abs(test['stats'][i]-r[side]['clearanceMm'])<=.00501
                seen.add(name)
            assert all(str(r[k]) in test['stamp'] for k in ('tick','ms','dt'))
            assert all(test['steps'])
            total+=len(test['steps'])
            slider=p.locator('#frame')
            slider.press('Home')
            assert slider.input_value()=='0'
            slider.press('ArrowRight')
            assert slider.input_value()=='1'
            slider.press('End')
            assert slider.input_value()==slider.get_attribute('max')
            p.locator('#reset').click()
            assert str(r['tick']) in p.locator('#moment').inner_text()
            if images and (engine,key)==('webgl','c4-rail'):
                SCREENSHOT.mkdir(exist_ok=True,parents=True)
                p.screenshot(path=str(SCREENSHOT/f'viewer-{w}.png'),full_page=True)
            p.locator('#zoom').click()
            assert p.evaluate("""()=>{
                const [a,b]=Array.from(document.images,im=>getComputedStyle(im));
                return a.transform===b.transform&&a.transform.startsWith('matrix(3,')&&
                  a.transformOrigin===b.transformOrigin&&document.documentElement.scrollWidth<=innerWidth;
            }""")
            p.locator('#zoom').click()
    assert len(seen)==16 and not errors,errors
    assert all(url.startswith('file:') for url in requests)
    p.close()
    return dict(viewport=[w,h],pairs=8,loaded=len(seen),mapSteps=total,offline=True,
                horizontalOverflow=False,keyboard=True,reset=True,zoom=True,errors=errors)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--screenshots',action='store_true')
    args=ap.parse_args()
    assert (HOME/'passage.js').read_bytes()==payload().encode()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=dict(chrome=browser.version,files={n:sha((HOME/n).read_bytes()) for n in ASSETS},
                    tests=[exercise(browser,w,h,args.screenshots) for w,h in [(1200,900),(320,568)]])
    (OUT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['tests'])
