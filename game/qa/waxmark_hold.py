"""Walk into the Water tug's dock while switching zoom with Z or a second finger."""
from pathlib import Path
from argparse import ArgumentParser
import datetime
import json

from copperband_walk import OBSERVE, SIZES


def hold(browser,url,tag,size,hybrid=False):
    from playwright.sync_api import expect
    w,h=size
    touch=w==320
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    start=datetime.datetime(2026,12,20,10,0,tzinfo=datetime.timezone.utc)
    page.clock.install(time=start)
    page.goto(url.rstrip('/')+'/?world=harbor',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','harbor',timeout=20000)
    def press(key):
        control=page.locator('#inspect-'+key)
        control.tap() if touch else control.press('Enter')

    def phase(label):
        page.evaluate('key=>window.phase=key',label)

    def tick(n):
        page.clock.run_for(n*16)

    press('lobby')
    page.wait_for_function('window.pose?.zoom===false')
    press('story')
    page.wait_for_function('pose.zoom && Math.abs(pose.x+3.529)<.00001')
    page.locator('#inspect-view').focus()
    if touch:
        session=page.context.new_cdp_session(page)
        def point(selector,idx):
            button=page.locator(selector)
            box=button.bounding_box()
            assert button.evaluate('e=>{let b=e.getBoundingClientRect();return e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}')
            return dict(id=idx,x=box['x']+box['width']/2,y=box['y']+box['height']/2)

        def finger(action,points):
            session.send('Input.dispatchTouchEvent',dict(type='touch'+action,touchPoints=points))

    def start_key(key):
        phase(key)
        if touch:
            p=point('#inspect-touch [data-key="'+key+'"]',1)
            finger('Start',[p])
            return p
        page.keyboard.down(key)

    def end_key(key):
        if touch:
            finger('End',[])
        else:
            page.keyboard.up(key)

    def zoom(p):
        if touch and not hybrid:
            finger('Start',[p,point('#inspect-magnify',2)])
        else:
            page.keyboard.press('z')

    page.clock.pause_at(start+datetime.timedelta(minutes=2))
    tick(3)
    for key in ('ArrowRight','ArrowLeft'):
        start_key(key)
        tick(8)
        end_key(key)
    phase('bearing')
    tick(2)
    page.locator('#inspect-magnify').evaluate('b=>b.click()')
    tick(1)
    page.locator('#inspect-magnify').evaluate('b=>b.click()')
    tick(1)
    phase('reset')
    page.locator('#inspect-heading').evaluate('b=>b.click()')
    tick(12)
    p=start_key('ArrowUp')
    tick(5)
    phase('off')
    zoom(p)
    tick(22)
    end_key('ArrowUp')
    phase('wall')
    tick(3)
    p=start_key('ArrowDown')
    tick(14)
    phase('on')
    zoom(p)
    tick(12)
    end_key('ArrowDown')
    phase('stop')
    tick(8)
    rows=page.evaluate('frames')
    if touch:
        session.detach()
    page.close()
    assert not errors,errors
    return dict(tag=tag,mode='hybrid' if hybrid else 'touch' if touch else 'keyboard',frames=rows)


def capture(folder,old,new):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for tag,url in (('old',old),('new',new)):
            for index,hybrid in ((0,False),(1,True),(1,False)):
                row=hold(browser,url,tag,SIZES[index],hybrid)
                (folder/f"{tag}-{row['mode']}.json").write_text(json.dumps(row),encoding='utf8')
                print(tag,row['mode'],len(row['frames']),flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('old')
    parser.add_argument('new')
    args=parser.parse_args()
    capture(args.folder,args.old,args.new)
