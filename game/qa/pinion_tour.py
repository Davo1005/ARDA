"""Walk from the shelter to the clock and back to the station guide."""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
from place_postcard_check import download
from platform_tour_check import OBSERVE
from world_scenic_check import observe

CASES=((320,False,False),(1120,False,True),(320,True,False),
       (1120,True,False),(1120,False,False),(320,False,True))


def run(browser,url,output,width,software=False,motion=False):
    touch=width==320
    mode='canvas' if software else 'webgl'
    prefix=f"{mode}-{width}-{'motion' if motion else 'still'}"
    page=browser.new_page(viewport=dict(width=width,height=568 if touch else 790),
                          is_mobile=touch,has_touch=touch,reduced_motion='no-preference' if motion else 'reduce')
    errors=[]
    row=dict(mode=mode,width=width,motion=motion,visits=[],photos={},cards=[],errors=errors)
    page.set_default_timeout(20000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    if software:
        page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext=function(k,...args){
            return k.includes("webgl") ? null : get.call(this,k,...args);
          }""")
    page.goto(url.rstrip('/')+'/?world=yerevan',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
                                'window.viewer=this;window.bird=p.pinion??null;window.arena ='))

    def control(name):
        return page.locator('#inspect-'+name)

    def press(name,label=None):
        b=control(name)
        if label:
            expect(b).to_have_text(label)
        expect(b).to_be_in_viewport()
        if touch and name.startswith('story'):
            box=b.bounding_box()
            assert min(box['width'],box['height'])>=44,box
        b.tap() if touch else b.press('Enter')

    def photo(name):
        file=output/f'{prefix}-{name}.jpg'
        row['photos'][file.name]=hashlib.sha256(page.screenshot(path=file,quality=94)).hexdigest()

    def shown(tag,x,z,stage=None,level=0):
        page.wait_for_function("""([x,z,stage,n])=>Math.hypot(visit.x-x,visit.z-z)<1e-4 &&
            (stage ? bird?.stage===stage && bird.level===n : !bird)""",arg=[x,z,stage,level])
        if stage:
            assert page.evaluate("bird.still")!=motion
            assert abs(page.evaluate('visit.y')-.51)<.001
        rect=control('view').bounding_box()
        assert rect['height']>=120 and rect['width']>=260,rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        row['visits'].append(dict(tag=tag,camera=page.evaluate('visit'),frame=rect))

    def wind(n):
        shown('wind'+str(n),-15.72,30.2,'wind',n)
        expect(control('story')).to_have_text('Fly' if n==3 else 'Wind')

    def flight():
        shown('flight',-15.72,30.2,'flight',3)
        expect(control('story-other')).to_have_text('Tiles')

    def touch_site(tiles=False):
        b=control('view').bounding_box()
        focal=min(.77*b['width'],1.25*b['height'])*(2 if page.evaluate('visit.zoom') else 1)
        x=b['x']+b['width']/2+focal*(-.82/3.662 if tiles else .28/3.636)
        y=b['y']+b['height']/2+focal*(.305/3.662 if tiles else 0)
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)

    def postcard(tag,name):
        if motion or (touch and not software):
            row['cards'].append(download(page,'yerevan',name,output/f'{prefix}-{tag}.png'))

    press('lobby')
    page.wait_for_function("window.visit && window.arena?.world==='yerevan'")
    origin=page.evaluate('visit')
    assert page.evaluate('!!viewer.depot')!=software
    for button,label in [('thread','Follow thread'),('story-other','Gold'),('story','Two'),
                         ('story','Train'),('story-other','Two'),('story','Star')]:
        press(button,label)
    shown('shelter',-3.37,14)
    press('story-third','Clock')
    wind(0)
    photo('clock')
    press('story-other','Arch')
    shown('shelter',-3.37,14)
    press('story-third','Clock')
    wind(0)
    touch_site()
    wind(1)
    press('story-other','Reset')
    wind(0)
    press('magnify')
    page.wait_for_function('!visit.zoom')
    touch_site()
    wind(1)
    page.keyboard.press('Numpad1')
    wind(2)
    press('story-other','Reset')
    wind(0)
    press('magnify')
    page.wait_for_function('visit.zoom')
    for i in (1,2,3):
        page.keyboard.press('Digit1')
        wind(i)
    page.wait_for_function('bird.still||bird.elapsed>500')
    photo('wound')
    press('story-other','Reset')
    wind(0)
    for i in (1,2,3):
        press('story','Wind')
        wind(i)
    touch_site()
    flight()
    if motion:
        page.wait_for_function('bird.elapsed>2750')
        photo('flying')
    page.wait_for_function('bird.still||bird.elapsed>4780')
    photo('bird')
    postcard('portrait','Clockwork bird')
    press('story','Replay')
    flight()
    if motion:
        assert page.evaluate('bird.elapsed<3200')
    press('story-third','Reset')
    wind(0)
    for i in (1,2,3):
        touch_site()
        wind(i)
    press('story','Fly')
    flight()
    touch_site(True)
    shown('tiles',-35.3,33.97)
    photo('jug')
    press('story','Look back')
    shown('return',-37.45,38.42)
    photo('return')
    postcard('sign','Way home')
    press('story','Tiles')
    shown('tiles',-35.3,33.97)
    press('story-other','Bird')
    flight()
    press('magnify')
    page.wait_for_function('!visit.zoom')
    press('story-other','Tiles')
    shown('tiles',-35.3,33.97)
    press('story','Look back')
    shown('return',-37.45,38.42)
    press('story-other','Arch')
    shown('shelter',-3.37,14)
    press('frontline','Return to start')
    page.wait_for_function('p=>!bird && Object.keys(p).every(k=>visit[k]===p[k])',arg=origin)
    press('thread','Follow thread')
    for name in ['story-other','story','story','story-other','story','story-third']:
        press(name)
    wind(0)
    toggle=page.locator('#station-walk-toggle')
    expect(toggle).to_have_text('Station walk')
    toggle.tap() if touch else toggle.press('Enter')
    expect(page.locator('#station-walk')).to_be_visible()
    shown('walk',-2,12)
    expect(control('thread')).to_have_text('Follow thread')
    page.close()
    assert not errors,errors
    print(prefix,len(row['visits']),'visits',len(row['cards']),'cards',flush=True)
    return row


def verify(output):
    rows=json.loads((output/'tour.json').read_bytes())
    assert len(rows)==len(CASES)
    for r,case in zip(rows,CASES,strict=True):
        assert (r['width'],r['mode']=='canvas',r['motion'])==case and not r['errors']
        assert r['visits'][-1]['tag']=='walk' and len(r['visits'])>=28
        assert len(r['cards'])==(2 if r['motion'] or case==(320,False,False) else 0)
        for card in r['cards']:
            assert card['exactFrame'] and card['world']=='yerevan'
            assert hashlib.sha256((output/card['file']).read_bytes()).hexdigest()==card['sha256']
        for file,digest in r['photos'].items():
            assert hashlib.sha256((output/file).read_bytes()).hexdigest()==digest
    print('Six routes and six downloaded postcards verified')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    cli.add_argument('--url')
    args=cli.parse_args()
    if args.url:
        args.output.mkdir(exist_ok=True,parents=True)
        reports=[]
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for case in CASES:
                reports.append(run(browser,args.url,args.output,*case))
                (args.output/'tour.json').write_bytes((json.dumps(reports,indent=2)+'\n').encode())
    verify(args.output)
