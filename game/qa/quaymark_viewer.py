"""Exercise the offline Armenian album, every comparison and both loading orders."""
from argparse import ArgumentParser
from base64 import b64decode
from io import BytesIO
from PIL import Image
from quaymark_marks import BASE, WORLD, read
from airwave_views import OPEN, LOAD_800, SNAP
from pathlib import Path
from hashlib import sha256
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quaymark'

def quiz(browser,url):
    page=browser.new_page(viewport=dict(width=1440,height=705))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    assert page.evaluate(LOAD_800,WORLD)==read(ROOT/'atlas.json')['sectors'][WORLD]['after']
    tour=read(BASE/'study.json')['tours'][0]
    pose=tour['shots']['first']['2']['pose']
    states={v['step']:v['cargo'] for v in tour['visits']}
    for stage in ['first','done']+[s+k for k in ('Pick','Miss','Last','Full') for s in ('sun','fir')]:
        actor=dict(pose,id='reader',crouching=False,nurseryLoad=dict(states[stage],elapsed=2000,still=True))
        params=dict(actor=actor,zoom=2,w=1440,h=705,mode='webgl')
        before=page.evaluate(SNAP,params)
        assert page.evaluate(SNAP,params)==before
        image=Image.open(BytesIO(b64decode(before))).convert('RGB')
        image.save(ROOT/'marks'/f'quiz-{stage}.webp',lossless=True,method=3)
    page.close()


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
 for(const first of ['left','right']){
   const other=first==='left'?'right':'left';
   click('reset');await get();
   for(const [action,image] of [[first,'Pick.'],[other,'Miss.'],[first,'Last.'],[first,'Full.'],[other,'done.']]){
      click(action);await get();
      if(!document.getElementById('after').src.includes(image))throw Error(image);
   }
   trials++;
 }
 click('right');
 if(document.getElementById('frames').length!==36)throw Error('Finish');
 for(const [i,tab] of Array.from(document.querySelectorAll('nav button')).entries()){
   if(!i)continue;
   tab.click();
   if(menu.length!==[0,36,50][i])throw Error('Wrong section');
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
 return {width:innerWidth,trials,pairs,pictures:Array.from(pictures).sort()};
}"""


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--shots',type=Path)
    parser.add_argument('--render-url')
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        if args.render_url:
            quiz(browser,args.render_url)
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
                page.locator('#right').tap()
                assert 'sunMiss' in page.locator('#after').get_attribute('src')
                page.locator('#reset').tap()
            page.locator('[data-set="1"]').click()
            page.locator('#split').focus()
            page.keyboard.press('ArrowRight')
            assert page.locator('#split').input_value()=='51'
            page.locator('[data-set="0"]').click()
            row=page.evaluate(TEST)
            assert row['width']==width and row['pairs']==86 and len(row['pictures'])==182 and row['trials']==2 and not errors,errors
            pictures=row.pop('pictures')
            if results:
                assert paths==pictures
            paths=pictures
            row['pictures']=len(paths)
            print(row,flush=True)
            results.append(row)
            page.close()
    paths+=['index.html','quay.css','quay.js']
    data=dict(results=results,files={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    file=ROOT/'viewer.json'
    if args.save:
        file.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    assert data==json.loads(file.read_bytes())
