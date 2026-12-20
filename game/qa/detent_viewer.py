"""Check the nine active photographs, both backends and both build labels offline."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from detent_timing import ROOT, WINDOWS, summarize


def check(browser,output,width,summary):
    page=browser.new_page(viewport=dict(width=width,height=880))
    errors=[]
    page.set_default_timeout(6000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
    page.goto((ROOT/'index.html').as_uri())
    page.evaluate('() => document.querySelector("#photo").decode()')
    assert page.locator('#frame').inner_text()=='Կադր 78'
    page.screenshot(path=output/f'overview-{width}.png',full_page=True)
    page.keyboard.press('ArrowLeft')
    assert page.locator('#frame').inner_text()=='Կադր 77'
    page.keyboard.press('ArrowRight')
    page.locator('#target button').first.click()
    page.locator('#prev').click()
    assert page.locator('#frame').inner_text()=='Կադր 57'
    rows=page.evaluate("""async()=>{
      const rows=[];
      for(const backend of ['webgl','canvas']){
        document.querySelector('#mode [data-id='+backend+']').click();
        for(const build of ['before','after']){
          document.querySelector('#era [data-id='+build+']').click();
          for(let n=0;n<9;n++){
            const i=Number($('frame').textContent.split(' ')[1]);
            const img=$('photo');
            await img.decode();
            if(!img.src.endsWith('/'+build+'/'+backend+'-'+i+'.webp')||img.naturalWidth!==800||img.naturalHeight!==450)throw Error(img.src);
            if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow '+i);
            if($('graph').querySelectorAll('polyline').length!==2)throw Error('Chart');
            rows.push([i,...Array.from($('numbers').rows[0].cells).slice(1).map(td=>td.textContent)]);
            $('next').click();
          }
        }
      }
      return rows;
    }""")
    expected=[[i]+[f"{summary['frames'][i][arm]:.2f}".replace('.',',') for arm in ('before','after')] for i in WINDOWS]
    assert rows==expected*4 and not errors,(rows,errors)
    page.locator('#target button').last.click()
    assert page.locator('#frame').inner_text()=='Կադր 83'
    page.close()
    return dict(width=width,photos=len(rows),errors=errors)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    output=parser.parse_args().output
    output.mkdir(parents=True,exist_ok=True)
    report=summarize(ROOT/'timing')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-gpu']) as chrome:
        rows=[check(chrome,output,width,report) for width in (320,1120)]
    print(rows)
    (output/'viewer.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())
