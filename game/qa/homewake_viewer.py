"""Verify the local viewer, all four poses, 128 image pairs and both crew lists."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/homewake'


def build():
    data=json.loads((ROOT/'sight/sight.json').read_bytes())
    samples={}
    for key,row in data['after']['rows'].items():
        if row['aim']!=15 or row['offsetMm'] not in (0,300,350,400):
            continue
        assert data['before']['rows'][key]==row
        for era in ('before','after'):
            p=ROOT/'sight'/era/(key+'.webp')
            assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
        record={k:row[k] for k in ('victim','withoutA5','body','full','bodyMask','fullMask')}
        for name in ('body','full'):
            mask=record[name+'Mask']
            assert len(set(mask))==len(mask)==record[name]
            assert all(164<=i%360<196 and 88<=i//360<120 for i in mask)
        samples[key]=record
    assert len(samples)==128
    return 'const samples='+json.dumps(samples,separators=(',',':'))+';\n'


def check(browser,output,width):
    page=browser.new_page(viewport={'width':width,'height':880},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
    page.goto((ROOT/'index.html').as_uri())
    page.set_default_timeout(6500)

    def photo(name):
        page.evaluate('()=>document.getElementById("scene").decode()')
        assert page.locator('#scene').get_attribute('src')==f'film/{name}.webp'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    photo('signal')
    page.screenshot(path=output/f'night-{width}.png',full_page=True)
    for name in ('before-delivered','bow','home','signal'):
        page.locator(f'#gallery [data-id="{name}"]').click()
        photo(name)
    page.keyboard.press('1')
    photo('one')
    page.locator('#actions button').first.click()
    page.locator('#spots button').last.click()
    photo('three')
    page.locator('#reset').click()
    page.keyboard.press('Numpad2')
    photo('answer')
    page.locator('#actions button').last.click()
    photo('exposed')
    page.locator('#actions button').first.click()
    photo('answer')
    page.locator('#spots button').first.click()
    photo('home')
    page.locator('#film').click()
    photo('homewake')
    page.locator('#tabs [data-id="viewer"]').click()
    page.wait_for_selector('#pair[data-ready="after-a7-ss-15-350-1x-off-body"]')
    assert '21' in page.locator('#noa5 p').inner_text()
    page.screenshot(path=output/f'pair-{width}.png',full_page=True)
    page.locator('#seat button').last.click()
    page.wait_for_selector('#pair[data-ready="after-c5-ss-15-350-1x-off-body"]')
    assert 'A5' in page.locator('#full p').inner_text() and 'A7' in page.locator('#noa5 p').inner_text()
    count=page.evaluate("""async()=>{
      let n=0;
      for(const era of ['before','after']){
        for(const key of Object.keys(samples)){
          if(!key.endsWith('-full'))continue;
          const [seat,s,aim,offset,zoom,smooth]=key.split('-');
          const stance=s==='ss'?'stand':'low', mask=['body','raw','full'][n%3];
          for(const [group,id] of Object.entries({era,seat,stance,offset,zoom,smooth,mask})){
            if(state[group]!==id)document.querySelector('#'+group+' [data-id="'+id+'"]').click();
          }
          await frame();
          const base=key.slice(0,-5);
          if(document.getElementById('pair').dataset.ready!==era+'-'+base+'-'+mask)throw Error('Pair '+key);
          for(const room of ['full','noa5']){
            const img=document.querySelector('#'+room+' img');
            if(!img.src.endsWith('/'+era+'/'+base+'-'+room+'.webp')||img.naturalWidth!==360||img.naturalHeight!==204)
              throw Error('Image '+key);
            if(!document.querySelector('#'+room+' p').textContent.includes(samples[base+'-'+room].body+' պիքսել'))
              throw Error('Count '+key);
            n++;
          }
          if(document.documentElement.scrollWidth>innerWidth)throw Error('Layout '+key);
        }
      }
      return n;
    }""")
    assert count==256 and not errors,errors
    page.locator('#tabs button').first.click()
    photo('home')
    page.emulate_media(reduced_motion='no-preference')
    page.locator('#reset').click()
    page.keyboard.press('Digit2')
    page.keyboard.press('Digit1')
    photo('homewake')
    page.close()
    return dict(width=width,photos=count,pairs=count//2,errors=errors)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--refresh',action='store_true')
    opts=parser.parse_args()
    opts.output.mkdir(parents=True,exist_ok=True)
    script=build()
    if opts.refresh:
        (ROOT/'frames.js').write_bytes(script.encode())
    assert (ROOT/'frames.js').read_text()==script
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-gpu']) as browser:
        rows=[check(browser,opts.output,width) for width in (320,1120)]
    print(rows)
    (opts.output/'viewer.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())
