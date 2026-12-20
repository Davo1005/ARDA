"""Walk Spoke entirely offline, including every paired photograph and map sample."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from spoke_views import OUT, ENGINES, VIEWS, sha
from spoke_chart import payload

HOME=OUT.parent
PAGE=HOME/'index.html'
ASSETS=('index.html','bend.css','bend.js','route.js')
SCREENSHOT=Path('.local-check/spoke-views')

CHECK="""async ()=>{
  await Promise.all(Array.from(document.images,el=>el.decode()));
  const views=Array.from(document.querySelectorAll('article'));
  return {fits:document.documentElement.scrollWidth<=innerWidth,
    photos:Array.from(document.images,img=>[img.getAttribute('src'),
      img.naturalWidth,img.naturalHeight,img.parentElement.getAttribute('href')]),
    selected:document.querySelectorAll('[aria-pressed=true]').length,
    labels:Array.from(document.querySelectorAll('figcaption .stamp'),el=>el.textContent),
    steps:Array.from({length:Number(frame.max)+1},(_,i)=>{
      frame.value=i;
      frame.dispatchEvent(new Event('input',{bubbles:true}));
      const scale=Number(views[0].querySelector('.ring').getAttribute('r'))/75;
      const delta=scene().ticks[1]-scene().ticks[0];
      return views.every((panel,j)=>{
        const select=k=>panel.querySelector('.'+k);
        const path=track()[sides[j]];
        const s=path.steps[i+Math.max(0,j?delta:-delta)];
        const [x,z,u,v]=s.points;
        const [sx,sy,heading]=select('direction').getAttribute('transform').match(/[-.0-9e+]+/g)
          .filter(token=>!isNaN(Number(token))).map(Number);
        return Math.abs(Number(select('ring').getAttribute('r'))-75*scale)<1e-5&&
          Math.abs(sx-(200+scale*u))<1e-5 && Math.abs(sy-(114-scale*v))<1e-5 &&
          Math.abs(sx-200)<=175.001 && Math.abs(sy-114)<=88.001 &&
          heading===s.heading && select('step').textContent.includes(stamp(s)) &&
          select('phase').textContent.includes('№ '+s.cursor) &&
          Math.abs(Number(select('origin').getAttribute('cx'))-200-scale*x)<1e-5 &&
          Math.abs(Number(select('origin').getAttribute('cy'))-114+scale*z)<1e-5 &&
          Math.abs(parseFloat(select('velocity strong').textContent.replace(',','.'))-s.speed)<.00051 &&
          s.gap.every((d,k)=>Math.abs(Number(select('d'+k).textContent.replace(',','.'))-d)<.0051);
      });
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
            p.locator('#route').select_option(key)
            r=doc['rows'][key]
            test=p.evaluate(CHECK)
            assert test['fits'] and test['selected']==1
            for i,side in enumerate(('before','after')):
                name='views/'+r[side][engine]['file']
                assert test['photos'][i]==[name,640,360,name]
                assert sha((HOME/name).read_bytes())==r[side][engine]['sha256']
                assert str(r[side]['tick']) in test['labels'][i] and str(r[side]['elapsedMs']) in test['labels'][i]
                seen.add(name)
            assert all(test['steps']), (w,engine,key,test)
            total+=len(test['steps'])
            slider=p.locator('#frame')
            slider.press('Home')
            assert slider.input_value()=='0'
            slider.press('ArrowRight')
            assert slider.input_value()=='1'
            slider.press('End')
            assert slider.input_value()==slider.get_attribute('max')
            p.locator('#reset').click()
            assert slider.input_value()==str(p.evaluate('index()'))
            if images and (engine,key)==('webgl','turn'):
                SCREENSHOT.mkdir(exist_ok=True,parents=True)
                p.screenshot(path=str(SCREENSHOT/f'viewer-{w}.png'),full_page=True)
            p.locator('#zoom').click()
            assert p.evaluate("""()=>{
                const [a,b]=Array.from(document.images,im=>getComputedStyle(im));
                return a.transform===b.transform&&a.transform.startsWith('matrix(3,')&&
                  a.transformOrigin===b.transformOrigin&&document.documentElement.scrollWidth<=innerWidth;
            }""")
            p.locator('#zoom').click()
    for key,step in [('entry','ledge'),('change','coast'),('turn','aligned'),('together','finish'),('control','control-exit')]:
        p.locator('#route').select_option(key)
        for target in (step,key):
            p.locator('#pair').click()
            assert p.locator('#route').input_value()==target
            assert slider.input_value()==str(p.evaluate('index()'))
    p.locator('#play').click()
    p.wait_for_function('Number(frame.value)>0 && Number(frame.value)<18')
    p.locator('#play').click()
    assert p.locator('#play').get_attribute('aria-pressed')=='false'
    slider.press('End')
    slider.press('ArrowLeft')
    p.locator('#play').click()
    p.wait_for_function("frame.value===frame.max && !clock")
    p.locator('#reset').click()
    assert slider.input_value()==str(p.evaluate('index()'))
    assert len(seen)==len(list(OUT.glob('*/*.webp'))) and not errors,errors
    assert all(url.startswith('file:') for url in requests)
    p.close()
    return dict(viewport=[w,h],pairs=len(ENGINES)*len(VIEWS),loaded=len(seen),mapSteps=total,offline=True,
                heading=True,radius=True,toggle=True,horizontalOverflow=False,playback=True,keyboard=True,reset=True,zoom=True,errors=errors)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--screenshots',action='store_true')
    args=ap.parse_args()
    assert (HOME/'route.js').read_bytes()==payload().encode()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=dict(chrome=browser.version,files={n:sha((HOME/n).read_bytes()) for n in ASSETS},
                    tests=[exercise(browser,w,h,args.screenshots) for w,h in [(1200,900),(320,568)]])
    (OUT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['tests'])
