"""Reproduce offset taps at the Ink Junction hand press with real touch events."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/giltbarb'
OUT=ROOT/'ink'
CASES=((320,568),(390,844),(568,320),(720,360))
OFFSETS=(0,21,-21)


def run(browser,url,size,expanded=False):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import expect
    from world_scenic_check import observe
    w,h=size
    page=browser.new_page(viewport=dict(width=w,height=h),has_touch=True,is_mobile=True,reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=melbourne',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').tap()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =','window.printState=p.imprint??null;window.arena ='))
    def tap(key,label=None):
        el=page.locator('#inspect-'+key)
        if label:
            expect(el).to_have_text(label)
        el.tap()
    tap('lobby')
    page.wait_for_function("window.visit && window.arena?.world==='melbourne'")
    start=page.evaluate('visit')
    revision=page.evaluate('arena.mapRevision')
    trials=[]
    photos={}
    def photo(name):
        file=f'{w}-{name}.jpg'
        path=OUT/('expanded-'+file if expanded else file)
        photos[path.name]=sha256(page.screenshot(path=path,quality=93)).hexdigest()
    def wait(stage):
        page.wait_for_function('s=>window.printState?.stage===s',arg=stage)
    for face in ('South','North'):
        tap('story','Find the bird')
        choice='story' if face=='South' else 'story-other'
        tap(choice,face+' face')
        tap(choice,'Left sheet' if face=='South' else 'Right sheet')
        tap('story','See mark')
        tap('story-other','Three')
        tap('story','On air')
        tap('story-third','Hand press')
        wait('choose')
        if expanded:
            tap('expand')
        for zoom in (False,True):
            if page.evaluate('visit.zoom')!=zoom:
                tap('magnify')
                page.wait_for_function('zoom=>visit.zoom===zoom',arg=zoom)
            page.locator('#inspect-view').scroll_into_view_if_needed()
            if face=='South':
                photo('2x' if zoom else '1x')
            for offset in OFFSETS:
                wait('choose')
                assert page.locator('#inspect-panel').evaluate("p=>p.classList.contains('expanded-view')")==expanded
                canvas=page.locator('#inspect-view')
                canvas.scroll_into_view_if_needed()
                rect=canvas.bounding_box()
                width,height=rect['width'],rect['height']
                scale=min(width*.77,height*1.25)*(2 if zoom else 1)/(4.35-1.32)
                x=rect['x']+width*.5+offset
                y=rect['y']+height*.5+scale*.324
                assert 0<x<w and 0<y<h
                assert page.evaluate('([x,y])=>document.elementFromPoint(x,y).id',[x,y])=='inspect-view'
                page.touchscreen.tap(x,y)
                page.wait_for_function("['mint','red','ready'].includes(window.printState?.stage)")
                ink=page.evaluate('printState.stage')
                trials.append(dict(face=face,zoom=2 if zoom else 1,frame=[width,height],
                                  pitch=round(.516*scale,3),dx=offset,result=ink))
                if face=='South' and offset==21:
                    photo('offset-'+('2x' if zoom else '1x'))
                # Expanded view hides the retry controls. Restore the toolbar between trials.
                if expanded:
                    tap('expand')
                if ink=='ready':
                    tap('story','Pull')
                    wait('proof')
                    tap('story-other','Ink')
                else:
                    tap('story','Retry')
                wait('choose')
                if expanded:
                    tap('expand')
        if expanded:
            tap('expand')
        tap('frontline','Return to start')
        page.wait_for_function('p=>Object.keys(p).every(k=>visit[k]===p[k])',arg=start)
    page.close()
    assert not errors
    return dict(size=size,trials=trials,photos=photos,revision=revision,restored=True,errors=errors)


def record(url,expanded):
    from playwright.sync_api import sync_playwright
    OUT.mkdir(exist_ok=True)
    rows=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for size in CASES:
            row=run(browser,url,size,expanded)
            print(size,[(t['pitch'],t['dx'],t['result']) for t in row['trials'][:6]],flush=True)
            rows.append(row)
            (OUT/('expanded.json' if expanded else 'taps.json')).write_bytes((json.dumps(rows,indent=2)+'\n').encode())


def verify(name):
    rows=json.loads((OUT/name).read_bytes())
    rev=json.loads((ROOT/'atlas.json').read_bytes())['sectors']['melbourne']['after']
    assert [tuple(row['size']) for row in rows]==list(CASES)
    for row in rows:
        assert row['revision']==rev and row['restored'] and not row['errors']
        assert len(row['photos'])==4
        for name,value in row['photos'].items():
            assert sha256((OUT/name).read_bytes()).hexdigest()==value
        assert len(row['trials'])==12
        for a,b in zip(row['trials'][:6],row['trials'][6:]):
            assert a['face']=='South' and b==dict(a,face='North')
            pitch=round(.516*min(a['frame'][0]*.77,a['frame'][1]*1.25)*a['zoom']/(4.35-1.32),3)
            assert pitch==a['pitch']
            assert a['dx'] in OFFSETS and a['result'] in ('red','mint','ready')
            if a['dx']==0:
                assert a['result']=='red'
        print(row['size'],sum(t['result']=='red' for t in row['trials']),'of 12 red')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('target',help='verify or a local URL')
    parser.add_argument('--expanded',action='store_true')
    args=parser.parse_args()
    if args.target!='verify':
        record(args.target,args.expanded)
    verify('taps.json')
    verify('expanded.json')
