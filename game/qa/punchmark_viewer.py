"""Exercise the local transit gallery and verify each archived image."""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification'/'arda-worlds'/'punchmark'


def inputs(refresh):
    proof=json.loads((ROOT/'views/visibility.json').read_bytes())
    paths=set()
    for phase,edition in proof['editions'].items():
        for name,shot in edition['shots'].items():
            for prefix in ('','canvas/'):
                if prefix and 'canvas' not in shot:
                    continue
                rel=phase+'/'+prefix+name+'.webp'
                paths.add(rel)
                digest=hashlib.sha256((ROOT/'views'/rel).read_bytes()).hexdigest()
                assert digest == (shot['canvas'] if prefix else shot)['sha256']
    assert len(paths)==160
    samples=json.loads((ROOT/'routes/comparison.json').read_bytes())['bytes']
    rows=[]
    for a,b in zip(samples['before'],samples['after'],strict=True):
        assert a['name']==b['name']
        rows.append([a['total'],b['total']])
    data='const costs = '+json.dumps(rows)+';\n'
    if refresh:
        (ROOT/'costs.js').write_bytes(data.encode())
    assert (ROOT/'costs.js').read_text()==data
    return paths


def review(browser,width,output,paths):
    page=browser.new_page(viewport={'width':width,'height':840},has_touch=width==320)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda q:errors.append(q.url))
    page.goto((ROOT/'index.html').as_uri())
    click=page.tap if width==320 else page.click
    page.locator('#new').evaluate('i=>i.decode()')
    page.screenshot(path=output/f'{width}.png',full_page=True)
    assert page.inner_text('#saving')=='86%'
    assert page.locator('#plan').evaluate("s=>getComputedStyle(s).color!==getComputedStyle(s).backgroundColor")
    assert page.locator('.tools button').evaluate_all("bs=>bs.every(b=>b.clientWidth>=b.scrollWidth)")
    for i,pct in enumerate([68,85,86]):
        page.select_option('#plan',str(i))
        assert page.inner_text('#saving')==str(pct)+'%'
    click('#past')
    assert page.input_value('#split')=='100'
    click('#both')
    page.locator('#split').press('ArrowRight')
    assert page.input_value('#split')=='51'
    click('#now')
    click('#canvas')
    assert '/canvas/' in page.locator('#new').get_attribute('src')
    click('#prev')
    assert page.input_value('#view')=='cabinet' and page.is_disabled('#canvas')
    assert '/canvas/' not in page.locator('#new').get_attribute('src')
    click('#next')
    click('#strip button:nth-child(2)')
    assert page.input_value('#view')=='east-step'
    frames=page.evaluate("""async()=>{
      const names=[];
      const each=async()=>{
        for(let i=0;i<2;i++){
          for(let j=0;j<2;j++){
            for (const img of [$('old'),$('new')]){
              await img.decode();
              if(img.naturalWidth!==640||img.naturalHeight!==360)throw Error('Photo dimensions');
              names.push(img.src.split('/views/')[1]);
            }
            if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
            $('lens').click();
          }
          $('stance').click();
        }
      };
      for(const b of $('strip').children){
        b.click();
        await each();
        if(!$('canvas').disabled){
          $('canvas').click();
          await each();
          $('canvas').click();
        }
      }
      return names;
    }""")
    assert len(frames)==len(paths) and set(frames)==paths and not errors, errors
    page.close()
    return dict(width=width,photos=len(frames),touchEmulation=width==320,errors=errors)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--refresh',action='store_true',help='Copy the three measured allocation pairs into costs.js')
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    paths=inputs(args.refresh)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as chrome:
        report=[review(chrome,w,args.output,paths) for w in (1120,320)]
    (args.output/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report)
