"""Check every image and control in the offline Daypost viewer."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/daypost'
CHECK = """async () => {
  const pictures=new Set();
  const steps=new Set();
  for(const [button,width] of [['touch',320],['desktop',1120]]){
    get(button).click();
    if(get(button).getAttribute('aria-pressed')!=='true')throw Error('Selection');
    get('previous').click();
    if(get('step').value!=='miss12')throw Error('Wrap');
    get('next').click();
    if(get('step').value!=='letter')throw Error('Start');
    for(const choice of get('step').options){
      get('step').value=choice.value;
      get('step').dispatchEvent(new Event('change'));
      const stage=choice.value;
      if(document.documentElement.scrollWidth>innerWidth)throw Error('Horizontal overflow at '+stage);
      const wide=stage==='letter'||stage==='clear';
      if(get('newZoom').textContent!==(wide?'1×':'2×')||get('oldZoom').textContent!=='2×')
        throw Error('Incorrect zoom label');
      for(const [node,img,tag] of [['old','prior','before'],['now','current','after']]){
        const image=get(img);
        await image.decode();
        if(!image.src.endsWith('/'+tag+'-sunletter-'+width+'-'+stage+'.jpg') ||
           get(node).href!==image.src||image.naturalWidth!==width||
           image.naturalHeight!==(width===320?568:790))throw Error(image.src);
        const bounds=image.getBoundingClientRect();
        if(bounds.left<0 || bounds.right>innerWidth || bounds.width<245)throw Error('Invalid bounds');
        pictures.add(image.src);
      }
      steps.add(width+'-'+stage);
    }
    get('next').click();
  }
  return {width:innerWidth,comparisons:steps.size,pictures:pictures.size};
}"""


def review(browser,width,screens):
    page = browser.new_page(viewport=dict(width=width,height=840))
    errors = []
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto((ROOT/'index.html').resolve().as_uri())
    if screens:
        screens.mkdir(exist_ok=True,parents=True)
        page.screenshot(path=screens/f'gallery-{width}.png',full_page=True)
    result = page.evaluate(CHECK)
    assert not errors and result==dict(width=width,comparisons=62,pictures=124), (errors,result)
    page.locator('#step').select_option('chart')
    page.locator('#next').press('Enter')
    assert page.locator('#step').input_value()=='sent'
    page.locator('#previous').press('Space')
    assert page.locator('#step').input_value()=='chart'
    page.close()
    return result


if __name__=='__main__':
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--screens',type=Path)
    args = ap.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        data=dict(browser=browser.version,results=[],files={})
        for name in ('index.html','daypost.js','daypost.css'):
            data['files'][name]=sha256((ROOT/name).read_bytes()).hexdigest()
        for width in (1280,768,390,320):
            data['results'].append(review(browser,width,args.screens))
            print(data['results'][-1],flush=True)
    (ROOT/'viewer.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
