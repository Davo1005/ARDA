"""Check the two Ink Junction entries, physical ink targets and proof postcard."""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
from place_postcard_check import download
from platform_tour_check import OBSERVE, WALK
from world_scenic_check import observe

CASES=((320,False,False),(1120,False,True),(320,True,False),
       (1120,True,False),(1120,False,False),(320,False,True))
WORLD='melbourne'


def run(browser,url,output,width,software=False,motion=False):
    touch=width==320
    mode='canvas' if software else 'webgl'
    prefix=f"{mode}-{width}-{'motion' if motion else 'still'}"
    page=browser.new_page(viewport=dict(width=width,height=568 if touch else 790),
                          is_mobile=touch,has_touch=touch,reduced_motion='no-preference' if motion else 'reduce')
    errors=[]
    row=dict(mode=mode,width=width,motion=motion,visits=[],photos={},cards=[],errors=errors)
    page.set_default_timeout(45000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    if software:
        page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext=function(k,...args){
            return k.includes("webgl") ? null : get.call(this,k,...args);
          }""")
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
                                'window.viewer=this;window.printState=p.imprint??null;window.arena ='))

    def control(name):
        return page.locator('#inspect-'+name)

    def press(name,label=None):
        button=control(name)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if touch and name.startswith('story'):
            box=button.bounding_box()
            assert min(box['width'],box['height'])>=44,box
        button.tap() if touch else button.press('Enter')

    def photo(name):
        file=output/f'{prefix}-{name}.jpg'
        row['photos'][file.name]=hashlib.sha256(page.screenshot(path=file,quality=94)).hexdigest()

    def shown(stage):
        page.wait_for_function("s=>window.printState?.stage===s",arg=stage)
        camera=page.evaluate('visit')
        assert page.evaluate('printState.still')!=motion
        assert abs(camera['x']-4.35)<.001 and abs(camera['z']-12.25)<.001
        assert camera['y']==0 and not camera['crouch']
        rect=control('view').bounding_box()
        assert rect['height']>=120 and rect['width']>=260,rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        row['visits'].append(dict(stage=stage,camera=camera,frame=rect))

    def tap(x,y,z):
        b=control('view').bounding_box()
        focus=min(b['width']*.77,b['height']*1.25)*(2 if page.evaluate('visit.zoom') else 1)
        u=b['x']+b['width']/2+focus*(z-12.25)/(4.35-x)
        v=b['y']+b['height']/2-focus*(y-1.33)/(4.35-x)
        assert b['x']<u<b['x']+b['width'] and b['y']<v<b['y']+b['height']
        page.touchscreen.tap(u,v) if touch else page.mouse.click(u,v)

    def tower():
        page.wait_for_function("!window.printState && Math.abs(visit.z-17.65)<.001")
        expect(control('story')).to_have_text('Replay')
        expect(control('story-other')).to_have_text('See the lane')
        row['visits'].append(dict(stage='tower',camera=page.evaluate('visit')))

    def entry(north=False):
        press('story','Find the bird')
        press('story-other','North face') if north else press('story','South face')
        press('story-other','Right sheet') if north else press('story','Left sheet')
        press('story','See mark')
        press('story-other','Three')
        press('story','On air')
        tower()
        press('story-third','Hand press')
        shown('choose')

    def restore():
        press('frontline','Return to start')
        page.wait_for_function('p=>!window.printState && Object.keys(p).every(k=>visit[k]===p[k])',arg=origin)
        expect(control('story')).to_have_text('Find the bird')
        expect(control('story-other')).to_be_hidden()
        expect(control('story-third')).to_be_hidden()
        row['visits'].append(dict(stage='restored',camera=page.evaluate('visit')))

    press('lobby')
    page.wait_for_function("window.visit && window.arena?.world==='melbourne'")
    origin=page.evaluate('visit')
    row['revision']=page.evaluate('arena.mapRevision')
    assert page.evaluate('!!viewer.depot')!=software
    entry()
    row['walk']=page.evaluate(WALK)
    assert row['walk']['clearance']>.45 and row['walk']['metres']>.25
    photo('choose')
    tap(1.32,1.006,11.734)
    shown('mint')
    press('story','Retry')
    shown('choose')
    page.keyboard.press('Digit2')
    shown('red')
    photo('wrong')
    press('story-other','Mark')
    page.wait_for_function("!window.printState && visit.y<0")
    press('story-other','Three')
    press('story','On air')
    tower()
    press('story-third','Hand press')
    shown('choose')
    press('magnify')
    page.wait_for_function('!visit.zoom')
    tap(1.32,1.006,12.25)
    shown('red')
    press('story','Retry')
    shown('choose')
    tap(1.32,1.006,12.766)
    shown('ready')
    press('magnify')
    page.wait_for_function('visit.zoom')
    photo('handle')
    tap(1.41,1.558,12.928)
    if motion:
        shown('print')
        page.wait_for_function('printState.elapsed>1200')
        photo('stroke')
    shown('proof')
    photo('proof')
    if motion or (touch and not software):
        row['cards'].append(download(page,WORLD,'Sunbird print',output/f'{prefix}-proof.png'))
    press('story','Again')
    if motion:
        shown('print')
        press('story','Show')
    shown('proof')
    press('story-other','Ink')
    shown('choose')
    page.keyboard.press('Numpad3')
    shown('ready')
    page.keyboard.press('Digit1')
    shown('print' if motion else 'proof')
    press('story-third','On air')
    tower()
    restore()
    entry(True)
    press('story-third','Gold')
    shown('ready')
    press('story','Pull')
    shown('print' if motion else 'proof')
    restore()
    assert not errors,errors
    page.close()
    print(prefix,len(row['visits']),'visits',len(row['cards']),'postcards',flush=True)
    return row


def verify(output):
    rows=json.loads((output/'tour.json').read_bytes())
    assert len(rows)==len(CASES) and len({r['revision'] for r in rows})==1
    for r,case in zip(rows,CASES,strict=True):
        assert (r['width'],r['mode']=='canvas',r['motion'])==case and not r['errors']
        steps=[v['stage'] for v in r['visits']]
        assert steps.count('restored')==2 and steps[-1]=='restored'
        assert steps.count('print')==(4 if r['motion'] else 0)
        assert {'mint','red','ready','choose','proof','tower'}<=set(steps)
        assert len(r['cards'])==(1 if r['motion'] or case==(320,False,False) else 0)
        for card in r['cards']:
            assert card['exactFrame'] and card['world']==WORLD
            assert hashlib.sha256((output/card['file']).read_bytes()).hexdigest()==card['sha256']
        for file,digest in r['photos'].items():
            assert hashlib.sha256((output/file).read_bytes()).hexdigest()==digest
    print('Both approaches on six runs, three exact postcards and all exits verified')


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
