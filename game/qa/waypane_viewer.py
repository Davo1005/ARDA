"""Exercise the offline Armenian album, every comparison and all three local image sets."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waypane'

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
   const box=document.getElementById('frame');
   if(box.clientWidth>box.parentElement.clientWidth)throw Error('Clipped comparison');
   if(!box.classList.contains('near') && box.clientWidth<innerWidth/3)throw Error('Missing view');
 };
 const menu=document.getElementById('frames');
 const buttons=document.querySelectorAll('#sectors button');
 if(buttons.length!==24)throw Error('Missing sector');
 for(const [i,b] of Array.from(buttons).entries()){
    b.click();
    if(menu.selectedIndex!==i||document.getElementById('title').textContent!==b.title||
       b.getAttribute('aria-pressed')!=='true')throw Error('Sector mismatch');
    await get();
 }
 for(const [i,tab] of Array.from(document.querySelectorAll('nav button')).entries()){
   tab.click();
   if(menu.length!==[24,8,10][i])throw Error('Wrong section');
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
     if(i===2){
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
            row=page.evaluate(TEST)
            assert row['width']==width and row['pairs']==42 and len(row['pictures'])==84 and not errors,errors
            pictures=row.pop('pictures')
            if results:
                assert paths==pictures
            paths=pictures
            row['pictures']=len(paths)
            print(row,flush=True)
            results.append(row)
            page.close()
    paths+=['index.html','waypane.css','waypane.js','badges.js']
    data=dict(results=results,files={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    file=ROOT/'viewer.json'
    if args.save:
        file.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    assert data==json.loads(file.read_bytes())
