"""Interrupt a Water tug lens tap with Chrome's touch input and a controlled clock."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import datetime
import json

from copperband_walk import OBSERVE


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
    off=point('#inspect-view',3,40)
    results=[]
    # On a phone an extra finger may land on the scenery. Check both lift orders.
    for label in ('single','firstUp','thirdGone','thirdHeld','cancel','blur','again','stop'):
        page.evaluate("""()=>{if(!pose.zoom)document.querySelector('#inspect-magnify').click()}""")
        tick(3)
        startPose=page.evaluate('pose')
        assert startPose['zoom']
        mark(label)
        gesture('Start',up)
        tick(2)
        gesture('Start',up,zoom)
        tick(1)
        if label.startswith('third'):
            gesture('Start',up,zoom,off)
            tick(2)
            if label=='thirdGone':
                gesture('End',off)
        if label=='firstUp':
            gesture('End',up)
        if label=='blur':
            page.evaluate('window.dispatchEvent(new Event("blur"))')
        if label=='stop':
            page.locator('#inspect-frontline').press('Enter')
            tick(4)
        if label=='cancel':
            gesture('Cancel')
        else:
            gesture('End',zoom)
            if label=='thirdHeld':
                gesture('End',off)
            if label!='firstUp':
                gesture('End',up)
        tick(4)
        if label=='thirdGone':
            snap(label)
        end=page.evaluate('pose')
        results.append(dict(phase=label,begin=startPose,end=end))
        mark(None)
    tick(3)
    session.detach()
    frames=page.evaluate('frames')
    events=page.evaluate('log')
    revision=page.evaluate('revision')
    page.clock.resume()
    page.wait_for_function('p=>Math.hypot(p.x-body.x,p.z-body.z)<1e-8&&!pose.zoom',arg=origin)
    page.close()
    assert not errors,errors
    return dict(viewport=list(size),origin=origin,revision=revision,results=results,events=events,frames=frames,shots=shots)


def capture(folder,old,new):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for tag,url in (('prior',old),('test',new)):
            rows=[]
            for size in [(320,568),(390,844)]:
                r=contact(browser,url,tag,size,folder)
                rows.append(r)
                print(tag,size,[(x['phase'],x['end']['zoom'],round(x['end']['z'],3))for x in r['results']],flush=True)
                (folder/(tag+'-interrupt.json')).write_text(json.dumps(rows),encoding='utf8')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--prior',default='http://127.0.0.1:7284')
    parser.add_argument('--test',default='http://127.0.0.1:7285')
    args=parser.parse_args()
    capture(args.folder,args.prior,args.test)
