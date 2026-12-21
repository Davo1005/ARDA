"""Check the offline pulley in Chromium with and without animation."""
from hashlib import sha256
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/slingpost/rope'


def inspect(page,moving):
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    # file:// images taint readback. Check the actual decoded image passed to the canvas.
    page.add_init_script("""const paint=CanvasRenderingContext2D.prototype.drawImage;
      CanvasRenderingContext2D.prototype.drawImage=function(image,...args){
        const result=paint.call(this,image,...args);
        this.canvas.dataset.painted=image.getAttribute('src');
        return result;
      };""")
    page.goto((ROOT/'index.html').as_uri())
    def press(name):
        page.locator('#'+name).click(timeout=4500)
    def frame(index):
        page.wait_for_function('n => !animation && meter.value===Math.min(n,40)',arg=index,timeout=3000)
        expected=('sent' if index==41 else str(index))+'.webp'
        assert page.locator('canvas').get_attribute('data-painted')==expected
    page.wait_for_function('!document.querySelector("#pull").disabled')
    frame(0)
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert page.evaluate("Array.from(document.querySelectorAll('button')).every(b=>b.offsetHeight>=44&&b.offsetWidth>=44)")
    if moving:
        press('pull')
        page.wait_for_function('level>0&&level<1')
        assert page.evaluate("""()=>{
          const from=level;
          document.getElementById('down').click();
          return level===from&&target===0&&!!animation;
        }""")
        frame(0)
    for button,index in [('pull',20),('pull',40),('down',20),('pull',40),('send',41),('reset',0)]:
        press(button)
        frame(index)
        if not moving:
            assert page.evaluate('!animation')
        assert page.locator('#send').is_enabled()==(index==40)
    assert not errors
    return dict(width=page.viewport_size['width'],moving=moving,frames=[0,20,40,20,40,41,0],errors=errors)


if __name__=='__main__':
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        results=[]
        for width in (320,1120):
            for moving in (False,True):
                page=browser.new_page(viewport=dict(width=width,height=760),
                    reduced_motion='no-preference' if moving else 'reduce')
                results.append(inspect(page,moving))
                page.close()
    report=dict(files={name:sha256((ROOT/name).read_bytes()).hexdigest() for name in ('index.html','film.json')},results=results)
    (ROOT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified four pulley previews')
