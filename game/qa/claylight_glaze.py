"""Validate Glaze lighting, presentation and resource ownership on both releases."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
import raincurl_glaze as replay
from quaymark_glaze import (CHECK, CLICK, HOLD, LOAD, OPEN, SETUP, SNAP, SOURCE, WATCH,
                            WORLD, frames, pixels, read, released, write)

HERE = SOURCE.parent / 'claylight/glaze'
MODES = ('webgl','canvas')
STAGES = ('before','after')
SOFT_LOAD = LOAD.replace('!view.depot?.gl || !view.scene','view.depot || !view.scene')
SOFT_FRAME = SNAP.replace('const gpu=view.depot,','const gpu=view.depot??{},').replace(
    'finally{view.depot=gpu}', 'finally{if(gpu.gl)view.depot=gpu}')
SOFT_CHECK = CHECK.replace('view.depot.tray!==view.tray','view.depot!=null')
FACES = [621,621,621,621,581,621]


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def data(path):
    return json.loads(path.read_bytes())


def digest(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def check_photo(page,key,config,joined):
    image = Image.open(BytesIO(b64decode(page.evaluate(SOFT_FRAME,config)))).convert('RGB')
    name = ('joined-' if joined else 'grown-') + key + '.webp'
    diff = pixels(image,read(SOURCE/'views'/name))
    check(diff['pixels']==0,(name,diff))
    return sha256(image.tobytes()).hexdigest()


# SoftwareWorld caches projected runs and the static image independently.
# Observe the CPU buffers without keeping them alive from JavaScript.
REMEMBER = """()=>{
    const s=view.software;
    if(!s || s.geometry!==view.tray(view.scene).data)throw Error('Wrong Canvas mesh');
    const transient=[s,s.surface,s.image,s.pixels.buffer,s.depth.buffer,s.staticDepth.buffer,s.staticPixels.buffer,s.rayScale.buffer];
    const mesh=s.mesh??s;
    const prepared=[mesh.runs,mesh.colors.buffer,mesh.orientations,mesh.faceMaterials];
    if(s.mesh && view.trayMeshes?.get(view.tray(view.scene))!==mesh)throw Error('stale software mesh');
    if(s.mesh)window.cpuRefs.push(new WeakRef(s.mesh),new WeakRef(view.trayMeshes));
    window.weak=transient.map(x=>new WeakRef(x));
    window.cpuRefs.push(...weak,...prepared.map(x=>new WeakRef(x)));
    const key=view.scene===ordinary?'grown':'joined';
    const previous=firstPrep[key];
    firstPrep[key]??=prepared.map(x=>new WeakRef(x));
    return {transient:transient.length,prepared:prepared.length,
            reused:previous ? prepared.map((x,i)=>previous[i].deref()===x) : null};
}"""


MASK = """async ()=>{
    // A separate bake reads a proxy over the recorded words. Count one
    // lookup per bit, reject skipped words or a read past the final word.
    const {trayInspection}=await import('/depot-renderer.js');
    const {bits,shade}=view.trayLighting;
    let reads=0;
    const words=new Proxy(bits,{get(target,key){
        if(typeof key==='string' && /^\\d+$/.test(key)){
            if(+key!==reads>>>5 || +key>=bits.length)throw Error('Incorrect bit index');
            reads++;
        }
        return target[key];
    }});
    const alternate=trayInspection(ordinary,view.world,{bits:words,shade});
    const trace=alternate(ordinary);
    const original=view.tray(ordinary);
    if(Math.ceil(reads/32)!==bits.length || !trace.data.every((v,i)=>Object.is(v,original.data[i])))
        throw Error('Incorrect illumination replay');
    return {reads,bytes:bits.byteLength,shade};
}"""


def software(browser,url):
    page=browser.new_page()
    page.set_default_timeout(16000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(SOFT_LOAD,WORLD)
    page.evaluate(SETUP,dict(mode='canvas',w=640,h=360))
    page.evaluate('()=>{window.host=view; window.planted=ordinary;window.cpuRefs=[]}')
    configs={k:v for k,v in frames() if v['mode']=='canvas'}
    # Canvas creates the atlas subscriptions on its first draw. Compare that
    # frame separately, then wait for the very same material URLs to decode.
    first=next(iter(configs.values()))
    cold=Image.open(BytesIO(b64decode(page.evaluate(SOFT_FRAME,first)))).convert('RGB')
    page.evaluate("""async ()=>{
        const urls=new Set([view.scene.surfaceAtlas?.url,
            ...Object.values(view.scene.materials).map(m=>m.surface?.tileUrl)].filter(Boolean));
        await Promise.all([...urls].map(async url=>{const img=new Image();img.src=url;await img.decode()}));
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    }""")
    hashes={}
    usage=[]
    checks=[]
    light=[]
    cleared=[]
    for visit in range(2):
        page.evaluate('()=>{window.firstPrep={};window.cpuRefs=[]}')
        for phase,joined in enumerate((False,True,False,True,False)):
            if phase:
                page.evaluate('bare=>exhibit(view,bare?ordinary.joinedTrayScene():ordinary)',joined)
                # A switch can keep preparation, never a drawing surface or a prior frame.
                released(page)
            for key,config in configs.items():
                value=check_photo(page,key,config,joined)
                label=f'{joined}/{key}'
                check(hashes.setdefault(label,value)==value,('stale image',visit,phase,key))
            usage.append(page.evaluate(REMEMBER))
            if not phase:
                checks.append(page.evaluate(SOFT_CHECK))
                light.append(page.evaluate(MASK))
                page.evaluate("""()=>{
                    const bits=view.trayLighting.bits;
                    if(window.oldMask && oldMask.deref()!==bits)throw Error('Mask was replaced on reopen');
                    window.oldMask=new WeakRef(bits);
                }""")
        check(page.evaluate(HOLD)==5,'Missing both meshes')
        cleared.append(page.evaluate("""()=>{
            weak.push(...cpuRefs);
            view.releaseTray();
            if(view.software || view.tray || view.ready || view.trayMeshes)throw Error('Unreleased visit');
            return weak.length;
        }"""))
        released(page)
        page.evaluate('async()=>{await view.setArena({...view.layout},true)}')
        check_photo(page,'canvas-grow-2-centre',configs['canvas-grow-2-centre'],False)
    invalidated=[]
    for reason in ('revision','world','combat'):
        page.evaluate(REMEMBER)
        check(page.evaluate(HOLD)==5,'Missing Canvas geometry')
        mask=page.evaluate("""async reason=>{
            const initial=view.layout;
            const old=view.trayLighting.bits;
            weak.push(new WeakRef(old.buffer),...cpuRefs);
            const next=reason==='world'?await (await fetch('/api/arena?world=montreal')).json()
                :reason==='revision'?{...initial,mapRevision:initial.mapRevision+'-probe'}:initial;
            await view.setArena(next,reason!=='combat');
            if(view.software || view.trayMeshes || (reason!=='revision' && (view.trayLighting || view.tray)))
                throw Error('Stale software after '+reason);
            if(view.trayLighting?.bits===old)throw Error('Retained mask');
            await view.setArena(initial,true);
            return old.byteLength;
        }""",reason)
        released(page)
        invalidated.append(reason)
        check_photo(page,'canvas-grow-2-centre',configs['canvas-grow-2-centre'],False)
    page.close()
    check(not errors,errors)
    check(light[0]==light[1],light)
    return dict(mask=light[0],firstCanvasSha256=sha256(cold.tobytes()).hexdigest(),revision=revision,checks=checks,maskBytes=mask,invalidated=invalidated,errors=errors,
                poseCount=len(usage)*len(configs)+5,uniquePoses=len(hashes),rgbSha256=digest(hashes),
                expiredReferencesPerVisit=cleared,discardedFrameObjectsPerSwitch=usage[0]['transient'],
                firstPreparationReused=[u['reused'] for u in usage])


# Check ownership of the live renderer, including uploaded storage. The surface
# is reusable across closes. Its planted-world buffers should stay bound once.
BUFFER = """()=>{
    const gpu=host.depot, gl=gpu.gl;
    const pair=[gpu.staticBuffer,gpu.normalBuffer];
    if(!window.handles){
        window.handles=pair;
        window.uploads=[];
        const upload=gl.bufferData.bind(gl);
        gl.bufferData=function(target,bytes,usage){
            if(target===gl.ARRAY_BUFFER && bytes.byteLength>1000000)
                uploads.push(bytes.byteLength);
            return upload(target,bytes,usage);
        };
    }
    const prior=gl.getParameter(gl.ARRAY_BUFFER_BINDING);
    const storage=pair.map((b,i)=>{
        if(!gl.isBuffer(b) || b!==handles[i])throw Error('Unexpected buffer allocation');
        gl.bindBuffer(gl.ARRAY_BUFFER,b);
        return gl.getBufferParameter(gl.ARRAY_BUFFER,gl.BUFFER_SIZE);
    });
    gl.bindBuffer(gl.ARRAY_BUFFER,prior);
    if(gl.getError()!==gl.NO_ERROR)throw Error('GL buffer query failed');
    return {storage,uploads:uploads.splice(0),textures:gpu.worldTiles.size};
}"""
FAILURE = """async ()=>{
    const {ArenaView}=await import('/arena.js');
    const initial=ArenaView.prototype.setArena;
    ArenaView.prototype.setArena=async function(...args){
        await initial.apply(this,args);
        if(this.canvas.id==='inspect-view' && window.forceFailure){
            const geometry=this.tray(this.scene);
            window.weak=[this.tray,geometry.data.buffer,geometry.normalData.buffer].map(v=>new WeakRef(v));
            window.failedLoad=true;
            throw Error('Simulated failure after primary tray load');
        }
    };
}"""


def controls(browser,url,mode):
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
    page.set_default_timeout(16000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(WATCH)
    page.evaluate(FAILURE)
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
    gpu=mode=='webgl'

    def press(button='inspect-story',label=None,draw=True):
        return page.evaluate(CLICK,[button,label,draw])

    def sample():
        return page.evaluate(BUFFER) if gpu else None

    visits=[]
    for index in range(4):
        opened=press('inspect-lobby')
        check(opened['active'] and opened['faces']==621 and opened['software']!=gpu,'Wrong start')
        initial=sample()
        page.evaluate('()=>{window.planted=host.scene}')
        receipt=page.evaluate("""()=>{
            const mask=host.trayLighting.bits;
            if(window.firstMask && firstMask.deref()!==mask)throw Error('Lost mask');
            window.firstMask=new WeakRef(mask);
            return {maskBytes:mask.byteLength,revision:host.layout.mapRevision};
        }""")
        for step,label in enumerate(replay.STEPS[:5]):
            check(press(label=label)['faces']==FACES[step],label)
        joined=sample()
        grown=None
        if index%2==0:
            check(press(label=replay.STEPS[-1])['faces']==621,'Wrong grown scene')
            grown=sample()
            check(press('inspect-frontline','Return to start')['pose']==opened['pose'],'Wrong return')
        check(page.evaluate(HOLD)==5,'Expected both CPU mesh pairs')
        page.evaluate("""()=>{
            if(host.trayMeshes)weak.push(new WeakRef(host.trayMeshes));
            if(host.software)weak.push(new WeakRef(host.software));
        }""")
        press('inspect-close',draw=False)
        check(page.evaluate('!host.depot?.tray && !host.software && !host.trayMeshes && !host.tray && !host.ready'),
              'Retained tray')
        closed=sample()
        released(page)
        visits.append(dict(initial=initial,joined=joined,grown=grown,closed=closed,**receipt))
    page.evaluate('window.forceFailure=true')
    page.locator('#inspect-lobby').press('Enter')
    page.wait_for_function('window.failedLoad && !host.tray && !host.depot?.tray && !host.ready')
    released(page)
    page.locator('#inspect-close').press('Enter')
    page.evaluate('window.forceFailure=false')
    reopened=press('inspect-lobby')
    check(reopened['pose']==opened['pose'] and reopened['faces']==621 and reopened['active'],'Failed recovery')
    old_invalid=False
    if gpu:
        page.evaluate("""()=>{
            const gl=host.depot.gl;
            window.loss=gl.getExtension('WEBGL_lose_context');
            if(!loss)throw Error('No context extension');
            host.depot.surface.addEventListener('webglcontextlost',()=>window.lost=true);
            host.depot.surface.addEventListener('webglcontextrestored',()=>window.back=true);
            loss.loseContext();
        }""")
        page.wait_for_function('window.lost && host.depot.gl.isContextLost()')
        page.evaluate('()=>loss.restoreContext()')
        page.wait_for_function('window.back && !host.depot.gl.isContextLost()')
        old_invalid=page.evaluate("""()=>{
            const d=host.depot,gl=d.gl;
            const valid=handles.every(b=>!gl.isBuffer(b)) && gl.isBuffer(d.staticBuffer) && gl.isBuffer(d.normalBuffer);
            window.handles=null;
            return valid;
        }""")
        check(old_invalid,'Previous context buffer survived restoration')
        check(sample()['storage']==visits[0]['initial']['storage'],'Restored geometry size')
    check(page.evaluate(HOLD)==5,'Missing restored geometry')
    press('inspect-close',draw=False)
    released(page)
    page.close()
    check(not errors,errors)
    return dict(visits=visits,recovery=True,oldHandlesInvalid=old_invalid if gpu else None,errors=errors)


def verify(report):
    old,new = report['before'],report['after']
    signed = data(SOURCE.parent/'raincurl/glaze/checks.json')
    check(report['geometry']==signed['checks'],'Released geometry differs')
    check(report['poseFilesSha256']==digest(signed['photos']),'Wrong reference poses')
    for key,expected in signed['photos'].items():
        phase,pose=key.split('-',1)
        state='joined' if phase in ('joined','repeat','lost','restored') else 'grown'
        path=SOURCE/'views'/f'{state}-{pose}.webp'
        check(sha256(path.read_bytes()).hexdigest()==expected,path)
    canvas={}
    for key,config in frames():
        if config['mode']=='canvas':
            for joined,state in ((True,'joined'),(False,'grown')):
                image=read(SOURCE/'views'/f'{state}-{key}.webp')
                canvas[f'{joined}/{key}']=sha256(image.tobytes()).hexdigest()
    check(report['canvasRgbSha256']==digest(canvas),'Canvas reference images changed')
    check(old['revision']!=new['revision'],'Both tests used one revision')
    check([old['lighting']['bytes'],new['lighting']['bytes']]==[12248,8136],'Lighting size changed')
    check([old['lighting']['reads'],new['lighting']['reads']]==[97980,65066],'Sample count changed')
    check(old['lighting']['shade']==new['lighting']['shade'],'Shared shade changed')
    for i,edition in enumerate((old,new)):
        check(edition['expiredPerVisit']==([75,75] if i else [65,65]),'Reference coverage changed')
        check(edition['canvasReturnsUsingSamePreparation']==6*i,'Unexpected cache reuse')
        check(edition['cleared']==['revision','world','combat'],'Incomplete invalidation')
        check(edition['gpu']['reopensWithoutUploads']==4 and edition['gpu']['invalidAfterLoss'],
              'WebGL handles or uploads changed')
        check(edition['gpu']['textureCount']==12 and edition['gpu']['switchPairs']==4,
              'Unexpected GPU resources')
        check(edition['publicCloses']=={'webgl':5,'canvas':5},'Missing closures')
    check(report['canvasWarmChecks']==125 and report['poseFileChecks']==152,'Incomplete coverage')


def summarise(scratch):
    report={}
    for stage in STAGES:
        replayed=data(scratch/(stage+'.json'))
        soft=data(scratch/(stage+'-software.json'))
        control={mode:data(scratch/(stage+'-'+mode+'.json')) for mode in MODES}
        check(not replayed['errors'] and not soft['errors'],'Browser errors')
        checks=replayed['checks']
        check(soft['checks']==[checks,checks],'Canvas and WebGL geometry differ')
        check(soft['invalidated']==replayed['cleared'],'Incomplete invalidation')
        revision=replayed['revision']
        check(soft['revision']==revision,'Wrong Canvas revision')
        for mode,test in control.items():
            check(test['recovery'] and not test['errors'] and len(test['visits'])==4,mode)
            for visit in test['visits']:
                check(visit['revision']==revision and visit['maskBytes']==soft['mask']['bytes'],visit)
        recipes=soft['firstPreparationReused']
        check(len(recipes)==10 and [i for i,x in enumerate(recipes) if x is None]==[0,1,5,6],
              'Missing first use of a tray state')
        returns=[x for x in recipes if x is not None]
        check(all(x==[stage=='after']*4 for x in returns),'Preparation lifetime changed')
        resources=replayed['resources']
        check(len(resources)==5 and all(r['maskBytes']==soft['mask']['bytes'] for r in resources),
              'Wrong replay mask')
        check(all(r['tiles']==12 and not any(r['counts'].values()) for r in resources[:4]),
              'Reloaded textures or geometry on reopen')
        # Use exact byte lengths of the two original meshes. Upload sizes are
        # only sampled after initial binding, independent of asynchronous atlas loading.
        initial,joined=[[r['vertices']*32,r['vertices']*12] for r in checks]
        for index,visit in enumerate(control['webgl']['visits']):
            for phase,expected in [('initial',initial),('joined',joined),('closed',initial)]:
                check(visit[phase]['storage']==expected,('GPU storage',index,phase))
            check(not visit['initial']['uploads'] and visit['joined']['uploads']==joined,
                  'Reopen or joined upload mismatch')
            restored=visit['closed'] if index%2 else visit['grown']
            check(restored['storage']==restored['uploads']==initial,'Ordinary geometry missing on return')
            if not index%2:
                check(not visit['closed']['uploads'],'Duplicated ordinary upload on close')
        common=dict(geometry=checks,poseFilesSha256=digest(replayed['photos']),poseFileChecks=len(replayed['photos']),
                    canvasFirstFrameSha256=soft['firstCanvasSha256'],canvasWarmChecks=soft['poseCount'],
                    canvasRgbSha256=soft['rgbSha256'],canvasDistinctPoses=soft['uniquePoses'],
                    transientObjectsPerSwitch=soft['discardedFrameObjectsPerSwitch'])
        for field,value in common.items():
            check(report.setdefault(field,value)==value,('Different builds',field))
        report[stage]=dict(revision=revision,lighting=soft['mask'],cleared=soft['invalidated'],
                           canvasReturnsUsingSamePreparation=sum(all(row) for row in returns),
                           expiredPerVisit=soft['expiredReferencesPerVisit'],
                           gpu=dict(initialBindingBytes=initial,joinedBindingBytes=joined,switchPairs=4,
                                    invalidAfterLoss=control['webgl']['oldHandlesInvalid'],
                                    reopensWithoutUploads=4,textureCount=resources[0]['tiles']),
                           publicCloses={m:len(v['visits'])+1 for m,v in control.items()})
    verify(report)
    return report


def capture(url,scratch,stage):
    scratch.mkdir(parents=True,exist_ok=True)
    write(scratch/(stage+'.json'),replay.compare(url))
    with sync_playwright() as pw:
        for mode in MODES:
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                write(scratch/(stage+'-'+mode+'.json'),controls(browser,url,mode))
                if mode=='canvas':
                    write(scratch/(stage+'-software.json'),software(browser,url))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('before','after','compare','verify'))
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/claylight-glaze'))
    parser.add_argument('--url')
    args=parser.parse_args()
    if args.action in STAGES:
        if not args.url:
            parser.error('Provide the local publication URL with --url.')
        capture(args.url,args.scratch,args.action)
        return
    expected=data(HERE/'checks.json')
    if args.action=='compare':
        result=summarise(args.scratch)
        write(args.scratch/'checks.json',result)
        check(expected==result,'New report differs. Review the measured fields.')
    verify(expected)
    print('Glaze geometry, shadows, views and resource checks passed.')


if __name__=='__main__':
    main()
