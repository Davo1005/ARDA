"""Compare fresh and repeated Glaze Circuit visits including memory and renderer lifetime."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

from quaymark_glaze import (WATCH, CLICK, HOLD, released, open_scene,
                            SNAP, CHECK, SETUP, frames, pixels, read, SOURCE, write, stats)

ROOT=SOURCE.parent/'raincurl/glaze'
MODES=('webgl','canvas')
STAGES=('before','after')
STEPS=('Mend the bowl','Take shard','Find gold','Check stamp','Fit leaves','Sow seeds')
REPEATS=5

OBSERVE="""async ()=>{
    const {ArenaView}=await import('/arena.js');
    const set=ArenaView.prototype.setArena;
    window.fault=false;
    ArenaView.prototype.setArena=async function(...args){
        const start=performance.now();
        await set.apply(this,args);
        if(this.canvas.id==='inspect-view'){
            window.loadMs=+(performance.now()-start).toFixed(2);
            if(fault){
                window.beforeFault=!!this.tray;
                window.weak=[new WeakRef(this.tray)];
                throw Error('Injected after loading Glaze Circuit');
            }
        }
    };
    const draw=ArenaView.prototype.render;
    window.captureMotion=false;
    ArenaView.prototype.render=function(player,...args){
        const start=performance.now();
        const out=draw.call(this,player,...args);
        if(this.canvas.id==='inspect-view'){
            window.stance=[!!player.crouching,this.exploreMagnified];
            if(captureMotion)window.durations.push(+(performance.now()-start).toFixed(3));
        }
        return out;
    };
}"""


def measure(browser,url,after):
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(WATCH)
    page.evaluate(OBSERVE)
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")

    def press(label=None,control='inspect-story',draw=True):
        row=page.evaluate(CLICK,[control,label,draw])
        row['stance']=page.evaluate('stance')
        return row

    def close():
        end=press(control='inspect-close',draw=False)
        assert page.evaluate('!host.depot?.tray && !host.software && !host.tray && !host.ready')
        return end

    runs=[]
    for visit in range(REPEATS):
        opened=press(control='inspect-lobby')
        assert opened['active'] and opened['faces']==621
        meta=page.evaluate("""()=>{
            window.planted=host.scene;
            const bits=host.trayLighting?.bits;
            if(!window.firstMask&&bits)window.firstMask=new WeakRef(bits);
            return {bytes:bits?.byteLength??0,load:window.loadMs,
                    same:!!bits && firstMask.deref()===bits,revision:host.layout.mapRevision};
        }""")
        assert meta['same']==after and meta['bytes']==(12248 if after else 0)
        route=[press(label) for label in STEPS[:5]]
        assert [row['faces'] for row in route]==[621,621,621,621,581]
        if visit%2==0:
            route.append(press(STEPS[-1]))
            assert route[-1]['faces']==621
            returned=press('Return to start','inspect-frontline')
            assert returned['pose']==opened['pose'] and returned['stance']==opened['stance']
        assert page.evaluate(HOLD)==5
        end=close()
        assert not end['active'] and released(page)
        runs.append(dict(open=opened,route=route,close=end,meta=meta,freed=True))
    page.evaluate('window.fault=true')
    page.locator('#inspect-lobby').press('Enter')
    page.wait_for_function('window.beforeFault && !host.tray && !host.depot?.tray && !host.ready')
    assert released(page)
    page.locator('#inspect-close').press('Enter')
    page.evaluate('window.fault=false')
    reopened=press(control='inspect-lobby')
    assert reopened['pose']==runs[0]['open']['pose'] and reopened['faces']==621
    assert reopened['stance']==[False,False]
    page.locator('#inspect-view').focus()
    page.evaluate('()=>{window.captureMotion=true;window.durations=[]}')
    page.keyboard.down('Control')
    page.wait_for_function('stance[0]')
    page.keyboard.up('Control')
    page.wait_for_function('!stance[0]')
    page.keyboard.down('ArrowLeft')
    page.wait_for_function('pose[2]!==0')
    page.keyboard.up('ArrowLeft')
    page.keyboard.down('w')
    page.wait_for_function("pose[1]!==-23 && durations.length>=26")
    page.keyboard.up('w')
    page.evaluate('window.captureMotion=false')
    moved=page.evaluate('({durations,pose,stance})')
    assert moved['stance']==[False,False]
    close()
    assert not errors,errors
    page.close()
    return dict(runs=runs,failedOpenRecovered=True,walk=moved,errors=errors)


def summary(data):
    result={}
    for mode in MODES:
        result[mode]={}
        for stage in STAGES:
            cases=[r[stage] for r in data[mode]]
            cold=[c['runs'][0] for c in cases]
            repeats=[r for c in cases for r in c['runs'][1:]]
            result[mode][stage]=dict(cold=stats(r['open']['ms'] for r in cold),
                reopen=stats(r['open']['ms'] for r in repeats),
                setup=stats(r['meta']['load'] for r in repeats),
                repair=stats(r['route'][4]['ms'] for r in repeats),
                grow=stats(r['route'][5]['ms'] for r in repeats if len(r['route'])==6),
                close=stats(r['close']['ms'] for r in repeats),
                moving=stats(n for c in cases for n in c['walk']['durations']))
    return result


def timings(urls):
    rows={k:[] for k in MODES}
    with sync_playwright() as pw:
        for mode in MODES:
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            for order in (STAGES,STAGES[::-1]):
                pair={}
                for stage in order:
                    with pw.chromium.launch(channel='chrome',args=args) as browser:
                        version=browser.version
                        result=pair[stage]=measure(browser,urls[stage],stage=='after')
                        print(mode,stage,[r['open']['ms'] for r in result['runs']],flush=True)
                rows[mode].append(pair)
    return dict(browser=version,rows=rows,summary=summary(rows))


def cold_starts(urls):
    rows={mode:[] for mode in MODES}
    with sync_playwright() as pw:
        for mode in MODES:
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                for order in (STAGES,STAGES[::-1])*3:
                    pair={}
                    for tag in order:
                        page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
                        page.goto(urls[tag].rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
                        page.locator('#arda-intro-skip').press('Enter')
                        page.evaluate(WATCH)
                        page.evaluate(OBSERVE)
                        page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
                        opened=page.evaluate(CLICK,['inspect-lobby',None,True])
                        assert opened['active'] and opened['faces']==621
                        assert opened['software']==(mode=='canvas')
                        pair[tag]=dict(open=opened['ms'],setup=page.evaluate('loadMs'))
                        page.close()
                    rows[mode].append(pair)
                    print(mode,pair,flush=True)
    return rows


def travel(browser,url,folder):
    from world_scenic_check import observe
    from place_postcard_check import download
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    observe(page)
    page.evaluate(WATCH)
    page.evaluate(OBSERVE)

    def press(name):
        page.locator('#'+name).press('Enter')

    def open_visit():
        press('inspect-lobby')
        page.wait_for_function("window.host?.tray && host.world==='seoul' && faces===621 && !stance[1]")
        page.evaluate('()=>{window.planted=host.scene}')

    def save(name,faces):
        page.evaluate("""()=>{
            document.getElementById('inspect-story').addEventListener('click',()=>{
                window.clickFrame={pose,faces,stance};
                document.getElementById('inspect-postcard').click();
            },{once:true});
        }""")
        card=download(page,'seoul',name,folder/(name+'.png'),lambda:press('inspect-story'))
        instant=page.evaluate('clickFrame')
        assert instant['faces']==faces and instant['stance']==[True,True]
        return dict(frame=instant,card=card)

    folder.mkdir(parents=True,exist_ok=True)
    open_visit()
    press('inspect-close')
    open_visit()
    for label in STEPS[:4]:
        assert page.locator('#inspect-story').inner_text().strip()==label
        press('inspect-story')
    joined=save('Seed tray',581)
    assert page.evaluate(HOLD)==5
    page.evaluate('()=>weak.push(new WeakRef(host.trayLighting.bits.buffer))')
    press('journal-toggle')
    page.locator('#journal-filter').select_option('landmarks')
    button=page.locator('button[data-landmark]:enabled:not([data-landmark="seoul"])').first
    target=button.get_attribute('data-landmark')
    button.press('Enter')
    page.wait_for_function('world=>host.world===world && !host.tray && !host.trayLighting && serial>1',arg=target)
    assert released(page)
    press('journal-city-return')
    page.wait_for_function("host.world==='seoul' && host.tray && faces===581")
    assert page.evaluate('({pose,faces,stance})')==joined['frame']
    grown=save('Sprouting bowl',621)
    press('inspect-close')
    assert not errors,errors
    page.close()
    return dict(landmark=target,joined=joined,grown=grown,errors=errors,restored=True,freed=True)


def journeys(url,folder):
    result={}
    with sync_playwright() as pw:
        for mode in MODES:
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                result[mode]=travel(browser,url,folder/mode)
    return result


RESOURCES="""()=>{
    const d=view.depot,gl=d.gl;
    window.context=gl;
    window.mask=new WeakRef(view.trayLighting.bits);
    window.count={textures:0,deleted:0,uploads:0};
    const create=gl.createTexture.bind(gl),remove=gl.deleteTexture.bind(gl),buffer=gl.bufferData.bind(gl);
    gl.createTexture=(...args)=>{count.textures++;return create(...args)};
    gl.deleteTexture=(...args)=>{count.deleted++;return remove(...args)};
    gl.bufferData=(target,data,usage)=>{
        if(data.byteLength>1000000)count.uploads++;
        return buffer(target,data,usage);
    };
}"""
RESUME="""async ()=>{
    const gpu=view.depot, tiles=Array.from(gpu.worldTiles.values());
    const prior={...count};
    view.releaseTray();
    if(view.tray||view.software||gpu.tray||view.ready)throw Error('still active');
    await view.setArena({...view.layout},true);
    if(view.trayLighting.bits!==mask.deref() || gpu!==view.depot || gpu.gl!==context ||
       view.scene!==ordinary || !view.tray || view.tray!==gpu.tray)throw Error('lost state');
    if(tiles.some(t=>!context.isTexture(t)) || tiles.length!==gpu.worldTiles.size ||
       JSON.stringify(prior)!==JSON.stringify(count))throw Error('rebuilt GL resources');
    return {tiles:tiles.length,counts:{...count},maskBytes:view.trayLighting.bits.byteLength};
}"""


def resume_checks(browser,url):
    page,revision=open_scene(browser,url)
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.evaluate(SETUP,dict(mode='webgl',w=800,h=450))
    page.evaluate('()=>{window.host=view;window.planted=ordinary}')
    photos={}
    configs=dict(frames())

    def snap(phase,key,command=SNAP):
        name='joined' if phase in ('joined','repeat','lost','restored') else 'grown'
        file=SOURCE/'views'/(name+'-'+key+'.webp')
        image=Image.open(BytesIO(b64decode(page.evaluate(command,configs[key])))).convert('RGB')
        diff=pixels(image,read(file))
        assert not diff['pixels'],(phase,key,diff)
        photos[phase+'-'+key]=sha256(file.read_bytes()).hexdigest()

    snap('first','webgl-grow-2-centre')
    page.evaluate(RESOURCES)
    resources=[page.evaluate(RESUME) for _ in range(4)]
    assert min(row['tiles'] for row in resources)>0
    checks=page.evaluate(CHECK)
    for phase in ('ordinary','joined','grown','repeat'):
        if phase!='ordinary':
            page.evaluate('bare=>exhibit(view,bare?ordinary.joinedTrayScene():ordinary)',phase!='grown')
        for key in configs:
            snap(phase,key)
        print(phase,'matched',flush=True)

    # Lose the context during a reopened inspection. Exercise the fallback before restoring.
    page.evaluate("""()=>{
        window.loss=context.getExtension('WEBGL_lose_context');
        if(!loss)throw Error('Context extension absent');
        view.depot.surface.addEventListener('webglcontextlost',()=>window.lost=true);
        view.depot.surface.addEventListener('webglcontextrestored',()=>window.restored=true);
        loss.loseContext();
    }""")
    page.wait_for_function('window.lost && context.isContextLost()')
    fallback=SNAP.replace("if(mode==='canvas')view.depot=null;","").replace(
        '(view.depot&&gpu.gl.getError())','!gpu.gl.isContextLost()')
    snap('lost','canvas-repair-2-centre',fallback)
    page.evaluate('()=>loss.restoreContext()')
    page.wait_for_function('window.restored && !context.isContextLost()')
    snap('restored','webgl-repair-2-centre')
    page.evaluate('()=>exhibit(view,ordinary)')
    snap('recovered','webgl-grow-2-centre')
    resources.append(page.evaluate(RESUME))
    snap('reopened','webgl-grow-2-centre')

    # Invalidate the light record independently by revision, world and inspection mode.
    for cause in ('revision','world','combat'):
        assert page.evaluate(HOLD)==5
        page.evaluate("""async cause=>{
            weak.push(new WeakRef(view.trayLighting.bits.buffer));
            const original=view.layout;
            const changed={...original,mapRevision:original.mapRevision+'-probe'};
            const next=cause==='world' ? await (await fetch('/api/arena?world=montreal')).json()
                : cause==='revision'?changed:original;
            await view.setArena(next,cause!=='combat');
            if(cause==='revision'){
                if(!view.trayLighting || mask.deref()===view.trayLighting.bits)throw Error('Stale revision');
            }else if(view.trayLighting || view.tray || view.depot?.tray)throw Error('Stale tray');
            await view.setArena(original,true);
            window.mask=new WeakRef(view.trayLighting.bits);
        }""",cause)
        assert released(page)
        snap(cause,'webgl-grow-2-centre')

    assert not errors,errors
    page.close()
    return dict(revision=revision,resources=resources,checks=checks,photos=photos,
                cleared=['revision','world','combat'],errors=errors)


def compare(url):
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        return resume_checks(browser,url)


def canvas_startup(urls):
    # Isolate the synchronous first Canvas draw from the next callback.
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio','--disable-webgl']) as browser:
        for order in (STAGES[::-1],STAGES)*4:
            pair={}
            for stage in order:
                page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
                page.goto(urls[stage].rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
                page.locator('#arda-intro-skip').press('Enter')
                page.evaluate(WATCH)
                page.evaluate(OBSERVE)
                page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
                page.evaluate('()=>{window.captureMotion=true;window.durations=[]}')
                opened=page.evaluate(CLICK,['inspect-lobby',None,True])
                assert opened['active'] and opened['faces']==621 and opened['software']
                pair[stage]=dict(open=opened['ms'],draw=page.evaluate('durations[0]'))
                page.close()
            rows.append(pair)
            print(pair,flush=True)
    return rows


def repeat(urls):
    # Repeat the entire WebGL path with each build leading once.
    rows=[]
    with sync_playwright() as pw:
        for order in (STAGES[::-1],STAGES):
            pair={}
            for tag in order:
                with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                    pair[tag]=measure(browser,urls[tag],tag=='after')
                    print(tag,[r['route'][4]['ms'] for r in pair[tag]['runs']],flush=True)
            rows.append(pair)
    return rows


def verify():
    def receipt(name):
        return json.loads((ROOT/(name+'.json')).read_bytes())

    versions={'before':json.loads((ROOT.parent.parent/'quaymark/glaze/checks.json').read_bytes())['version'],
              'after':receipt('checks')['revision']}
    core=receipt('timings')
    rows=core['rows']
    assert summary(rows)==core['summary']
    rows['webgl'].extend(receipt('repeat'))
    combined=summary(rows)
    for mode in MODES:
        assert len(rows[mode])==(4 if mode=='webgl' else 2)
        for pair in rows[mode]:
            for stage in STAGES:
                run=pair[stage]
                assert run['failedOpenRecovered'] and not run['errors']
                assert run['walk']['stance']==[False,False] and len(run['walk']['durations'])>=26
                assert len(run['runs'])==REPEATS
                for i,record in enumerate(run['runs']):
                    assert record['open']['stance']==[False,False] and record['open']['active']
                    assert record['open']['pose']==[-3.5,-23,0] and record['open']['faces']==621
                    assert record['meta']['same']==(stage=='after')
                    assert record['meta']['revision']==versions[stage]
                    assert record['meta']['bytes']==(12248 if stage=='after' else 0)
                    assert record['freed'] and not record['close']['active']
                    assert [step['faces'] for step in record['route']]==[621]*4+[581]+([] if i%2 else [621])
                    for step,baseline in zip(record['route'],pair['before']['runs'][i]['route'],strict=True):
                        assert step['pose']==baseline['pose'] and step['stance']==baseline['stance']
                        assert step['active'] and step['software']==(mode=='canvas')
            assert pair['before']['walk']['pose']!=pair['before']['runs'][0]['open']['pose']
        print(mode,'reopen',*[combined[mode][k]['reopen']['median'] for k in STAGES])
        print(mode,'Fit leaves',*[combined[mode][k]['repair']['median'] for k in STAGES])
        cold=receipt('cold')[mode]
        assert len(cold)==6
        print(mode,'cold',*[stats(p[k]['open'] for p in cold)['median'] for k in STAGES])
        trip=receipt('travel')[mode]
        assert trip['freed'] and trip['restored'] and not trip['errors'] and trip['landmark']!='seoul'
        for name,step,faces in [('joined','repair',581),('grown','grow',621)]:
            click=trip[name]
            assert click['card']['exactFrame'] and click['frame']['faces']==faces
            path=SOURCE/'story'/f'after-{mode}-1120-{step}-2.png'
            assert sha256(path.read_bytes()).hexdigest()==click['card']['sha256']

    for group in ('canvas','isolated'):
        runs=receipt(group)
        assert len(runs)==8
        for field in ('open','draw'):
            print(group,field,*[stats(r[stage][field] for r in runs) for stage in STAGES])

    checks=receipt('checks')
    assert checks['checks']==json.loads((ROOT.parent.parent/'quaymark/glaze/checks.json').read_bytes())['views']['checks']
    assert not checks['errors'] and checks['cleared']==['revision','world','combat']
    assert len(checks['photos'])==152 and len(checks['resources'])==5
    for i,row in enumerate(checks['resources']):
        assert row['maskBytes']==12248 and row['tiles']>0
        if i<4:
            assert not any(row['counts'].values())
    for key,digest in checks['photos'].items():
        phase,name=key.split('-',1)
        expected='joined' if phase in ('joined','repeat','lost','restored') else 'grown'
        img=SOURCE/'views'/(expected+'-'+name+'.webp')
        assert sha256(img.read_bytes()).hexdigest()==digest
    print('152 matching frames, four matching cards, 60 visit releases, renderer and mask lifetimes checked')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','isolated','verify'])
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7292')
    parser.add_argument('--folder',type=Path,default=Path('.local-check/raincurl-glaze'))
    args=parser.parse_args()
    urls=dict(before=args.before,after=args.after)
    if args.action=='capture':
        ROOT.mkdir(parents=True,exist_ok=True)
        write(ROOT/'timings.json',timings(urls))
        write(ROOT/'cold.json',cold_starts(urls))
        write(ROOT/'repeat.json',repeat(urls))
        write(ROOT/'checks.json',compare(urls['after']))
        write(ROOT/'canvas.json',canvas_startup(urls))
        write(ROOT/'travel.json',journeys(urls['after'],args.folder))
    elif args.action=='isolated':
        write(ROOT/'isolated.json',canvas_startup(urls))
    else:
        verify()
