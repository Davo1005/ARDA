"""Compare culled, uncached and cached world geometry at the two fixture headings in each sector."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


CHECK = """async ({world, pose}) => {
    const map = await (await fetch('/api/arena?world=' + world)).json();
    await view.setArena(map);
    const renderer = view.depot;
    if (!renderer) throw Error('The WebGL renderer did not initialize in ' + world);
    const {gl, program, uniforms, multiDraw} = renderer;
    if(multiDraw)renderer.multiDraw={
        multiDrawArraysWEBGL(...args){draws++;return multiDraw.multiDrawArraysWEBGL(...args);}
    };
    const player = {id:'photographer', x:pose.x, y:0, z:pose.z, yaw:pose.yaw};
    const context = document.querySelector('#comparison').getContext('2d', {willReadFrequently:true});
    function frame(yaw) {
        context.clearRect(0, 0, 480, 270);
        draws = 0;
        renderer.draw(context, player, [], yaw, 1000, 342, 1.33);
        return {calls:draws, pixels:context.getImageData(0,0,480,270).data};
    }
    function different(a,b) {
        let count=0;
        for(let i=0;i<a.length;i+=4){
            if (a[i]!==b[i] || a[i+1]!==b[i+1] || a[i+2]!==b[i+2] || a[i+3]!==b[i+3]) count++;
        }
        return count;
    }
    const cover = view.scene.frontline.cover;
    for(const [i,name] of ['reliefFootprint','machineFootprint'].entries()){
        const {x,z,w,d} = cover[i];
        const footprint = gl.getUniform(program, uniforms[name]);
        if ([x,z,w/2,d/2].some((val,j)=>Math.abs(val-footprint[j])>.0001)) throw Error('Contact footprint ' + world);
    }
    const accent = gl.getUniform(program, uniforms.wetAccent);
    const rain = view.scene.atmosphere.weather==='rain';
    if (accent.some(channel=>channel>0)!==rain) throw Error('Wet floor response ' + world);
    const headings=[];
    for(const yaw of [pose.yaw,pose.yaw+Math.PI]){
        renderer.lastView = null;
        renderer.environmentDetail = 1;
        const culled = frame(yaw);
        const bounds = renderer.batches.map(batch=>[batch.radiusX,batch.radiusZ]);
        for(const batch of renderer.batches)batch.radiusX=batch.radiusZ=10000;
        renderer.lastView = null;
        const all = frame(yaw);
        renderer.batches.forEach((batch,i)=>{[batch.radiusX,batch.radiusZ]=bounds[i];});
        const compareCulling = different(culled.pixels,all.pixels);
        if(compareCulling)throw Error('Culled visible geometry in '+world);
        renderer.lastView = null;
        frame(yaw);
        const fresh = frame(yaw), still = frame(yaw);
        const compareCache = different(fresh.pixels,still.pixels);
        if(compareCache || still.calls)throw Error('Steady camera cache in '+world);
        renderer.environmentDetail=0;
        const low=frame(yaw);
        headings.push({draws:culled.calls, unculledDraws:all.calls, culledPixelDifferences:compareCulling,
            stillDraws:still.calls, cachedPixelDifferences:compareCache, highLowDifferentPixels:different(fresh.pixels,low.pixels)});
    }
    if(!headings.some(h=>h.highLowDifferentPixels>200))throw Error('Missing environment lighting in '+world);
    renderer.multiDraw=multiDraw;
    if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL error in '+world);
    return {world, name:view.scene.atmosphere.name, revision:map.mapRevision, weather:view.scene.atmosphere.weather,
        coverFootprintsChecked:2, rainBounce:rain, unlitBatches:renderer.batches.filter(b=>b.emissive && b.count).length,
        headings};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--channel", default="chrome")
    args = parser.parse_args()
    with sync_playwright() as driver, driver.chromium.launch(
        channel=args.channel, args=["--enable-unsafe-swiftshader"]
    ) as browser:
        page = browser.new_page()
        page.goto(args.origin.rstrip("/") + "/health")
        poses = page.evaluate("""async () => {
            document.body.innerHTML='<canvas id="arena"></canvas><canvas width="480" height="270" id="comparison"></canvas>';
            window.view=new (await import('/arena.js')).ArenaView(document.querySelector('#arena'));
            window.draws=0;
            const draw=WebGLRenderingContext.prototype.drawArrays;
            WebGLRenderingContext.prototype.drawArrays=function(...args){draws++;return draw.apply(this,args);};
            return (await import('/assets/sector-profiles.js')).approaches;
        }""")
        assert len(poses) == 24
        records = [page.evaluate(CHECK, {"world":key, "pose":pose}) for key, pose in poses.items()]
        assert all(record["unlitBatches"] == 1 for record in records)
        report = {"browser":browser.version, "frame":[480,270],
                  "method":"Render the same transparent geometry layer in Chrome at the two opposite headings. Compare all RGBA pixels against unculled batches and the settled camera cache. Change detail at fixed pose, and inspect the two contact uniforms and wet lamp colour.",
                  "worlds":records}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("PASS lighting, contact placement, culling and static camera equivalence across 24 sectors")


if __name__ == "__main__":
    main()
