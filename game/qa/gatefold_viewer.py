"""Exercise Gatefold as an offline page using Playwright and local Chrome."""
from hashlib import sha256
from pathlib import Path
import json

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/gatefold'
OUT=ROOT.parents[3]/'.local-check/gatefold-final/view'


def inspect(page,width):
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('requestfailed',lambda r:errors.append(r.url))
    page.goto((ROOT/'index.html').as_uri())
    page.locator('button[data-set="1"]').click()
    for mode in ['before','after','both']:
        page.locator('button[data-mode="'+mode+'"]').click()
        assert page.locator('#pictures figure:visible').count()==(2 if mode=='both' else 1)
    page.locator('button[data-set="0"]').click()
    page.locator('#next').click()
    page.locator('#prev').click()
    assert page.locator('#frames').input_value()=='18'
    if width>675:
        page.locator('#sectors button').nth(0).click()
    else:
        page.locator('#frames').select_option('0')
    result=page.evaluate("""async () => {
      const fit=()=>{
        if(document.documentElement.scrollWidth>innerWidth) throw Error("Horizontal overflow");
      };
      const files=new Set();
      let pairs=0;
      const load=async(id,file,w,h)=>{
        const img=get(id);
        await img.decode();
        if(img.getAttribute('src')!==file || img.naturalWidth!==w || img.naturalHeight!==h ||
           !img.clientWidth || files.has(file)) throw Error(file);
        files.add(file);
      };
      let routes=0;
      for(const [i,row] of scenes.entries()){
        if(list.selectedIndex!==i || get('title').textContent!==row.name) throw Error("Navigation");
        tabs[0].click();
        for(const [j,route] of row.routes.entries()){
          stops[j].click();
          await load('view',route.photo,960,540);
          fit();
          if(get('place').textContent!==route.name)throw Error("Route name");
          const track=get('track'),path=get('path');
          if(track.getTotalLength()!==0 || path.getTotalLength()<1)throw Error("Initial position");
          for(const p of [165,500,832]){
            slider.value=p;
            slider.dispatchEvent(new Event('input'));
            if(Math.abs(track.getTotalLength()/path.getTotalLength()-p/1000)>.001)throw Error("Progress");
          }
          get('end').click();
          if(Math.abs(track.getTotalLength()-path.getTotalLength())>.01)throw Error("Endpoint");
          get('home').click();
          routes++;
        }
        for(const [index,folder,w,h] of [[1,"touch",568,320],[2,"story",1120,720]]){
          tabs[index].click();
          for(const side of ['before','after'])await load(side,folder+'/'+side+'-'+row.slug+'.jpg',w,h);
          pairs++;
          fit();
        }
        get('next').click();
      }
      if(list.selectedIndex!==0) throw Error("Wrap");
      return {files:[...files],pairs,routes};
    }""")
    assert not errors,errors
    assert len(result['files'])==168 and result['pairs']==48 and result['routes']==72
    page.locator('#frames').select_option('18')
    for i in range(3):
        page.locator(f'button[data-set="{i}"]').click()
        page.evaluate('window.scrollTo(0,0)')
        page.evaluate('Promise.all([...document.images].map(img=>img.decode()))')
        page.screenshot(path=OUT/f'{width}-{i}.jpg',full_page=True)
    return result


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        for width in [1280,760,390,320]:
            page=browser.new_page(viewport={'width':width,'height':810},offline=True)
            result=inspect(page,width)
            page.close()
            files=result.pop('files')
            results.append(dict(result,width=width,pictures=len(files)))
            print(results[-1])
    assets=files+['index.html','gatefold.js','gatefold.css','scenes.js']
    hashes={k:sha256((ROOT/k).read_bytes()).hexdigest() for k in assets}
    assert len(hashes)==172
    text=json.dumps(dict(results=results,files=hashes),indent=2)
    (ROOT/'viewer.json').write_bytes((text+'\n').encode())


if __name__=='__main__':
    main()
