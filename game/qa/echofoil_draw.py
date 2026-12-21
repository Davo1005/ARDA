"""Measure static submissions after the actual material callbacks in a foreground page."""
from functools import partial
from pathlib import Path
from frontline_static_check import CHECK, OPEN, serve_reference, sync_playwright, write

WAIT='await new Promise(resolve=>setTimeout(resolve,120));'
assert CHECK.count(WAIT)==1
# Set the listener after the game's onload property, so a decoded image alone
# cannot signal readiness before world-surfaces.js finishes building mip levels.
IMAGES="""() => {
    const descriptor=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
    const images=new Map();
    Object.defineProperty(HTMLImageElement.prototype,'src',{...descriptor,set(url){
        const absolute=new URL(url,document.baseURI).href;
        const next=new Promise(resolve=>{
            this.addEventListener('load',()=>resolve(this.naturalWidth>0),{once:true});
            this.addEventListener('error',()=>resolve(false),{once:true});
        });
        if(!images.has(absolute))images.set(absolute,[]);
        images.get(absolute).push(next);
        descriptor.set.call(this,url);
    }});
    window.materialReady=async function(scene,key){
        const start=performance.now(), urls=new Set();
        if(key==='depot')urls.add('/assets/depot/surfaces.webp');
        for(const {surface:s} of Object.values(scene.materials)){
            if(!s)continue;
            if(s.tileUrl)urls.add(s.tileUrl);
            if(scene.surfaceAtlas?.url && Number.isInteger(s.cell) && s.cell>=0 && s.cell<4)
                urls.add(scene.surfaceAtlas.url);
        }
        const tiles=[...urls].map(url=>new URL(url,document.baseURI).href);
        const pending=tiles.flatMap(url=>{
            if(!images.has(url))throw Error('Missing material '+url);
            return images.get(url);
        });
        let timer;
        const timeout=new Promise((_,reject)=>{
            timer=setTimeout(()=>reject(Error('Timeout waiting for '+key+' materials')),10000);
        });
        try{
            const done=await Promise.race([Promise.all(pending),timeout]);
            if(!done.every(Boolean))throw Error('Failed material in '+key);
        }finally{clearTimeout(timer)}
        if(key==='depot'&&(!view.depot.atlas||!reference.atlas))throw Error('Missing depot atlas');
        if(document.hidden||!document.hasFocus())throw Error('Background check for '+key);
        return {visible:!document.hidden,focused:document.hasFocus(),
            tiles:tiles.map(url=>url.startsWith('data:')?'embedded':url.split('/').pop()).sort(),waitingMs:+(performance.now()-start).toFixed(2)};
    };
}"""
READY=CHECK.replace(WAIT,'const residency=await materialReady(view.scene,key);').replace(
    'return {name:view.scene.atmosphere.name','return {residency,name:view.scene.atmosphere.name')


class Foreground:
    def __init__(self,page):
        self.page=page

    def evaluate(self,script,arg):
        assert script==CHECK
        self.page.bring_to_front()
        return self.page.evaluate(READY,arg)


def static_check(current,prior,output,only=None,compare_poses=None):
    """Same format and frame inputs as frontline_static_check, with a foreground check per sector."""
    from frontline_static_check import compare_poses as cross
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        page=browser.new_page()
        page.goto(current+'/health')
        for module in ['depot-renderer.js','world-renderer.js']:
            original=page.request.get(f'{prior}/{module}')
            assert original.ok
            page.route(f'{current}/{module}?reference',partial(serve_reference,original.body()))
        previous=browser.new_page()
        previous.goto(prior+'/health')
        for target in (page,previous):
            target.bring_to_front()
            target.evaluate(IMAGES)
            target.evaluate(OPEN)
        keys=only or page.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).sectors)")
        assert only or len(keys)==24
        if 'rain-gardens' in keys:
            ground=previous.evaluate("""async () => {
                const {worldScene}=await import('/assets/worlds/rain-gardens/scene.js');
                return worldScene.meshes.filter(m=>m.id==='gardens-rain-court')
                    .map(({id,vertices,faces,floorFaces})=>({id,vertices,faces:floorFaces??faces}));
            }""")
            for target in (page,previous):
                target.evaluate("meshes=>window.priorGround={'rain-gardens':meshes}",ground)
        rows=[]
        active=Foreground(page)
        for key in keys:
            row=active.evaluate(CHECK,key)
            rows.append(row)
            print(row['name'],row['candidate'],row['residency'],flush=True)
        path=Path(output)
        path.parent.mkdir(exist_ok=True,parents=True)
        write(path,dict(browser=browser.version,frame=[480,270],sectors=rows,
             method='Frontline static comparison after material image callbacks, with the page visible and focused.'))
        if compare_poses:
            pairs=cross(active,Foreground(previous),keys)
            write(Path(compare_poses),dict(browser=browser.version,sectors=pairs))
