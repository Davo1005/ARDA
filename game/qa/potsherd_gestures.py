"""Exercise the Water tug controls with Chrome's touch input and a controlled clock."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import datetime
import json

from copperband_walk import OBSERVE, SIZES
from dewlace_turn import run as postcards
from waxmark_hold import hold


def contact(browser,url,tag,size,folder):
    from playwright.sync_api import expect
    w,h=size
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
    page.set_default_timeout(10000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    start=datetime.datetime(2026,12,21,0,0,tzinfo=datetime.timezone.utc)
    page.clock.install(time=start)
    page.goto(url.rstrip('/')+'/?world=harbor',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','harbor',timeout=20000)
    page.locator('#inspect-lobby').tap()
    page.wait_for_function('window.pose?.zoom===false')
    origin=page.evaluate('pose.body')
    page.locator('#inspect-story').tap()
    page.wait_for_function('pose.zoom && Math.abs(pose.x+3.529)<.00001')
    page.locator('#inspect-heading').tap()
    page.wait_for_function('pose.yaw===0')
    page.locator('#inspect-view').focus()
    page.evaluate("""()=>{
      window.log=[];
      for(const type of ['touchstart','touchmove','touchend','touchcancel','click']){
        document.addEventListener(type,e=>log.push({phase:window.phase,type,id:e.target.closest('button,canvas')?.id,
          changed:Array.from(e.changedTouches||[],t=>t.identifier),count:e.touches?.length,trusted:e.isTrusted}),true);
      }
    }""")
    session=page.context.new_cdp_session(page)
    page.clock.pause_at(start+datetime.timedelta(minutes=2))
    def mark(label):
        page.evaluate('s=>window.phase=s',label)
    def tick(n=1):
        page.clock.run_for(16*n)
    def point(selector,idx,dx=0):
        button=page.locator(selector)
        b=button.bounding_box()
        p=dict(x=b['x']+b['width']/2+dx,y=b['y']+b['height']/2,id=idx)
        assert button.evaluate('(e,{x,y})=>e.contains(document.elementFromPoint(x,y))',p)
        return p
    def gesture(kind,*points):
        session.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=list(points)))

    shots={}
    def snap(key):
        name=f'{tag}-{w}-{key}.jpg'
        raw=page.screenshot(path=folder/name,quality=94)
        shots[key]=dict(file=name,sha256=sha256(raw).hexdigest(),frame=page.evaluate('frames.length-1'))

    tick(2)
    zoom=point('#inspect-magnify',2)
    up=point('#inspect-touch [data-key="ArrowUp"]',1)
    down=point('#inspect-touch [data-key="ArrowDown"]',1)
    def double(label,move,kind):
        mark(label)
        gesture('Start',move)
        tick(4)
        gesture('Start',move,zoom)
        tick()
        if kind=='cancel':
            gesture('Cancel')
        elif kind=='drag':
            away=dict(zoom,x=zoom['x']-29)
            gesture('Move',move,away)
            gesture('End',away)
        else:
            gesture('End',zoom)
        tick(5)
        if kind!='cancel':
            gesture('End',move)
        tick(2)
        if label in ('release','return'):
            snap(label)

    double('release',up,'release')
    double('return',down,'release')
    double('cancel',up,'cancel')
    double('drag',down,'drag')
    mark('pinchIn')
    a=point('#inspect-view',3,-45)
    b=point('#inspect-view',4,45)
    c=point('#inspect-view',3,-23)
    d=point('#inspect-view',4,23)
    gesture('Start',a,b)
    tick(2)
    gesture('Move',c,d)
    tick(3)
    mark('pinchOut')
    gesture('Move',a,b)
    tick(3)
    gesture('End')
    tick(2)
    # Reverse twice while the previous camera transition is still in flight.
    for label,delay in [('reverse1',16),('reverse2',16),('slow1',96),('slow2',96)]:
        mark(label)
        gesture('Start',zoom)
        gesture('End',zoom)
        if delay==16:
            tick(2)
        else:
            page.clock.fast_forward(delay)
            tick()
    mark('rest')
    tick(16)
    mark(None)
    session.detach()
    frames=page.evaluate('frames')
    events=page.evaluate('log')
    revision=page.evaluate('revision')
    page.clock.resume()
    page.locator('#inspect-frontline').tap()
    expect(page.locator('#inspect-story')).to_have_text('Follow the sand')
    page.wait_for_function('p=>Math.hypot(p.x-body.x,p.z-body.z)<1e-8&&!pose.zoom',arg=origin)
    page.close()
    assert not errors,errors
    return dict(viewport=list(size),revision=revision,events=events,frames=frames,shots=shots,errors=errors)


def capture(folder,old,new):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for tag,url in (('prior',old),('test',new)):
            scripts={name:sha256(urlopen(url+'/'+name,timeout=7).read()).hexdigest()
                     for name in ('client.js','frontline-tour.js','explore-touch.js','solo-camera.js')}
            runs=[]
            for size in [(320,568),(390,844)]:
                runs.append(contact(browser,url,tag,size,folder))
                print(tag,size,len(runs[-1]['frames']),flush=True)
                (folder/f'{tag}-{size[0]}.json').write_text(json.dumps(runs[-1]),encoding='utf8')
            held=[hold(browser,url,tag,SIZES[i],hybrid)for i,hybrid in ((0,False),(1,True),(1,False))]
            cards=[postcards(browser,url,size,tag,folder)for size in SIZES]
            data=dict(scripts=scripts,runs=runs,held=held,cards=cards)
            (folder/f'{tag}.json').write_text(json.dumps(data),encoding='utf8')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--prior',default='http://127.0.0.1:7284')
    parser.add_argument('--test',default='http://127.0.0.1:7285')
    args=parser.parse_args()
    capture(args.folder,args.prior,args.test)
