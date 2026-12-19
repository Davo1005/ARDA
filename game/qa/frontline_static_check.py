"""Replay both static renderers against the same final geometry and camera inputs."""
import argparse
from functools import partial
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write


CHECK = """async input => {
    const key=typeof input==='string'?input:input.key;
    const {DepotRenderer}=await import('/depot-renderer.js?reference');
    const {frontlineStops}=await import('/frontline-tour.js');
    const map=await(await fetch('/api/arena?world='+key)).json();
    await view.setArena(map);
    if(!view.depot)throw Error('Expected WebGL');
    if(!window.reference)window.reference=new DepotRenderer(view.scene,key);
    else reference.setScene(view.scene,key);
    if(view.depot.count!==reference.count)throw Error('Geometry changed');
    const canvas=document.createElement('canvas');
    canvas.width=480;
    canvas.height=270;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const stops=frontlineStops(key,view.scene);
    // Validate the new floor index against the old full scan on both sides
    // of exact grid seams, ramp seams and boot contact positions.
    const {floorMaterialLookup}=await import('/world-renderer.js?reference');
    const art=await view.art.load();
    const scene=await (art.prepareBackground?.()??art);
    // An older renderer sees only the painted triangles. Check its floor
    // lookup against the original polygons, independently read from prior.
    const meshes=scene.meshes.map(mesh=>{
        if(!mesh.floorFaces) return mesh;
        const original=window.priorGround?.[key]?.find(m=>m.id===mesh.id);
        if(!original || JSON.stringify([mesh.vertices,mesh.floorFaces])!==
           JSON.stringify([original.vertices,original.faces]))
            throw Error(key+' changed the underlying floor of '+mesh.id);
        return original;
    });
    const floor=floorMaterialLookup({...scene,meshes},map.walkSurfaces);
    let floorSamples=0;
    const check=(x,z)=>{
        if(floor(x,z)!==view.floorAt(x,z) || floor.heightAt(x,z)!==view.floorAt.heightAt(x,z))
            throw Error(key+' changed material or height at '+x+','+z);
        floorSamples++;
    };
    for(let x=-map.halfSize;x<=map.halfSize;x+=2)
        for(let z=-map.halfSize;z<=map.halfSize;z+=2){
            check(x,z);
            check(x-.00001,z+.00001);
            check(x+.42,z-.31);
        }
    for(const {x,z,width,depth} of map.walkSurfaces)
        for(const i of [-.5,0,.5])for(const j of [-.5,0,.5])check(x+i*width,z+j*depth);
    const deck=view.scene.frontline.walkSurfaces[1];
    const top={x:deck.x,z:deck.z,y:deck.startY,yaw:stops[1].yaw};
    // The reverse deck sight in three sectors and the forward sight in one
    // face only sky beyond the boundary at 3x. Aim at nearby architecture.
    // Explicit cross-publication poses already include this correction.
    const forward={...top,yaw:top.yaw-(key==='seoul' ? .1 : 0)};
    const turn=({'reedline-conservatory':.5,'cape-town':.5,gyumri:-.5})[key]??0;
    const reverse={...top,yaw:top.yaw+Math.PI+turn};
    const cameras=(input.cameras??[...stops,forward,reverse]).map(pose=>{
        const y=Number.isFinite(pose.y) ? pose.y : view.floorAt.heightAt(pose.x,pose.z);
        if(![pose.x,y,pose.z,pose.yaw].every(Number.isFinite))throw Error(key+' has a nonfinite camera');
        return {...pose,y};
    });
    const counts=Array.from({length:3},()=>({draws:0,ranges:0,vertices:0}));
    function frame(renderer,side,pose,lens,tier){
        renderer.lastView=null;
        renderer.environmentDetail=tier;
        ctx.clearRect(0,0,480,270);
        const gl=renderer.gl,draw=gl.drawArrays;
        const extension=renderer.multiDraw;
        if(side===2)renderer.multiDraw=null;
        else if(extension)renderer.multiDraw={
            multiDrawArraysWEBGL(mode,starts,offset,sizes,begin,length){
                counts[side].draws++;
                counts[side].ranges+=length;
                for(let i=0;i<length;i++)counts[side].vertices+=sizes[begin+i];
                return extension.multiDrawArraysWEBGL(mode,starts,offset,sizes,begin,length);
            }
        };
        gl.drawArrays=function(mode,start,count){
            counts[side].ranges++;
            counts[side].draws++;
            counts[side].vertices+=count;
            draw.call(gl,mode,start,count);
        };
        try{
            if(!renderer.draw(ctx,{...pose,id:'observer'},[],pose.yaw,2500,337.5*lens,pose.y+1.33))
                throw Error('WebGL context lost');
        }finally{
            gl.drawArrays=draw;
            renderer.multiDraw=extension;
        }
        return new Uint32Array(ctx.getImageData(0,0,480,270).data.buffer);
    }
    // Wait for the depot's two independent atlases. Other maps share the same tile cache.
    if(key==='depot')for(let i=0;i<100 && (!view.depot.atlas || !reference.atlas);i++)
        await new Promise(resolve=>setTimeout(resolve,25));
    await new Promise(resolve=>setTimeout(resolve,120));
    let frames=0,differences=0;
    for(const [i,pose] of cameras.entries()){
        for(const [lens,tier] of [[1,1],[1,.5],[1,0],[3,1]]){
            const before=frame(reference,0,pose,lens,tier);
            if(!new Uint8Array(before.buffer).some((byte,channel)=>channel%4===3 && byte>0))
                throw Error(key+' '+i+' lens '+lens+' tier '+tier+' produced empty static coverage');
            const after=frame(view.depot,1,pose,lens,tier);
            const fallback=frame(view.depot,2,pose,lens,tier);
            let diff=0;
            for(let j=0;j<after.length;j++)if(before[j]!==after[j] || before[j]!==fallback[j])diff++;
            if(diff)throw Error(key+' '+i+' lens '+lens+' tier '+tier+' changed pixels '+diff);
            differences+=diff;
            frames++;
        }
    }
    for(const r of [reference,view.depot])if(r.gl.getError()!==r.gl.NO_ERROR)throw Error('WebGL error');
    return {name:view.scene.atmosphere.name,revision:map.mapRevision,frames,differences,floorSamples,
        ...(input.returnCameras?{cameras:cameras.map(({x,y,z,yaw})=>({x,y,z,yaw}))}:{}),
        multiDraw:!!view.depot.multiDraw,reference:counts[0],candidate:counts[1],fallback:counts[2]};
}"""


def serve_reference(body, route):
    route.fulfill(body=body, content_type='text/javascript')


def compare_poses(current, previous, keys):
    """Separate moving the tour camera from changing the scene at that camera."""
    result = []
    for key in keys:
        old = previous.evaluate(CHECK, dict(key=key, returnCameras=True))
        new = current.evaluate(CHECK, dict(key=key, returnCameras=True))
        common = old["cameras"] == new["cameras"]
        old_at_new = old if common else previous.evaluate(CHECK, dict(key=key, cameras=new["cameras"]))
        new_at_old = new if common else current.evaluate(CHECK, dict(key=key, cameras=old["cameras"]))
        assert all(row["multiDraw"] and row["frames"] == 20 for row in (old, new, old_at_new, new_at_old))
        result.append(dict(name=new["name"], before=old["revision"], after=new["revision"],
                           beforeCameras=old["cameras"], afterCameras=new["cameras"],
                           previousAtPrevious=old["candidate"], previousAtFinal=old_at_new["candidate"],
                           finalAtPrevious=new_at_old["candidate"], finalAtFinal=new["candidate"]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current')
    parser.add_argument('prior')
    parser.add_argument('output', type=Path)
    parser.add_argument('--only', nargs='+')
    parser.add_argument('--compare-poses', type=Path,
                        help='Also sample each publication with both sets of camera inputs')
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        page = browser.new_page()
        page.goto(args.current + '/health')
        for module in ['depot-renderer.js', 'world-renderer.js']:
            original = page.request.get(f'{args.prior}/{module}')
            assert original.ok
            page.route(f'{args.current}/{module}?reference',
                       partial(serve_reference, original.body()))
        page.evaluate(OPEN)
        keys = args.only or page.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).sectors)")
        if not args.only:
            assert len(keys) == 24
        previous = browser.new_page()
        previous.goto(args.prior + '/health')
        previous.evaluate(OPEN)
        if 'rain-gardens' in keys:
            ground = previous.evaluate('''async () => {
                const {worldScene}=await import('/assets/worlds/rain-gardens/scene.js');
                return worldScene.meshes.filter(m=>m.id==='gardens-rain-court')
                    .map(({id,vertices,faces,floorFaces})=>({id,vertices,faces:floorFaces??faces}));
            }''')
            for target in (page, previous):
                target.evaluate("meshes=>window.priorGround={'rain-gardens':meshes}", ground)
        rows = []
        for key in keys:
            row = page.evaluate(CHECK, key)
            rows.append(row)
            print(row['name'], row['reference'], row['candidate'], flush=True)
        report = dict(browser=browser.version, frame=[480, 270],
                      method='Same current scene on both static renderers. Three tour poses and two deck views, with floor height for omitted y. Four boundary views turn toward visible structures. Every reference frame requires nonzero coverage. Each pose covers High, Balanced, Low and a 3x High view. Compare all RGBA pixels with and without WEBGL_multi_draw. Draws count API submissions. Ranges count triangle spans within submissions.',
                      sectors=rows)
        args.output.parent.mkdir(exist_ok=True, parents=True)
        write(args.output, report)
        if args.compare_poses:
            pairs = compare_poses(page, previous, keys)
            write(args.compare_poses, dict(browser=browser.version, sectors=pairs))


if __name__ == '__main__':
    main()
