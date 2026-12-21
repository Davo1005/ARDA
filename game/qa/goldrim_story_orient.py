"""Rotate the 1× jar stop with and without the journal, then leave the pose."""
from argparse import ArgumentParser
from pathlib import Path
from math import pi
import waystitch_jar as wide
from presswell_jar import TRAIL, SIZES, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/goldrim/story'
SCRATCH=Path('.local-check/goldrim-story')
VIEWS=(*SIZES,(479,320),(480,320),(500,320),(519,320),(520,320),(540,360),(568,320),
       (640,360),(667,375),(699,390),
       (700,390),(844,390),(896,414),(1024,768),(1366,768))
STATES=('closed','closed-expanded','open','open-expanded')


def record(url):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import sync_playwright
    errors,views=[],{}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=320,height=568),is_mobile=True,has_touch=True,
                           reduced_motion='no-preference')
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(7000)
        p.goto(url.rstrip('/')+'/?world=marrakesh',wait_until='domcontentloaded')
        def press(key):
            p.locator('#'+key).tap()

        def resize(w,h):
            p.set_viewport_size(dict(width=w,height=h))
            p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')

        press('arda-intro-skip')
        p.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.eyeDrop=p.exploreEyeDrop??0;window.arena ='))
        press('inspect-lobby')
        p.wait_for_function("window.arena?.world==='marrakesh'&&!visit.zoom")
        origin=p.evaluate('visit')
        revision=p.evaluate('arena.mapRevision')
        geometry=p.evaluate(wide.VERTICES)
        p.evaluate(wide.TRACE)
        for label in TRAIL+('Notched',):
            assert p.locator('#inspect-story').inner_text()==label
            press('inspect-story')
        p.wait_for_function('visit.zoom&&visit.x===8.233')
        press('inspect-magnify')
        p.wait_for_function('!visit.zoom')
        for state in STATES:
            if state=='open':
                press('journal-toggle')
                p.locator('#journal-filter').select_option('all')
            if state.endswith('expanded'):
                press('inspect-expand')
            for w,h in VIEWS:
                resize(w,h)
                frame=p.evaluate(wide.SAMPLE)
                frame['viewport']=[w,h]
                frame['journal']=p.locator('#field-journal').is_visible()
                frame['projection']=wide.project(geometry,frame)
                views[f'{state}-{w}']=frame
            resize(320,568)
            if state.endswith('expanded'):
                press('inspect-expand')
            print(state,len(views),flush=True)
        resize(320,568)
        start=p.evaluate(wide.SAMPLE)
        point=p.locator('button[data-key=ArrowRight]').bounding_box()
        session=p.context.new_cdp_session(p)
        session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[
            dict(x=point['x']+point['width']/2,y=point['y']+point['height']/2)]))
        try:
            p.wait_for_function('Math.abs(visit.yaw-Math.PI)>.025')
            turn=p.evaluate(wide.SAMPLE)
        finally:
            session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        press('journal-toggle')
        press('inspect-frontline')
        p.wait_for_function('o=>Object.keys(o).every(k=>o[k]===visit[k])',arg=origin)
        restored=p.evaluate('visit')
        p.close()
    return dict(revision=revision,origin=origin,restored=restored,geometry=geometry,frames=views,
                start=start,turn=turn,errors=errors)


def compare(turns):
    a,b=[turns[key]for key in ('before','after')]
    assert a['revision']==b['revision'] and a['geometry']==b['geometry']
    assert a['origin']==b['origin']
    views={}
    for row in (a,b):
        assert row['restored']==row['origin'] and not row['errors']
        assert abs(row['turn']['camera']['yaw']-pi)>.025 and not row['turn']['eyeDrop']
        assert len(row['frames'])==len(VIEWS)*len(STATES)
    assert a['start']['eyeDrop']==0 and b['start']['eyeDrop']==.055
    for state in STATES:
        for w,h in VIEWS:
            key=f'{state}-{w}'
            old,new=[r['frames'][key] for r in (a,b)]
            assert old['camera']==new['camera']==b['start']['camera']
            for v in (old,new):
                assert v['viewport']==[w,h]
                assert v['expanded']==state.endswith('expanded')
                assert v['journal']==(state=='open')
                assert v['projection']==wide.project(a['geometry'],v)
            assert new['projection']['bottomPx']>0 and not new['projection']['below']
            assert not new['overflow'] and new['edge']>=0
            if state not in ('closed','open') or not 470<=w<700:
                assert old['size']==new['size'] and old['buttons']==new['buttons']
            if w<h and state!='open':
                assert old==new
            views[key]=dict(size=[old['size'],new['size']],overflow=[old['overflow'],new['overflow']],
                            margin=[old['projection']['bottomPx'],new['projection']['bottomPx']],
                            eyeDrop=new['eyeDrop'],changed=old!=new)
    return dict(pairs=len(views),cropped=sum(row['margin'][0]<0 for row in views.values()),
                overflowFixed=sum(x['overflow'][0]>0==x['overflow'][1] for x in views.values()),
                overflowRemains=[name for name,x in views.items() if x['overflow'][1]],
                views=views)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=('before','after'))
    ap.add_argument('--folder',type=Path,default=SCRATCH)
    ap.add_argument('--url')
    args=ap.parse_args()
    url=args.url or ('http://127.0.0.1:7296' if args.stage=='after' else 'http://127.0.0.1:5081')
    args.folder.mkdir(exist_ok=True,parents=True)
    write(args.folder/(args.stage+'-orient.json'),record(url))
