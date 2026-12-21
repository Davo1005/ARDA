"""Check the tray geometry, lifetime and transitions in a real inspection."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from seedrise_views import WORLD, OPEN, LOAD_800, ROOT as SOURCE, frames, SNAP, pixels, read, cameras
from seedrise_timing import SETUP, LOOP, MODES, plan, summarize, stats

ROOT=SOURCE.parent/'quaymark/glaze'
LOAD=LOAD_800.replace('setArena(arena)','setArena(arena,true)')
CHECK="""async () => {
    const {worldTriangles}=await import('/depot-renderer.js');
    const ordinary=view.scene, joined=ordinary.joinedTrayScene();
    const hex=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
                                     x=>x.toString(16).padStart(2,'0')).join('');
    if(!view.tray || view.depot.tray!==view.tray)throw Error('Missing visit cache');
    const checks=[];
    for(const scene of [ordinary,joined]){
        const prepared=view.tray(scene);
        if(prepared!==view.tray(scene))throw Error('geometry not reused');
        const original=worldTriangles(scene,view.world);
        const check={bytes:0,vertices:prepared.data.length/8,batches:prepared.batches.length};
        for(const field of ['data','normalData']){
            check.bytes+=prepared[field].byteLength;
            check[field]=await hex(prepared[field]);
            if(check[field]!==await hex(original[field]))throw Error('Buffer mismatch '+field);
        }
        for(const field of ['batches','light','crewOutfit']){
            if(JSON.stringify(original[field])!==JSON.stringify(prepared[field]))throw Error('Mismatch '+field);
        }
        checks.push(check);
    }
    return checks;
}"""


def open_scene(browser,url):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    version=page.evaluate(LOAD,WORLD)
    return page,version


def color_checks(browser,url):
    page,version=open_scene(browser,url)
    checks=page.evaluate(CHECK)
    page.evaluate(SETUP,dict(mode='webgl',w=800,h=450))
    photos={}
    for phase in ('ordinary','joined','grown','repeat'):
        if phase!='ordinary':
            page.evaluate('bare=>exhibit(view,bare?ordinary.joinedTrayScene():ordinary)',phase!='grown')
        for key,config in frames():
            label='joined' if phase in ('joined','repeat') else 'grown'
            path=SOURCE/'views'/(label+'-'+key+'.webp')
            snap=Image.open(BytesIO(b64decode(page.evaluate(SNAP,config)))).convert('RGB')
            diff=pixels(snap,read(path))
            assert diff['pixels']==0,(key,phase,diff)
            photos[phase+'-'+key]=sha256(path.read_bytes()).hexdigest()
        print(phase,len(photos),flush=True)
    page.close()
    return dict(version=version,checks=checks,photos=photos)


def timings(urls):
    data={'versions':{},'modes':{}}
    with sync_playwright() as pw:
        for mode,(w,h) in MODES.items():
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                data['browser']=browser.version
                pages={}
                cold={}
                for tag,url in urls.items():
                    page=pages[tag]=browser.new_page()
                    page.goto(url.rstrip('/')+'/health')
                    page.evaluate(OPEN)
                    page.evaluate('window.startLoad=performance.now()')
                    load=LOAD.replace('!view.depot?.gl || ','') if mode=='canvas' else LOAD
                    revision=page.evaluate(load,WORLD)
                    assert data['versions'].setdefault(tag,revision)==revision
                    page.evaluate(SETUP,dict(mode=mode,w=w,h=h))
                    cold[tag]=page.evaluate("""async p=>{
                        view.render({...p,crouching:false,id:'start'},[],p.yaw,4500,false);
                        await new Promise(r=>requestAnimationFrame(r));
                        return {ms:+(performance.now()-startLoad).toFixed(2),cache:!!view.tray,canvas:!!view.software};
                    }""",cameras()['grow'])
                    assert cold[tag]['cache']==(tag=='after') and cold[tag]['canvas']==(mode=='canvas')
                rows=[]
                for case in plan():
                    row=case.copy()
                    for tag in case['order']:
                        page=pages[tag]
                        page.bring_to_front()
                        row[tag]=page.evaluate(LOOP,dict(pose=cameras()[case['side']],zoom=case['zoom'],
                                                        joined=case['side']=='repair',changed=True))
                    rows.append(row)
                summary=summarize(mode,rows)
                data['modes'][mode]=dict(rows=rows,summary=summary,cold=cold)
                print(mode,cold,summary,flush=True)
    return data


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2)+'\n').encode())


WATCH="""async ()=>{
    const {ArenaView}=await import('/arena.js');
    window.serial=0;
    const draw=ArenaView.prototype.render;
    ArenaView.prototype.render=function(...args){
        const result=draw.apply(this,args);
        if(this.canvas.id==='inspect-view'){
            window.host=this;
            window.serial++;
            window.faces=this.scene.meshes.find(m=>m.id==='frontline-salvage')?.faces.length;
            window.pose=[args[0].x,args[0].z,args[0].yaw];
        }
        return result;
    };
}"""
CLICK="""async ([id,label,expectDraw])=>{
    const control=document.getElementById(id);
    if(!control || !control.offsetWidth || control.disabled ||
       (label && control.innerText.trim()!==label))throw Error('No control '+id+' '+control?.innerText);
    const tick=()=>new Promise(r=>requestAnimationFrame(()=>r(performance.now())));
    const n=serial,start=await tick();
    control.click();
    const handler=performance.now()-start;
    let end=await tick();
    for(let i=0;expectDraw && serial===n && i<100;++i)end=await tick();
    if(expectDraw && serial===n)throw Error('Missing redraw');
    return {ms:+(end-start).toFixed(3),handler:+handler.toFixed(3),pose,faces,
            active:!!host.tray,software:!host.depot};
}"""
HOLD="""()=>{
    if(!host.tray)return 0;
    const objects=[host.tray];
    for(const scene of [planted,planted.joinedTrayScene()]){
        const geometry=host.tray(scene);
        objects.push(geometry.data.buffer,geometry.normalData.buffer);
    }
    window.weak=objects.map(x=>new WeakRef(x));
    return new Set(objects).size;
}"""


def released(page):
    client=page.context.new_cdp_session(page)
    try:
        for _ in range(3):
            client.send('HeapProfiler.collectGarbage')
            remaining=page.evaluate('weak.filter(ref=>ref.deref()).length')
            if not remaining:
                return True
    finally:
        client.detach()
    raise AssertionError(('retained',remaining))


def journey(browser,url,candidate):
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(WATCH)
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")

    def press(label=None,control='inspect-story',draw=True):
        return page.evaluate(CLICK,[control,label,draw])

    runs=[]
    for index in range(3):
        opened=press(control='inspect-lobby')
        assert opened['active']==candidate and opened['faces']==621
        page.evaluate('()=>{window.planted=host.scene}')
        route=[press(step) for step in ('Mend the bowl','Take shard','Find gold','Check stamp','Fit leaves')]
        assert [row['faces'] for row in route]==[621,621,621,621,581]
        if index!=1:
            grown=press('Sow seeds')
            assert grown['faces']==621
            route.append(grown)
            returned=press('Return to start','inspect-frontline')
            assert returned['pose']==opened['pose'] and returned['faces']==621
            if candidate:
                assert page.evaluate(HOLD)==5
        elif candidate:
            # Direct exit while joined. Both buffers are already in the cache.
            assert page.evaluate(HOLD)==5
        close=press(control='inspect-close',draw=False)
        assert not close['active']
        if candidate:
            assert page.evaluate('!host.depot?.tray && !host.software && !host.tray && !host.ready')
            assert released(page)
        runs.append(dict(open=opened,route=route,close=close,freed=candidate))
    if candidate:
        page.evaluate("""async ()=>{
            const {ArenaView}=await import('/arena.js');
            const original=ArenaView.prototype.setArena;
            ArenaView.prototype.setArena=async function(...args){
                await original.apply(this,args);
                if(this.canvas.id==='inspect-view'){
                    window.preFailure=!!this.tray;
                    throw Error('Inspection fault injected after setArena');
                }
            };
        }""")
        page.locator('#inspect-lobby').press('Enter')
        page.wait_for_function("window.preFailure && !host.tray && !host.depot?.tray && !host.ready")
        page.locator('#inspect-close').press('Enter')
    assert not errors,errors
    page.close()
    return dict(runs=runs,faultHandled=candidate,errors=errors)


def lifetime(urls):
    result={}
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            result[mode]={}
            for tag,url in urls.items():
                with pw.chromium.launch(channel='chrome',args=args) as browser:
                    row=journey(browser,url,tag=='after')
                    result[mode][tag]=row
                    print(mode,tag,[(r['open']['ms'],r['route'][4]['ms'],r['close']['ms']) for r in row['runs']],flush=True)
    return result


def context_cycle(browser,url):
    page,revision=open_scene(browser,url)
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.evaluate(SETUP,dict(mode='webgl',w=800,h=450))
    page.evaluate("""()=>{
        const d=view.depot;
        window.loss=d.gl.getExtension('WEBGL_lose_context');
        if(!loss)throw Error('No context loss support');
        d.surface.addEventListener('webglcontextlost',()=>window.lost=true);
        d.surface.addEventListener('webglcontextrestored',()=>window.restored=true);
        loss.loseContext();
    }""")
    page.wait_for_function('window.lost && view.depot.gl.isContextLost()')
    page.evaluate('()=>exhibit(view,ordinary.joinedTrayScene())')
    snapshots={}
    configs=dict(frames())

    def check(key,phase,command=SNAP):
        image=Image.open(BytesIO(b64decode(page.evaluate(command,configs[key])))).convert('RGB')
        path=SOURCE/'views'/(phase+'-'+key+'.webp')
        assert pixels(image,read(path))['pixels']==0
        snapshots[phase+'-'+key]=sha256(path.read_bytes()).hexdigest()

    # Leave the unavailable WebGL object installed to exercise real Canvas fallback.
    draw=SNAP.replace("if(mode==='canvas')view.depot=null;","").replace(
        '(view.depot&&gpu.gl.getError())','!gpu.gl.isContextLost()')
    check('canvas-repair-2-centre','joined',draw)
    page.evaluate('()=>loss.restoreContext()')
    page.wait_for_function('window.restored && !view.depot.gl.isContextLost()')
    check('webgl-repair-2-centre','joined')
    page.evaluate('()=>exhibit(view,ordinary)')
    check('webgl-grow-2-centre','grown')
    page.evaluate('()=>{window.host=view;window.planted=ordinary}')
    assert page.evaluate(HOLD)==5
    change=page.evaluate("""async ()=>{
        const active=view.layout;
        const other=await (await fetch('/api/arena?world=montreal')).json();
        await view.setArena(other,true);
        if(view.tray || view.depot?.tray || view.software || view.world!==other.world)throw Error('Stale tray');
        await view.setArena(active);
        if(view.tray || view.depot?.tray || view.scene!==ordinary)throw Error('Cache in combat');
        return [other.world,view.world];
    }""")
    assert released(page)
    assert not errors,errors
    page.close()
    return dict(version=revision,photos=snapshots,switch=change,released=True,errors=errors)


def comparisons(url):
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        checks=context_cycle(browser,url)
        print('Context recovery and world change passed',flush=True)
        checks['views']=color_checks(browser,url)
        return checks


def identical_inputs(first,final):
    from urllib.request import urlopen
    import concurrent.futures

    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,_=open_scene(browser,final)
        paths=set(page.evaluate("""()=>performance.getEntriesByType('resource')
            .map(e=>new URL(e.name)).filter(u=>u.origin===location.origin && !u.pathname.startsWith('/api/'))
            .map(u=>u.pathname).filter(p=>p!=='/favicon.ico')"""))
        page.close()
    paths.update(['/exhibit-switch.js','/client.js','/world-sunlight.js','/arena.js','/depot-renderer.js',
                  '/assets/worlds/seoul/seed-trays.js','/api/arena?world=seoul'])

    def compare(path):
        a,b=(urlopen(host.rstrip('/')+path,timeout=8).read() for host in (first,final))
        assert a==b,path
        return path,sha256(b).hexdigest()

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as worker:
        return dict(worker.map(compare,sorted(paths)))


def final_checks(first,final):
    repeat=comparisons(final)
    ready=json.loads((ROOT/'checks.json').read_bytes())
    assert repeat==ready
    proof=identical_inputs(first,final)
    print(len(proof),'identical inputs and scene recovered')
    return dict(inputs=proof,repeated=sha256((ROOT/'checks.json').read_bytes()).hexdigest())


def verify():
    timing=json.loads((ROOT/'timing.json').read_bytes())
    public=json.loads((ROOT/'open.json').read_bytes())
    images=json.loads((ROOT/'checks.json').read_bytes())
    final=json.loads((ROOT/'final.json').read_bytes())
    assert final['repeated']==sha256((ROOT/'checks.json').read_bytes()).hexdigest()
    web=ROOT.parents[3]/'work/full-game/PrismYard.Server/wwwroot'
    for name,digest in final['inputs'].items():
        if not name.startswith('/api/'):
            assert digest==sha256((web/name.lstrip('/')).read_bytes()).hexdigest(),name
    assert timing['versions']['before']==json.loads((SOURCE/'views/views.json').read_bytes())['versions']['after']
    assert timing['versions']['after']==images['version']==images['views']['version']
    assert timing['modes'].keys()==MODES.keys()
    for mode,run in timing['modes'].items():
        assert summarize(mode,run['rows'])==run['summary']
        for tag,load in run['cold'].items():
            assert load['ms']>0 and load['cache']==(tag=='after') and load['canvas']==(mode=='canvas')
        print(mode,run['summary']['before']['first']['median'],run['summary']['after']['first']['median'])
    assert public.keys()=={'webgl','canvas'}
    for mode,runs in public.items():
        for stage in ('before','after'):
            active=stage=='after'
            run=runs[stage]
            assert not run['errors'] and run['faultHandled']==active
            assert len(run['runs'])==3
            for i,r in enumerate(run['runs']):
                stages=[621]*4+[581]+([] if i==1 else [621])
                assert [s['faces'] for s in r['route']]==stages
                assert r['open']['active']==active and not r['close']['active'] and r['freed']==active
                assert all(s['active']==active and s['software']==(mode=='canvas') for s in r['route'])
                assert r['route'][4]['pose']==runs['before']['runs'][i]['route'][4]['pose']
    assert images['released'] and not images['errors'] and images['switch']==['montreal','seoul']
    assert [item['vertices'] for item in images['views']['checks']]==[181959,181839]
    assert [item['bytes'] for item in images['views']['checks']]==[8006196,8000916]
    assert len(images['photos'])==3 and len(images['views']['photos'])==144
    for key,digest in {**images['photos'],**images['views']['photos']}.items():
        phase,view=key.split('-',1)
        expected='joined' if phase in ('joined','repeat') else 'grown'
        path=SOURCE/'views'/(expected+'-'+view+'.webp')
        assert sha256(path.read_bytes()).hexdigest()==digest
    print('144 frames, recovery and six visit releases checked')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','verify'])
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7290')
    parser.add_argument('--final',default='http://127.0.0.1:7291')
    args=parser.parse_args()
    if args.action=='capture':
        urls=dict(before=args.before,after=args.after)
        ROOT.mkdir(parents=True,exist_ok=True)
        write(ROOT/'timing.json',timings(urls))
        write(ROOT/'open.json',lifetime(urls))
        write(ROOT/'checks.json',comparisons(args.after))
        write(ROOT/'final.json',final_checks(args.after,args.final))
    verify()
