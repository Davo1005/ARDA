"""Walk Typebar entirely offline, including every paired photograph and map sample."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from typebar_views import OUT, ENGINES, VIEWS, sha
from typebar_chart import payload

HOME=OUT.parent
PAGE=HOME/'index.html'
ASSETS=('index.html','press.css','press.js','traces.js')
SCREENSHOT=Path('.local-check/typebar-views')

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
      const idx=3;
      const ok=deck()?$('detail').hidden:[['oldGap',point[3]],['newGap',track().after[i][3]]].every(([id,mm])=>{
        const max=Number($('limit').textContent.split('–')[1].split(' ')[0]);
        const fraction=parseFloat($(id).style.width)/100;
        return Math.abs(fraction*max-mm)<.001 && fraction<=1 && !$('detail').hidden;
      });
      return ok&&old===mark(point)&&next===mark(track().after[i])&&
        $('first').textContent===distance(point[idx])&&$('last').textContent===distance(track().after[i][idx])&&
        $('moment').textContent.includes(String(track().start+i));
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
                assert abs(test['stats'][i]-(r[side]['gapMm'] if key!='deck' else p.evaluate('s=>track()[s][index()][3]',side)))<=.00051
                seen.add(name)
            assert str(r['tick']) in test['stamp'] and str(round((r['tick']+1)*1000/60)) in test['stamp']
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
            if images and (engine,key)==('webgl','corner'):
                SCREENSHOT.mkdir(exist_ok=True,parents=True)
                p.screenshot(path=str(SCREENSHOT/f'viewer-{w}.png'),full_page=True)
            p.locator('#zoom').click()
            assert p.evaluate("""()=>{
                const [a,b]=Array.from(document.images,im=>getComputedStyle(im));
                return a.transform===b.transform&&a.transform.startsWith('matrix(3,')&&
                  a.transformOrigin===b.transformOrigin&&document.documentElement.scrollWidth<=innerWidth;
            }""")
            p.locator('#zoom').click()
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
    return dict(viewport=[w,h],pairs=12,loaded=len(seen),mapSteps=total,offline=True,
                clearanceScale=True,horizontalOverflow=False,playback=True,keyboard=True,reset=True,zoom=True,errors=errors)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--screenshots',action='store_true')
    args=ap.parse_args()
    assert (HOME/'traces.js').read_bytes()==payload().encode()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=dict(chrome=browser.version,files={n:sha((HOME/n).read_bytes()) for n in ASSETS},
                    tests=[exercise(browser,w,h,args.screenshots) for w,h in [(1200,900),(320,568)]])
    (OUT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['tests'])
