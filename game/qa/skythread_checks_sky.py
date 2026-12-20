"""Select the Rosevault backdrop after image failure, concurrent retries and a revisit."""
from pathlib import Path
import json
import sys

from playwright.sync_api import sync_playwright

CONTROL = """async mode => {
    let calls=0;
    if(mode!=='bitmap') {
        window.createImageBitmap=mode==='unavailable' ? undefined : async () => {
            calls++;
            throw new Error('forced bitmap rejection');
        };
    }
    const {worldScene}=await import('/assets/worlds/yerevan/scene.js');
    const ridges=world=>world.instances.filter(i=>i.mesh==='yerevan-distant-ridge').length;
    const fallback=await worldScene.prepareBackground();
    if(!ridges(fallback)||fallback.drawBackground) throw Error('missing geometric sky fallback');
    const [first,second]=await Promise.all([worldScene.prepareBackground(),worldScene.prepareBackground()]);
    const canvas=document.createElement('canvas');
    canvas.width=640;
    canvas.height=180;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const sources=new Set();
    const draw=ctx.drawImage.bind(ctx);
    ctx.drawImage=(image,...args)=>{
        sources.add([image.constructor.name,image.width,image.height].join('/'));
        return draw(image,...args);
    };
    async function sample(scene){
        if(ridges(scene)||!scene.drawBackground) throw Error('retry did not restore sky');
        const hashes=[];
        for(const yaw of [0,Math.PI/2,Math.PI,-Math.PI/2,-Math.PI,2*Math.PI]){
            ctx.clearRect(0,0,640,180);
            scene.drawBackground(ctx,640,180,399,yaw);
            const pixels=ctx.getImageData(0,0,640,180).data;
            if(!pixels.some((v,i)=>i%4===3&&v===255)) throw Error('empty backdrop');
            const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',pixels));
            hashes.push(Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join(''));
        }
        return hashes;
    }
    const result=await sample(first);
    const revisit=await worldScene.prepareBackground();
    if([second,revisit].some(s=>s.drawBackground!==first.drawBackground)||
        JSON.stringify(result)!==JSON.stringify(await sample(revisit))) throw Error('cached sky changed');
    return {sources:[...sources],calls,ridges:ridges(fallback),preparedRidges:ridges(revisit),hashes:result};
}"""


def probe(browser, url, mode):
    page=browser.new_page()
    requests=[]
    def intercept(route):
        requests.append(route.request.url)
        if len(requests)==1:
            route.abort()
        else:
            route.continue_()
    page.route('**/yerevan-foothills.webp*',intercept)
    page.goto(url.rstrip('/')+'/health')
    row=page.evaluate(CONTROL,mode)
    page.close()
    assert len(requests)==2 and len(set(requests))==1,requests
    assert row['calls']==int(mode=='rejected') and len(set(row['hashes']))>=4
    return dict(requests=len(requests),**row)


if __name__=='__main__':
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        rows={mode:probe(browser,sys.argv[1],mode) for mode in ('bitmap','unavailable','rejected')}
    assert rows['unavailable']['hashes']==rows['rejected']['hashes']
    Path(sys.argv[2]).write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
