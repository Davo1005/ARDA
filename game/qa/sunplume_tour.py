"""Follow the copper marks from the kiln to the tile and test both retries."""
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
    page.goto(url.rstrip('/')+'/?world=gyumri',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
                                'window.viewer=this;window.glass=p.glaze??null;window.arena ='))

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

    def shown(stage):
        page.wait_for_function("s=>window.glass?.stage===s",arg=stage)
        assert page.evaluate('glass.still')!=motion
        camera=page.evaluate('visit')
        assert abs(camera['x']+25.322)<.001 and abs(camera['z']+19.025)<.001
        assert camera['y']==0 and not camera['crouch']
        rect=control('view').bounding_box()
        assert rect['height']>=120 and rect['width']>=260,rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        row['visits'].append(dict(tag=stage,camera=camera,frame=rect))

    def tap(u,v,h):
        b=control('view').bounding_box()
        focus=min(b['width']*.77,b['height']*1.25)*(2 if page.evaluate('visit.zoom') else 1)
        x=b['x']+b['width']/2+focus*u/(520-h)
        y=b['y']+b['height']/2-focus*v/(520-h)
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)

    def old(name,x,z):
        page.wait_for_function("p=>!window.glass && Math.hypot(visit.x-p[0],visit.z-p[1])<.001",arg=[x,z])
        row['visits'].append(dict(tag=name,camera=page.evaluate('visit')))

    def start():
        for name,label in [('story','Light a kiln'),('story','Find key'),('story','Trace power'),
                           ('story','Follow reel'),('story','Feather'),('story-other','Right kiln'),
                           ('story','Turn key')]:
            press(name,label)
        old('lit',16.78,-23)
        press('story-third','Tile')
        shown('seal')

    press('lobby')
    page.wait_for_function("window.visit && window.arena?.world==='gyumri'")
    origin=page.evaluate('visit')
    assert page.evaluate('!!viewer.depot')!=software
    start()
    photo('closed')
    press('story-other','Kiln')
    old('lit',16.78,-23)
    press('story-third','Tile')
    shown('seal')
    tap(0,4,11)
    shown('choose')
    page.wait_for_function('glass.still||glass.elapsed>1400')
    photo('opened')
    tap(-88,-60,5)
    shown('one')
    photo('left')
    press('story','Retry')
    shown('choose')
    page.keyboard.press('Digit3')
    shown('two')
    photo('right')
    press('story','Retry')
    shown('choose')
    press('magnify')
    page.wait_for_function('!visit.zoom')
    tap(88,-60,5)
    shown('two')
    press('story','Retry')
    shown('choose')
    press('magnify')
    page.wait_for_function('visit.zoom')
    page.wait_for_function('glass.still||glass.elapsed>1420')
    tap(0,-60,5)
    shown('whole')
    if motion:
        page.wait_for_function('glass.elapsed>980')
        photo('flight')
    page.wait_for_function('glass.still||glass.elapsed>4110')
    photo('whole')
    if motion or (touch and not software):
        row['cards'].append(download(page,'gyumri','Sunbird tile',output/f'{prefix}-tile.png'))
    press('story','Replay')
    shown('whole')
    if motion:
        assert page.evaluate('glass.elapsed<2400')
    press('story-third','Kiln')
    old('lit',16.78,-23)
    press('story-other','Close vents')
    old('cold',16.78,-23)
    press('story','Turn key')
    press('story-third','Tile')
    shown('seal')
    page.keyboard.press('Digit1')
    shown('choose')
    page.keyboard.press('Numpad2')
    shown('whole')
    press('story-other','Rack')
    old('rack',-24.55,-18.39)
    photo('rack')
    press('story-other','Check jar')
    old('jar',-24.982,-22.459)
    press('frontline','Return to start')
    page.wait_for_function('p=>!glass && Object.keys(p).every(k=>visit[k]===p[k])',arg=origin)
    start()
    press('story','Open')
    shown('choose')
    press('story','Left')
    shown('one')
    press('story-other','Jar')
    old('jar',-24.982,-22.459)
    press('frontline','Return to start')
    start()
    press('story','Open')
    shown('choose')
    press('story-other','Middle')
    shown('whole')
    press('frontline','Return to start')
    page.wait_for_function('p=>!glass && Object.keys(p).every(k=>visit[k]===p[k])',arg=origin)
    row['visits'].append(dict(tag='restored',camera=page.evaluate('visit')))
    page.close()
    assert not errors,errors
    print(prefix,len(row['visits']),'visits',len(row['cards']),'cards',flush=True)
    return row


def verify(output):
    rows=json.loads((output/'tour.json').read_bytes())
    assert len(rows)==len(CASES)
    for r,case in zip(rows,CASES,strict=True):
        assert (r['width'],r['mode']=='canvas',r['motion'])==case and not r['errors']
        assert r['visits'][-1]['tag']=='restored' and len(r['visits'])>=28
        assert len(r['cards'])==(1 if r['motion'] or case==(320,False,False) else 0)
        for card in r['cards']:
            assert card['exactFrame'] and card['world']=='gyumri'
            assert hashlib.sha256((output/card['file']).read_bytes()).hexdigest()==card['sha256']
        for file,digest in r['photos'].items():
            assert hashlib.sha256((output/file).read_bytes()).hexdigest()==digest
    print('Six routes and three downloaded postcards verified')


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
