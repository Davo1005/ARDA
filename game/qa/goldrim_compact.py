"""Rotate from the marked carving to a short phone, with and without screen cutouts."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import amberfold_jar as a
from playwright.sync_api import sync_playwright
from platform_tour_check import OBSERVE
import waystitch_jar as wide
from presswell_jar import TRAIL


def wait(page):
 page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')


def begin(browser,urs,w=320,h=568):
 page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
 page.set_default_timeout(14000)
 page.goto(urs.rstrip("/")+"/?world=marrakesh",wait_until='domcontentloaded')
 page.locator('#arda-intro-skip').tap()
 page.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.eyeDrop=p.exploreEyeDrop??0;window.arena ='))
 page.locator('#inspect-lobby').tap()
 page.wait_for_function("window.arena?.world==='marrakesh'")
 geometry=page.evaluate(wide.VERTICES)
 page.evaluate(wide.TRACE)
 for _ in TRAIL:page.locator('#inspect-story').tap()
 page.locator('#inspect-story-other').tap()
 page.locator('#inspect-story').tap()
 page.wait_for_function('visit.x===8.233&&visit.z===-16.7&&visit.zoom')
 page.locator('#journal-toggle').tap()
 page.locator('#inspect-magnify').tap()
 return page,geometry


READ="""()=>{
 const el=id=>document.getElementById(id);
 const info=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height,e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight].map(Math.round)};
 const ids=['inspect-panel','field-journal','inspect-view','journal-filter','inspect-touch','inspect-hint'];
 return Object.fromEntries(ids.map(id=>[id,info(el(id))]));
}"""

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/goldrim/compact'
SIZES=[(470,320),(479,320),(480,320),(520,320),(568,320),(640,360),(667,375),(699,390)]
INSETS=[(0,0,0,0),(44,44,0,21)]


def scenarios():
    for n in range(len(INSETS)):
        for w,h in SIZES:
            tabs=['all','closed']
            if w in (470,479,480,568):
                tabs=list(a.FILTERS)+['closed']
            for tab in tabs:
                yield f'{w}-{n}-{tab}',w,h,n,tab


def capture(browser,url,tag):
    page,geometry=begin(browser,url)
    c=page.context.new_cdp_session(page)
    rows={}
    for key,w,h,n,tab in scenarios():
        c.send('Emulation.setSafeAreaInsetsOverride',{'insets':dict(zip(('left','right','top','bottom'),INSETS[n]))})
        page.set_viewport_size(dict(width=w,height=h))
        if tab=='closed':
            page.locator('#journal-toggle').evaluate('e=>e.click()')
        else:
            page.locator('#journal-filter').select_option(tab)
        wait(page)
        out=page.evaluate(wide.SAMPLE)
        box=page.evaluate(READ)
        scroll=page.locator('#field-journal').evaluate("""e=>{
          e.scrollTop=e.scrollHeight;
          const gap=e.scrollHeight-e.scrollTop-e.clientHeight;
          e.scrollTop=0;
          return gap;
        }""")
        row=rows[key]=dict(box=box,gap=scroll,projection=wide.project(geometry,out),
             pose=out['camera'],size=out['size'],edge=out['edge'],eye=out['eyeDrop'],
             buttons={k:v for k,v in out['buttons'].items() if k.startswith('inspect-') or k=='journal-toggle'})
        if tab=='landmarks':
            row['labelOverflow']=page.locator('#journal-places button').evaluate_all(
                'els=>Math.max(...els.map(e=>e.scrollWidth-e.clientWidth))')
        if w in (480,568,699) and tab in ('all','closed','walks'):
            pic=ROOT/f'{tag}-{key}.jpg'
            row['photo']=sha256(page.screenshot(path=pic,quality=95)).hexdigest()
        if tab=='closed':
            page.locator('#journal-toggle').evaluate('e=>e.click()')
    page.close()
    return rows


def verify(data):
    assert set(data)=={'before','after'}
    for rows in data.values():
        assert list(rows)==[r[0] for r in scenarios()]
    for key,w,h,n,tab in scenarios():
        left,right,top,bottom=INSETS[n]
        old,r=[data[t][key] for t in ('before','after')]
        assert r['pose']==old['pose'] and not r['pose']['zoom']
        assert r['box']['inspect-panel'][4:]==[0,0],key
        assert r['projection']['bottomPx']>0 and not r['projection']['below'],key
        assert r['box']['inspect-view'][3]>=64
        assert r['box']['field-journal'][4]==0 and abs(r['gap'])<=1
        if tab=='landmarks':
            assert r['labelOverflow']==0,(key,r['labelOverflow'])
        for control,box in r['buttons'].items():
            assert min(box[:2])>=44 and max(box[2:4])<=0 and box[4]>=0,(key,control,box)
        for name,box in r['box'].items():
            if name=='inspect-panel' or not box[2]:
                continue
            x,y,b,d=box[:4]
            assert x>=left and x+b<=w-right and y>=top and y+d<=h-bottom,(key,name,box)
            if name=='journal-filter':
                assert d>=44
        for tag,row in [('before',old),('after',r)]:
            if w in (480,568,699) and tab in ('all','closed','walks'):
                assert sha256((ROOT/f'{tag}-{key}.jpg').read_bytes()).hexdigest()==row['photo']
    print('Checked',len(data['after']),'pairs')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','verify'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7296')
    args=parser.parse_args()
    path=ROOT/'results.json'
    if args.task=='capture':
        ROOT.mkdir(exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={t:capture(browser,getattr(args,t),t) for t in ('before','after')}
        path.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    verify(json.loads(path.read_bytes()))
