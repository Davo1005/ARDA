"""Exercise all archived Clasp pairs without running a server."""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'verification' / 'arda-worlds' / 'clasp'


def inspect(browser, width, output):
    page = browser.new_page(viewport=dict(width=width,height=850),has_touch=width==320)
    errors = []
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda request:errors.append(request.url))
    page.goto((ROOT/'index.html').as_uri())
    page.locator('#newer').evaluate('img=>img.decode()')
    page.screenshot(path=output/f'{width}.png',full_page=True)
    click = page.tap if width==320 else page.click
    click('#step')
    assert page.input_value('#view')=='line-open-west'
    click('#step')
    assert page.input_value('#view')=='line-blocked-west'
    click('#crop')
    click('#both')
    assert page.locator('#frame').get_attribute('class')=='zoom'
    page.locator('#splitter').press('ArrowRight')
    assert page.input_value('#splitter')=='51'
    click('#crop')
    click('#stance')
    click('#next')
    assert page.input_value('#view')=='line-open-east'
    click('#prev')
    click('#stance')
    click('#gallery button:nth-child(2)')
    assert page.input_value('#view')=='nose'
    details = page.evaluate("""async()=>{
      const out=[];
      for(const option of view.options){
        view.value=option.value;
        view.dispatchEvent(new Event('change'));
        for(let i=0;i<2;i++){
          for(let j=0;j<($('lens').hidden?1:2);j++){
            const imgs=[$('older'),$('newer')];
            await Promise.all(imgs.map(im=>im.decode()));
            if(imgs.some(im=>im.naturalWidth!==640||im.naturalHeight!==360))throw Error('Unexpected size');
            if(document.documentElement.scrollWidth>innerWidth)throw Error('Page wider than viewport');
            out.push(imgs.map(im=>im.src.split('/views/')[1]));
            if(!$('lens').hidden)$('lens').click();
          }
          $('stance').click();
        }
      }
      return out;
    }""")
    page.close()
    assert not errors, errors
    proof = json.loads((ROOT/'views/visibility.json').read_bytes())['editions']
    assert len(details)==52
    for idx, edition in enumerate(('before','after')):
        shots = proof[edition]['shots']
        assert {item[idx] for item in details}=={f'{edition}/{k}.webp' for k in shots}
        for k, shot in shots.items():
            assert hashlib.sha256((ROOT/f'views/{edition}/{k}.webp').read_bytes()).hexdigest()==shot['sha256']
    return dict(width=width,pairs=len(details),photos=len(details)*2,errors=errors)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        results=[inspect(browser,w,args.output) for w in (320,1120)]
    (args.output/'viewer.json').write_bytes((json.dumps(results,indent=2)+'\n').encode())
    print(results)
