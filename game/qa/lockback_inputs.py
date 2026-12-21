"""Exercise the packaged action buttons independently of match setup."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

BOOT="""async () => {
    const {createTouchActions}=await import('/movement-stance.js');
    const {bindTouchAction,cancelTouches}=createTouchActions();
    window.resetControls=cancelTouches;
    window.hits=[];
    for(const el of document.querySelectorAll('button')){
        bindTouchAction(el,()=>hits.push(el.id),{tapFallback:true});
    }
}"""


def run(browser,source,*,fallback=False):
    page=browser.new_page(has_touch=True,viewport={'width':320,'height':568})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    # Local intercepts avoid a running server and never use a player profile.
    page.route('**/*',lambda route:route.abort())
    page.route('http://arda.test/',lambda route:route.fulfill(
        content_type='text/html',body='<button id="left">Jump</button><button id="right">Crouch</button>'))
    page.route('http://arda.test/movement-stance.js',lambda route:route.fulfill(
        content_type='application/javascript',body=source))
    page.goto('http://arda.test/')
    page.evaluate(BOOT)
    left=page.locator('#left')
    right=page.locator('#right')
    left.tap()
    right.click()
    left.press('Space')
    right.press('Enter')
    assert page.evaluate('hits.splice(0)')==['left','right','left','right']

    dev=page.context.new_cdp_session(page)
    def touch(kind,*points):
        dev.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=[
            dict(id=i,x=pos[0],y=pos[1]) for i,pos in enumerate(points,1)]))

    def center(element):
        box=element.bounding_box()
        return (box['x']+box['width']/2,box['y']+box['height']/2)
    a,b=center(left),center(right)
    touch('Start',a)
    touch('Cancel')
    touch('Start',a)
    touch('Move',b)
    touch('End')
    assert page.evaluate('hits.splice(0)')==[]
    for reset in (True,False):
        touch('Start',a)
        touch('Start',a,b)
        if reset:
            page.evaluate('resetControls()')
        touch('End',a)
        touch('End')
        if fallback:page.wait_for_timeout(130)
        assert page.evaluate('hits.splice(0)')==([] if reset else ['right'])
    # A reset between pointerup and the primary native click must also win.
    left.evaluate("e=>e.addEventListener('pointerup',resetControls,{once:true})")
    left.tap()
    assert page.evaluate('hits.splice(0)')==[]
    right.tap()
    assert page.evaluate('hits.splice(0)')==['right'] and not errors
    if fallback:
        # A delayed action should never be replayed after controls reset.
        page.wait_for_timeout(115)
        assert page.evaluate('hits.splice(0)')==[]
        page.evaluate('''()=>document.addEventListener('touchstart',e=>e.preventDefault(),{passive:false})''')
        left.evaluate("e=>e.addEventListener('pointerup',resetControls,{once:true})")
        left.tap()
        page.wait_for_timeout(140)
        assert page.evaluate('hits.splice(0)')==[]
        touch('Start',a)
        touch('Move',b)
        touch('Move',a)
        touch('End')
        page.wait_for_timeout(130)
        assert page.evaluate('hits.splice(0)')==[]
        right.tap()
        page.wait_for_timeout(130)
        assert page.evaluate('hits.splice(0)')==['right'] and not errors
    page.context.close()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('--checkpoint',choices=('lockback','sable','hinge','keyslot','tumbler','ratchet'),default='lockback')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled.')
    release=Path(__file__).resolve().parents[1]/'verification/arda-worlds'/args.checkpoint/'release.json'
    source=(args.game/'wwwroot/movement-stance.js').read_bytes()
    assert sha256(source).hexdigest()==json.loads(release.read_bytes())['changedFiles']['movement-stance.js']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        run(browser,source,fallback=args.checkpoint in ("hinge","keyslot","tumbler","ratchet"))
        print('Passed',browser.version,'tap, click, keyboard, cancellation, drag and reset during release.')
