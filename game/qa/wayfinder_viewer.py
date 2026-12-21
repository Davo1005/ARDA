"""Exercise Wayfinder as an offline page using Playwright and local Chrome."""
from hashlib import sha256
from pathlib import Path
import json

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/wayfinder'
OUT=ROOT.parents[3]/'.local-check/wayfinder-final/view'


def inspect(page,width):
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('requestfailed',lambda r:errors.append(r.url))
    page.goto((ROOT/'index.html').as_uri())
    page.locator('#find').click()
    page.locator('#compare').click()
    for mode in ['before','after','both']:
        page.locator('button[data-mode="'+mode+'"]').click()
        assert page.locator('#pictures figure:visible').count()==(2 if mode=='both' else 1)
    page.locator('#compare').click()
    page.locator('#next').click()
    page.locator('#prev').click()
    assert page.locator('#frames').input_value()=='2'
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
      for(const [i,row] of scenes.entries()){
        if(list.selectedIndex!==i || get('title').textContent!==row.title) throw Error("Navigation");
        for(const [j,v] of row.views.entries()){
          tabs[j].click();
          await load('view',v.photo,960,540);
          fit();
          if(j===1){
            const buttons=get('answers').children;
            buttons[(row.answer+1)%3].click();
            if(found.has(i) || !get('reply').textContent) throw Error("Wrong answer");
            buttons[row.answer].click();
            if(!found.has(i) || found.size!==i+1 || get('continue').hidden) throw Error("Progress");
            fit();
          }
          get('compare').click();
          for(const side of ['before','after']) await load(side,v[side],568,320);
          pairs++;
          fit();
          get('compare').click();
        }
        get('find').click();
        if(!get('reply').textContent.includes(row.detail)) throw Error("Return");
        get('continue').click();
      }
      if(list.selectedIndex!==0 || found.size!==24) throw Error("Incomplete");
      return {files:[...files],pairs,answers:found.size};
    }""")
    assert not errors,errors
    assert len(result['files'])==216 and result['pairs']==72 and result['answers']==24
    page.locator('#frames').select_option('2')
    for i in range(2):
        page.evaluate('window.scrollTo(0,0)')
        page.evaluate('Promise.all([...document.images].map(img=>img.decode()))')
        page.screenshot(path=OUT/f'{width}-{i}.jpg',full_page=True)
        page.locator('#compare').click()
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
    assets=files+['index.html','wayfinder.js','wayfinder.css','scenes.js']
    hashes={k:sha256((ROOT/k).read_bytes()).hexdigest() for k in assets}
    assert len(hashes)==220
    text=json.dumps(dict(results=results,files=hashes),indent=2)
    (ROOT/'viewer.json').write_bytes((text+'\n').encode())


if __name__=='__main__':
    main()
