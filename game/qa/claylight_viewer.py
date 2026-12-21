"""Exercise the offline Armenian album, every comparison and every local postcard."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/claylight'

TEST="""async ()=>{
 const click=id=>document.getElementById(id).click();
 const pictures=new Set();
 let pairs=0;
 const get=async()=>{
   const load=async id=>{
     const image=document.getElementById(id);
     await image.decode();
     if(!image.naturalWidth || !image.src.startsWith('file:'))throw Error('Not local');
     pictures.add(image.getAttribute('src'));
   };
   await Promise.all([load('before'),load('after')]);
   if(document.documentElement.scrollWidth>innerWidth)throw Error('Horizontal scroll');
 };
 const menu=document.getElementById('frames');
 for(const [i,tab] of Array.from(document.querySelectorAll('nav button')).entries()){
   tab.click();
   if(menu.length!==[16,40,17][i])throw Error('Wrong section');
   click('prev');
   if(menu.selectedIndex!==menu.length-1)throw Error('Back');
   click('next');
   for(let j=0;j<menu.length;j++){
     if(menu.selectedIndex!==j)throw Error('Step');
     await get();
     click('old');
     if(document.getElementById('split').value!=='100')throw Error('Before');
     click('now');
     if(document.getElementById('split').value!=='0')throw Error('After');
     if(i===0){
       click('focus');
       if(!document.getElementById('frame').classList.contains('near'))throw Error('Not enlarged');
       click('focus');
       if(document.getElementById('frame').classList.contains('near'))throw Error('Not wide');
     }
     click('half');
     pairs++;
     click('next');
   }
 }
 return {width:innerWidth,pairs,pictures:Array.from(pictures).sort()};
}"""


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--shots',type=Path)
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1280,760,390,320):
            mobile=width<500
            page=browser.new_page(viewport=dict(width=width,height=870 if width>320 else 568),
                                  is_mobile=mobile,has_touch=mobile,offline=True)
            errors=[]
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.goto((ROOT/'index.html').as_uri())
            if args.shots:
                args.shots.mkdir(exist_ok=True,parents=True)
                page.screenshot(path=args.shots/f'album-{width}.jpg',full_page=True)
            if mobile:
                page.locator('#old').tap()
                assert page.locator('#split').input_value()=='100'
                page.locator('#now').tap()
                assert page.locator('#split').input_value()=='0'
            page.locator('[data-set="1"]').click()
            page.locator('#half').click()
            page.locator('#split').focus()
            page.keyboard.press('ArrowRight')
            assert page.locator('#split').input_value()=='51'
            page.locator('[data-set="0"]').click()
            data=json.loads((ROOT/'timing.json').read_bytes())
            for mode in ('canvas','webgl'):
                page.select_option('#engine',mode)
                for phase in ('first','repeat'):
                    page.select_option('#visit',phase)
                    actual=page.locator('.time b').all_text_contents()
                    expected=[data[mode]['summary'][f'{phase}-{step}-ms'][tag]['median']
                              for step in ('open','repair','sow') for tag in ('before','after')]
                    assert [float(v.split()[0]) for v in actual]==expected
            row=page.evaluate(TEST)
            assert row['width']==width and row['pairs']==73 and len(row['pictures'])==114 and not errors,errors
            pictures=row.pop('pictures')
            if results:
                assert paths==pictures
            paths=pictures
            row['pictures']=len(paths)
            print(row,flush=True)
            results.append(row)
            page.close()
    paths+=['index.html','claylight.css','claylight.js','visits.js']
    data=dict(results=results,files={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    file=ROOT/'viewer.json'
    if args.save:
        file.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    assert data==json.loads(file.read_bytes())
