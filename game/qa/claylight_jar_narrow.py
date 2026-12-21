"""Rotate the jar to a narrow landscape screen with and without simulated cutouts."""
import waystitch_jar as wide
from seedrise_jar import FILTERS
from presswell_jar import digest, write, TRAIL

INSETS=((0,0,0,0),(44,44,0,21))
WIDTHS=(400,421,450,469,470,568)
TABS=(*FILTERS,'expanded','closed')
PHOTOS=('match-1-0-400-all','match-1-1-400-all','match-2-1-400-all','original-1-0-421-landmarks',
        'original-2-1-421-walks','original-2-1-469-closed','original-1-1-568-expanded')

LAYOUT="""([l,r,t,b])=>{
    const get=id=>document.getElementById(id);
    const panel=get('inspect-panel'), journal=get('field-journal');
    const visible=e=>e.offsetWidth>0;
    const safe=({left,top,right,bottom})=>Math.min(left-l,innerWidth-r-right,top-t,innerHeight-b-bottom);
    const ui=panel.querySelectorAll('.inspect-toolbar button,#inspect-pace,#inspect-touch button,#inspect-grid,#inspect-expand,#journal-filter');
    const buttons=Object.fromEntries([...ui].filter(visible).map(e=>{
        const box=e.getBoundingClientRect();
        const hit=e.contains(document.elementFromPoint(box.left+box.width/2,box.top+box.height/2));
        return [e.id||e.dataset.key,[box.width,box.height,safe(box),e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight,hit]];
    }));
    const parts=['inspect-view','inspect-touch','inspect-hint','field-journal','inspect-arrival-text'].map(get).filter(visible);
    const inset=Math.min(...parts.map(e=>safe(e.getBoundingClientRect())));
    const canvas=get('inspect-view').getBoundingClientRect();
    const expand=get('inspect-expand').getBoundingClientRect();
    const labels=[...journal.querySelectorAll('#journal-places button')];
    return {buttons,inset,canvas:[canvas.width,canvas.height],expandLeft:expand.left-canvas.left,
        overflow:[panel.scrollWidth-panel.clientWidth,panel.scrollHeight-panel.clientHeight],
        horizontal:journal.scrollWidth-journal.clientWidth,
        labels:Math.max(0,...labels.map(e=>e.scrollWidth-e.clientWidth)),
        entries:journal.querySelectorAll('#journal-places li').length,
        filter:get('journal-filter').value};
}"""


def cases(widths=WIDTHS):
    for route in ('match','original'):
        for zoom in (1,2):
            for n in range(len(INSETS)):
                for width in widths:
                    for tab in TABS:
                        yield f'{route}-{zoom}-{n}-{width}-{tab}',route,zoom,n,width,tab


def capture(browser,url,folder,tag,widths=WIDTHS):
    from goldrim_compact import begin
    page,geometry=begin(browser,url)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    cdp=page.context.new_cdp_session(page)
    rows={}
    current=None
    def inset(n):
        cdp.send('Emulation.setSafeAreaInsetsOverride',{'insets':dict(zip(('left','right','top','bottom'),INSETS[n]))})

    def press(name):
        page.locator('#'+name).tap()

    def click(name):
        # Reach the same state even when the old layout pushes a button off screen.
        page.locator('#'+name).evaluate('e=>e.click()')

    for key,route,zoom,n,width,tab in cases(widths):
        if (route,zoom)!=current:
            inset(0)
            page.set_viewport_size(dict(width=320,height=568))
            if route=='original' and zoom==1:
                press('journal-toggle')
                press('inspect-frontline')
                for _ in TRAIL:
                    press('inspect-story')
                press('inspect-story')
                page.wait_for_function('visit.x===8.233&&visit.z===-16.7&&visit.zoom')
                press('journal-toggle')
                press('inspect-magnify')
            elif zoom==2:
                press('inspect-magnify')
            current=route,zoom
        if tab==TABS[0]:
            inset(n)
            page.set_viewport_size(dict(width=width,height=320))
        if tab in FILTERS:
            page.locator('#journal-filter').select_option(tab)
        else:
            click('inspect-expand' if tab=='expanded' else 'journal-toggle')
        page.evaluate("""()=>{
            for(const id of ['inspect-panel','field-journal']) document.getElementById(id).scrollTop=0;
            return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
        }""")
        sample=page.evaluate(wide.SAMPLE)
        assert sample['camera']['zoom']==(zoom==2)
        assert sample['expanded']==(tab=='expanded') and sample['ray']['backend']=='webgl'
        row=page.evaluate(LAYOUT,INSETS[n])
        row.update({k:sample[k]for k in ('camera','size','eyeDrop','ray')})
        row['projection']=wide.project(geometry,row)
        if key in PHOTOS:
            file=folder/f'{tag}-{key}.jpg'
            page.screenshot(path=file,quality=94)
            row['photo']=digest(file)
        rows[key]=row
        if tab=='expanded':
            click('inspect-expand')
        elif tab=='closed':
            click('journal-toggle')
    page.close()
    assert not errors,errors
    result=dict(rows=rows,geometry=geometry)
    write(folder/f'{tag}-narrow.json',result)
    print(tag,len(rows),'landscape views',flush=True)
    return result


def record(url,folder,tag):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        capture(browser,url,folder,tag)


def compare(before,after,widths=WIDTHS):
    geometry=before['geometry']
    assert geometry==after['geometry'] and len(geometry)==98
    old,new=before['rows'],after['rows']
    keys=[case[0] for case in cases(widths)]
    assert list(new)==keys
    recovered=missed=small=controls=0
    bottom=right=float('inf')
    for key,_,zoom,_,width,tab in cases(widths):
        a,b=old[key],new[key]
        assert a['camera']==b['camera'] and b['camera']['zoom']==(zoom==2)
        assert a['entries']==b['entries'] and a['filter']==b['filter']
        assert b['filter']==(tab if tab in FILTERS else 'all')
        assert a['buttons'].keys()==b['buttons'].keys()
        assert not max(b['overflow']) and b['inset']>=0
        assert b['canvas'][1]>=64 and not b['horizontal'] and not b['labels']
        assert b['projection']==wide.project(geometry,b) and b['projection']['below']==0
        assert b['projection']['bottomPx']>=1
        bottom=min(bottom,b['projection']['bottomPx'])
        # Convert the furthest horizontal inlay point from the backing buffer
        # to the CSS canvas, conservatively checking both sides of centre.
        ray=b['ray']
        radius=max(abs(ray['focal']*(x-ray['x'])/(ray['z']-z)) for x,y,z in geometry)
        edge=(.5+radius/b['size'][0])*b['canvas'][0]
        assert edge<b['expandLeft'],key
        right=min(right,b['expandLeft']-edge)
        for name,(w,h,safe,dx,dy,hit) in b['buttons'].items():
            assert min(w,h)>=44 and safe>=0 and max(dx,dy)<=0 and hit,(key,name)
            was=a['buttons'][name]
            controls+=1
            missed+=int(not was[-1])
            small+=int(min(was[:2])<44)
        if width<470 and tab!='expanded':
            assert a['overflow'][1]>0
            recovered+=1
        else:
            for prop in ('canvas','projection','size','eyeDrop','ray','overflow','inset'):
                assert a[prop]==b[prop],(key,prop)
            for button,values in a['buttons'].items():
                if tab!='expanded' or button!='inspect-postcard':
                    assert values==b['buttons'][button],(key,button)
    return dict(pairs=len(keys),recovered=recovered,controls=controls,missedBefore=missed,
                undersizedBefore=small,minBottom=bottom,minExpandGap=round(right,3))
