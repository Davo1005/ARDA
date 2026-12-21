"""Rotate the Glaze journey to short touch screens at each decision."""
from kilnrest_story_fit import SAMPLE, TRACE, GEOMETRY, project
from seedrise_story import SHARD, FIT, GOLD, digest, write

WIDTHS=(400,420,470,568,699)
STEPS=SHARD+FIT+[('Sow seeds','grow'),('Before','before'),('Start again','reset')]+GOLD[1:]
CHECK="""()=>{
 const el=id=>document.getElementById(id);
 const controls=['.inspect-toolbar button','#journal-filter','#inspect-expand','#inspect-pace','#inspect-touch button'];
 const active=[...el('inspect-panel').querySelectorAll(controls.join(','))].filter(e=>e.offsetWidth);
 return {minTouch:Math.min(...active.map(e=>Math.min(e.offsetHeight,e.offsetWidth))),
         controls:active.length,
         clearance:Math.min(...[...active,el('inspect-view'),el('inspect-hint')].map(e=>{
           const b=e.getBoundingClientRect();
           return Math.min(b.left,b.top+44,innerWidth-b.right,innerHeight-b.bottom+23);
         }))};
}"""


def record(url,folder):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import sync_playwright,expect
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=320,height=568),is_mobile=True,has_touch=True,reduced_motion='reduce')
        p.set_default_timeout(12000)
        p.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
        errors,rows,photos=[],{},{}
        p.on('pageerror',lambda e:errors.append(str(e)))
        def press(k):
            p.locator('#'+k).tap()
        press('arda-intro-skip')
        p.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.arena ='))
        press('inspect-lobby')
        p.wait_for_function("window.arena?.world==='seoul'&&!visit.zoom")
        p.evaluate(TRACE)
        c=p.context.new_cdp_session(p)
        def inset(n):
            c.send('Emulation.setSafeAreaInsetsOverride',{'insets':dict(left=44*n,right=44*n,top=0,bottom=21*n)})
        for label,step in STEPS:
            control='inspect-story-other' if step in ('paint','reset') else 'inspect-story'
            expect(p.locator('#'+control)).to_have_text(label)
            press(control)
            for zoom in ((2,1)if step in ('repair','grow')else (2,)):
                if zoom==1:
                    press('inspect-magnify')
                for tab in ('closed','all'):
                    if tab=='all':
                        press('journal-toggle')
                    for n in (0,1):
                        inset(n)
                        for w in WIDTHS:
                            p.set_viewport_size(dict(width=w,height=320))
                            p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                            key=f'{w}-{n}-{tab}-{zoom}-{step}'
                            row=p.evaluate(SAMPLE)
                            row.update(p.evaluate(CHECK))
                            assert row['camera']['zoom']==(zoom==2)
                            if step in ('repair','grow'):
                                vertices=p.evaluate(GEOMETRY)
                                row['projection']=project(row,vertices)
                            if zoom==2 and ((w==568 and n==0 and step in ('repair','grow')) or
                                            (w in (400,420) and n and step=='repair')):
                                path=folder/f'rotate-{key}.jpg'
                                p.screenshot(path=path,quality=94)
                                photos[path.name]=digest(path)
                            rows[key]=row
                    inset(0)
                    p.set_viewport_size(dict(width=320,height=568))
                    if tab=='all':
                        press('journal-toggle')
                if zoom==1:
                    press('inspect-magnify')
            print(step,len(rows),flush=True)
        revision=p.evaluate('arena.mapRevision')
        p.close()
        assert not errors
        write(folder/'rotate.json',dict(rows=rows,photos=photos,revision=revision,errors=errors))
