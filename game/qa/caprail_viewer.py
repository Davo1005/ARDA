"""Check every Caprail camera, plan position, measurement and photo while offline."""
import argparse
import json
from playwright.sync_api import sync_playwright
from caprail_views import OUT, WORK, ENGINES, STAGES, VIEWS, sha
from caprail_chart import payload

HOME = OUT.parent
ASSETS = ('index.html','stairs.css','stairs.js','passage.js')

CHECK = """async ()=>{
  await Promise.all(Array.from(document.images,el=>el.decode()));
  return {fits:document.documentElement.scrollWidth<=innerWidth,
    photos:Array.from(document.images,img=>[img.getAttribute('src'),
      img.naturalWidth,img.naturalHeight,img.parentElement.getAttribute('href')]),
    selected:document.querySelectorAll('[aria-pressed=true]').length,
    stamp:$('stamp').textContent,
    stats:Array.from(document.querySelectorAll('figcaption strong'),el=>parseFloat(el.textContent.replace(',','.'))),
    steps:track().before.map((point,i)=>{
      frame.value=i;
      frame.dispatchEvent(new Event('input',{bubbles:true}));
      const old=$('oldBox').getAttribute('transform');
      const next=$('newBox').getAttribute('transform');
      const mark=p=>'translate('+xy(p).join(' ')+')';
      const axis={26:2,20:3,22:4}[scene().wall];
      const end=track().after[i],limit=parseFloat($('limit').textContent.replace(',','.'));
      const valid=(id,state)=>Math.abs(parseFloat($(id).style.width)*limit/100-state[axis])<.01;
      return old===mark(point)&&next===mark(end)&&$('first').textContent===distance(point[axis])&&
        $('last').textContent===distance(end[axis])&&$('moment').textContent.includes(String(when(track(),i)))&&
        valid('oldGauge',point)&&valid('newGauge',end)&&document.documentElement.scrollWidth<=innerWidth;
    })};
}"""


def exercise(browser,w,h,images):
    page = browser.new_page(offline=True,viewport={'width':w,'height':h})
    errors, requests = [], []
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('requestfailed',lambda req:errors.append(req.url))
    page.on('request',lambda req:requests.append(req.url))
    page.goto((HOME/'index.html').as_uri())
    page.locator('#play').click()
    page.wait_for_function("Number(frame.value)>0")
    page.locator('#play').click()
    assert page.locator('#play').get_attribute('aria-pressed')=='false'
    page.locator('#reset').click()
    seen = set()
    total = 0
    doc = json.loads((OUT/'comparison.json').read_bytes())
    for engine in ENGINES:
        page.locator(f'[data-choice="{engine}"]').click()
        for tag,(seat,variant,wall,tick) in VIEWS.items():
            page.locator(f'[data-choice="{seat}"]').click()
            page.locator('#variant').select_option(str(variant))
            part = tag.split('-')[-1]
            page.locator(f'[data-part="{part}"]').click()
            row = doc['rows'][tag]
            test = page.evaluate(CHECK)
            assert test['fits'] and test['selected']==3,(tag,test['selected'])
            for i,side in enumerate(STAGES):
                view = row[side][engine]
                name = 'views/'+view['file']
                assert test['photos'][i]==[name,640,360,name]
                assert sha((HOME/name).read_bytes())==view['sha256']
                assert abs(test['stats'][i]-row[side]['clearanceMm'])<=.000501
                seen.add(name)
            assert all(str(row[k]) in test['stamp'] for k in ('tick','ms','dt'))
            assert all(test['steps']),(tag,w,test['steps'])
            total += len(test['steps'])
            slider = page.locator('#frame')
            slider.press('Home')
            assert slider.input_value()=='0'
            slider.press('ArrowRight')
            assert slider.input_value()=='1'
            slider.press('End')
            assert slider.input_value()==slider.get_attribute('max')
            page.locator('#closest').click()
            assert str(row['after']['nearestTick']) in page.locator('#moment').inner_text()
            page.locator('#reset').click()
            assert str(tick) in page.locator('#moment').inner_text()
            if images and engine=='webgl' and tag in ('c4-90-26','a2-16-wall'):
                WORK.mkdir(exist_ok=True,parents=True)
                page.screenshot(path=str(WORK/f'viewer-{tag}-{w}.png'),full_page=True)
            page.locator('#zoom').click()
            assert page.evaluate("""()=>{
                const [a,b]=Array.from(document.images,im=>getComputedStyle(im));
                return a.transform===b.transform&&a.transform.startsWith('matrix(3,')&&
                  a.transformOrigin===b.transformOrigin&&document.documentElement.scrollWidth<=innerWidth;
            }""")
            page.locator('#zoom').click()
    assert seen=={p.relative_to(HOME).as_posix() for p in OUT.glob('*/*.webp')}
    assert not errors,errors
    assert all(url.startswith('file:') for url in requests)
    page.close()
    return dict(viewport=[w,h],pairs=len(ENGINES)*len(VIEWS),loaded=len(seen),mapSteps=total,offline=True,
                horizontalOverflow=False,keyboard=True,reset=True,zoom=True,playPause=True,closest=True,errors=errors)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--screenshots',action='store_true')
    args=ap.parse_args()
    assert (HOME/'passage.js').read_bytes()==payload()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report = dict(chrome=browser.version,files={n:sha((HOME/n).read_bytes()) for n in ASSETS},
                      tests=[exercise(browser,w,h,args.screenshots) for w,h in [(1200,900),(320,568)]])
    (OUT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['tests'])
