"""Measure the full Glaze Circuit controls, journal and bowl on each public route."""

from math import cos, sin

from seedrise_story import FIT, GOLD, SHARD, MODES, TourPage, digest, write
from seedrise_story_fit import SIZES

# The two Canvas trays own different renderer instances. Observe the draw
# on their shared prototype so a switch cannot leave a previous lens behind.
TRACE="""()=>{
    const proto=Object.getPrototypeOf(host.depot||host.software),original=proto.draw;
    proto.draw=function(ctx,camera,players,yaw,now,focal,eye,...args){
        if(this===host.depot||this===host.software)
            window.ray={focal,eye,yaw,x:camera.x,y:camera.y,z:camera.z,backend:this===host.depot?'webgl':'canvas'};
        return original.call(this,ctx,camera,players,yaw,now,focal,eye,...args);
    };
}"""

DESKTOP=(*SIZES,(640,480),(800,600),(960,540),(1366,768))
TOUCH=((320,568),(360,640),(390,844),(568,320),(844,390))
PHOTO={
    (900,'closed',2,'shard'),(1120,'all',2,'repair'),(640,'closed',2,'repair'),
    (640,'all',2,'repair'),(320,'all',2,'repair'),(800,'walks',1,'repair'),
    (1120,'expanded',1,'repair'),(1120,'closed',1,'repair'),
    (900,'closed',2,'paint'),(1280,'closed',2,'stamp'),
}
STEPS=('start','shard','supplies','stamp','repair','grow','paint','pieces')
SINGLE=set(STEPS)-{'start','grow'}

# Locate the vessel profile by its six contiguous rings, then the soil ring.
# Use the original scene transform independently for the joined and planted states.
GEOMETRY="""()=>{
    const mesh=host.scene.meshes.find(m=>m.id==='frontline-salvage');
    const places=host.scene.instances.filter(i=>i.mesh===mesh.id), inst=places[0];
    const start=mesh.faces.findIndex(f=>f.material==='seedCobalt');
    const kinds=['seedCobalt','seedSlip','seedPorcelain','seedCobalt','seedPorcelain','timber'];
    if(places.length!==1||inst.rotationY!==0||start<0)throw Error('Unexpected tray instance');
    const vertices=[];
    for(let n=0;n<6;n++){
        const band=mesh.faces.slice(start+16*n,start+16*n+16);
        if(band.some(f=>f.material!==kinds[n]||f.indices.length!==4))throw Error('Bowl profile changed');
        vertices.push(...band.map(f=>f.indices[0]));
        if(n===5) vertices.push(...band.map(f=>f.indices[1]));
    }
    if(new Set(vertices).size!==112)throw Error('Incomplete vessel');
    return vertices.map(i=>mesh.vertices[i].map((p,j)=>inst.position[j]+inst.scale[j]*p));
}"""

SAMPLE="""()=>{
    const get=id=>document.getElementById(id),box=e=>e.getBoundingClientRect();
    const panel=get('inspect-panel'),scene=get('inspect-view'),journal=get('field-journal');
    const c=box(scene), frame=[c.x,c.y,c.width,c.height];
    const inside=e=>{const b=box(e);return e.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2));};
    const buttons=[...panel.querySelectorAll('.inspect-toolbar button,#inspect-touch button,#inspect-pace,#inspect-expand,#inspect-grid')].filter(e=>e.offsetWidth);
    const bounds=box(panel);
    const test=e=>{
        if(!e.offsetWidth)return null;
        const b=box(e);
        return [b.width,b.height,Math.min(b.left-bounds.left,bounds.right-b.right,b.top-bounds.top,bounds.bottom-b.bottom),inside(e)];
    };
    return {camera:visit,ray:window.ray,frame,size:[scene.width,scene.height],stage:get('inspect-repair').dataset.stage,
        clue:test(get('inspect-arrival-text')),hint:test(get('inspect-hint')),
        overflow:[panel.scrollWidth-panel.clientWidth,panel.scrollHeight-panel.clientHeight],scroll:panel.scrollTop,
        off:buttons.filter(e=>!inside(e)).map(e=>e.id||e.dataset.key),
        clip:buttons.filter(e=>e.scrollWidth>e.clientWidth||e.scrollHeight>e.clientHeight).map(e=>e.id||e.dataset.key),
        choices:buttons.filter(e=>e.id==='inspect-story'||e.id==='inspect-story-other').map(e=>e.innerText),
        expanded:panel.classList.contains('expanded-view'),journal:journal.offsetWidth?get('journal-filter').value:null,
        filter:test(get('journal-filter')),journalHeight:journal.offsetHeight,
        entries:document.querySelectorAll('#journal-places li').length,
        overlay:['inspect-grid','inspect-expand'].map(get).filter(e=>e.offsetWidth).map(e=>{
            const r=box(e);return [r.left-c.left,r.top-c.top,r.right-c.left,r.bottom-c.top];
        })};
}"""


def project(row,vertices):
    camera,ray=row['camera'],row['ray']
    assert all(camera[k]==ray[k]for k in ('x','y','z','yaw'))
    width,height=row['size']
    assert ray['focal']==min(.77*width,1.25*height)*(2 if camera['zoom']else 1)
    s,c=sin(ray['yaw']),cos(ray['yaw'])
    fw,fh=row['frame'][2:]
    points=[]
    for x,y,z in vertices:
        dx,dz=x-ray['x'],z-ray['z']
        depth=dx*s+dz*c
        assert depth>0
        x=width/2+ray['focal']*(dx*c-dz*s)/depth
        y=height/2+ray['focal']*(ray['eye']-y)/depth
        points.append((x,y))
    def margin(points):
        return round(min(min(x,width-x,y,height-y)for x,y in points),3)
    left=min(x for x,y in points)*fw/width
    right=max(x for x,y in points)*fw/width
    top=min(y for x,y in points)*fh/height
    bottom=max(y for x,y in points)*fh/height
    overlap=any(x<right and x1>left and y<bottom and y1>top for x,y,x1,y1 in row['overlay'])
    return dict(profile=margin(points),rim=margin(points[64:96]),overlap=overlap)


def sizes(step,tab,touch):
    full=TOUCH if touch else DESKTOP
    if tab=='closed':
        return full
    if step in ('repair','grow'):
        if tab in ('expanded','all') or step=='repair' and tab in ('walks','landmarks'):
            return full
        if step=='repair':
            return ((320,568),) if touch else ((640,480),(1120,790))
    if step in SINGLE and tab=='all':
        return ((320,568),) if touch else ((640,480),(800,600),(900,700),(1120,790))
    return ()


def capture(browser,url,touch,mode,folder):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    from goldleaf_tour_check import STOPS
    home=(320,568) if touch else (1120,790)
    page=browser.new_page(viewport=dict(width=home[0],height=home[1]),is_mobile=touch,has_touch=touch,
                          reduced_motion='no-preference')
    page.set_default_timeout(12000)
    TourPage(page,mode,folder)
    rows,geometries,errors,photos={},{},[],{}
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')

    def press(key,label=None):
        target=page.locator('#'+key)
        if label:
            expect(target).to_have_text(label)
        target.tap() if touch else target.press('Enter')

    def resize(dims):
        if page.viewport_size!=dict(width=dims[0],height=dims[1]):
            page.set_viewport_size(dict(width=dims[0],height=dims[1]))
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')

    def sweep(step,zoom,tab):
        for dims in sizes(step,tab,touch):
            resize(dims)
            w,h=dims
            key=f'{w}x{h}-{tab}-{zoom}-{step}'
            row=page.evaluate(SAMPLE)
            assert row['camera']['zoom']==(zoom==2) and row['ray']['backend']==mode,key
            assert row['stage']==STOPS[step][4] and row['expanded']==(tab=='expanded')
            assert row['journal']==(None if tab in ('closed','expanded')else tab),key
            if step in geometries:
                row['projection']=project(row,geometries[step])
            if (w,tab,zoom,step)in PHOTO and (mode=='webgl' or step=='repair' and w in (1120,640)):
                file=folder/f'fit-{mode}-{w}-{tab}-{zoom}-{step}.jpg'
                page.screenshot(path=file,quality=94)
                photos[file.name]=digest(file)
            rows[key]=row

    press('arda-intro-skip')
    page.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.arena ='))
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='seoul' && !visit.zoom")
    revision=page.evaluate('arena.mapRevision')
    page.evaluate(TRACE)
    for index,(label,step) in enumerate(SHARD+FIT+[('Sow seeds','grow'),('Start again','start')]+GOLD[1:]):
        resize(home)
        press('inspect-story-other' if label=='Start again' or step=='paint' else 'inspect-story',label)
        expect(page.locator('#inspect-arrival-text')).to_contain_text(STOPS[step][0]+' · ')
        if index==6:
            continue
        if step in ('repair','grow'):
            geometries[step]=page.evaluate(GEOMETRY)
        for zoom in (2,1):
            sweep(step,zoom,'closed')
            tabs=[t for t in ('all','walks','landmarks','remaining','album','postcard') if sizes(step,t,touch)]
            if tabs:
                resize(home)
                press('journal-toggle')
                for tab in tabs:
                    page.locator('#journal-filter').select_option(tab)
                    sweep(step,zoom,tab)
                if sizes(step,'expanded',touch):
                    resize(home)
                    press('inspect-expand')
                    sweep(step,zoom,'expanded')
                    resize(home)
                    press('inspect-expand')
                resize(home)
                page.locator('#journal-filter').select_option('all')
                press('journal-toggle')
            resize(home)
            press('inspect-magnify')
        print(mode,home[0],step,len(rows),flush=True)
    resize(home)
    press('inspect-frontline')
    expect(page.locator('#inspect-story')).to_have_text('Mend the bowl')
    press('inspect-close')
    page.close()
    assert not errors and geometries['repair']==geometries['grow']
    return dict(mode=mode,touch=touch,revision=revision,errors=errors,rows=rows,photos=photos,vertices=geometries['repair'])


def record(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            for touch in (False,True):
                row=capture(browser,url,touch,mode,folder)
                write(folder/f'fit-{mode}-{320 if touch else 1120}.json',row)
