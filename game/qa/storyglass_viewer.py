"""Exercise Storyglass as an offline page using Playwright and local Chrome."""
from hashlib import sha256
from pathlib import Path
import json

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/storyglass'
OUT=ROOT.parents[3]/'.local-check/storyglass-final/view'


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
    assert page.locator('#frames').input_value()=='8'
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
      let branches=0;
      async function panel(data){
        if(get("clue").textContent!==data.body)throw Error(data.title);
        await load('panel',data.after,568,320);
        get("swap").click();
        await load('panel',data.before,568,320);
        fit();
        get("swap").click();
        pairs++;
      }
      for(const [i,row] of scenes.entries()){
        if(list.selectedIndex!==i || get('title').textContent!==row.name)throw Error("Navigation");
        tabs[0].click();
        for(const [j,story] of row.stories.entries()){
          branch.selectedIndex=j;
          branch.dispatchEvent(new Event("change"));
          await panel(story.start);
          branches++;
          for(const [n,value] of story.options.entries()){
            const b=get('actions').children[n];
            if(!b.textContent.includes(value.label))throw Error("Missing option");
            b.click();
            await panel(value);
            get("actions").firstElementChild.click();
          }
        }
        tabs[1].click();
        for(const side of ["before","after"])await load(side,row.journal[side],568,320);
        fit();
        pairs++;
        get("next").click();
      }
      if(visits.size!==66 || list.selectedIndex!==0)throw Error("Wrap");
      tabs[2].click();
      for(const [j,i] of entrances.entries()){
        get("buildings").children[j].click();
        for(const [k,file] of scenes[i].doors.entries()){
          get("steps").children[k].click();
          await load('door',file,960,540);
          fit();
        }
      }
      tabs[0].click();
      get("actions").children[0].click();
      get("actions").children[1].click();
      if(list.selectedIndex!==1)throw Error("Continue");
      return {files:[...files],pairs,branches,outcomes:visits.size};
    }""")
    assert not errors,errors
    assert len(result['files'])==260 and result['pairs']==125 and result['branches']==35
    page.locator('#frames').select_option('8')
    for i in range(3):
        page.locator(f'button[data-set="{i}"]').click()
        page.evaluate('window.scrollTo(0,0)')
        page.evaluate('Promise.all([...document.images].filter(i=>i.src).map(img=>img.decode()))')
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
    assets=files+['index.html','storyglass.js','storyglass.css','scenes.js']
    hashes={k:sha256((ROOT/k).read_bytes()).hexdigest() for k in assets}
    assert len(hashes)==264
    text=json.dumps(dict(results=results,files=hashes),indent=2)
    (ROOT/'viewer.json').write_bytes((text+'\n').encode())


if __name__=='__main__':
    main()
