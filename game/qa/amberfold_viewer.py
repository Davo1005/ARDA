"""Exercise the offline Armenian album, every comparison and the colour puzzle and all 128 races."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/amberfold'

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
 let trials=0;
 for(const path of [[],['left','left'],['left']]){
   click('reset');await get();
   for(const action of path){click(action);await get()}
   click('right');await get();
   if(!document.getElementById('after').src.includes('ticket-2.jpg'))throw Error('Missing ticket');
   trials++;
 }
 click('right');
 if(document.getElementById('frames').length!==13)throw Error('Finish');
 for(const [i,tab] of Array.from(document.querySelectorAll('nav button')).entries()){
   if(!i)continue;
   tab.click();
   if(menu.length!==[0,13,40][i])throw Error('Wrong section');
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
     if(i===1){
       click('focus');
       if(document.getElementById('frame').classList.contains('near'))throw Error('Not wide');
       click('focus');
       if(!document.getElementById('frame').classList.contains('near'))throw Error('Not enlarged');
     }
     click('half');
     pairs++;
     click('next');
   }
 }
 const table=document.querySelector('details');
 table.open=true;
 let checks=0;
 for(let i=0;i<8;i++)for(let j=0;j<8;j++)for(let k=0;k<2;k++){
   for(const [id,v] of [['cyan',i],['amber',j],['leg',k]]){
     const control=document.getElementById(id);control.value=v;control.dispatchEvent(new Event('change'));
   }
   const rows=[...table.querySelectorAll('.measure')];
   const expect=races.map(r=>[r.contacts[k][i][j],r.deck[0][i][k],r.deck[1][j][1-k]]);
   for(let n=0;n<3;n++){
     const text=expect.map(items=>(items[n]/60).toFixed(3)).join(" → ");
     if(!rows[n].textContent.includes(text))throw Error(text);
   }
   checks++;
 }
 if(document.documentElement.scrollWidth>innerWidth)throw Error('Horizontal scroll');
 return {width:innerWidth,trials,pairs,checks,pictures:Array.from(pictures).sort()};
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
                page.locator('#left').tap()
                assert 'teeth-2' in page.locator('#after').get_attribute('src')
                page.locator('#reset').tap()
            page.locator('[data-set="1"]').click()
            page.locator('#split').focus()
            page.keyboard.press('ArrowRight')
            assert page.locator('#split').input_value()=='51'
            page.locator('[data-set="0"]').click()
            row=page.evaluate(TEST)
            assert row['width']==width and row['pairs']==53 and len(row['pictures'])==106 and row['trials']==3 and row['checks']==128 and not errors,errors
            pictures=row.pop('pictures')
            if results:
                assert paths==pictures
            paths=pictures
            row['pictures']=len(paths)
            print(row,flush=True)
            results.append(row)
            page.close()
    paths+=['index.html','platform.css','platform.js','races.js']
    data=dict(results=results,files={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    file=ROOT/'viewer.json'
    if args.save:
        file.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    assert data==json.loads(file.read_bytes())
