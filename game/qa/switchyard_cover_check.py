"""Compare Switchyard cover, player silhouettes and both sides of the ramp."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_cover_check import COVER
from frontline_render_check import OPEN, FRAME, PAIR, write


APPROACH = """async ([key,reverse])=>{
    const layout=await(await fetch('/api/arena?world='+key)).json();
    await view.setArena(layout);
    const {frontlineStops,returnCrossing}=await import('/frontline-tour.js');
    const {x,z,yaw}=reverse?returnCrossing(key,view.scene):frontlineStops(key,view.scene)[1];
    return {x,y:0,z,yaw};
}"""
PIXELS = """async ()=>{
    const data=view.ctx.getImageData(0,0,800,450).data;
    const hash=await crypto.subtle.digest('SHA-256',data);
    return Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('');
}"""


# Isolate the actor pass twice. First retain scene depth, then clear it to get
# the full reference silhouette without changing actor or camera placement.
ACTORS = """config => {
    const renderer=view.depot,gl=renderer.gl,mechanics=renderer.mechanics;
    const draw=mechanics.draw;
    const canvas=document.createElement('canvas');
    canvas.width=480;canvas.height=270;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const camera=config?.camera??{id:'observer',x:.65,y:0,z:-1.7,yaw:-Math.PI/2-.36};
    const targets=config?.targets??[-1.7,-3.8,-4.86].map(z=>({x:-3,z,crouching:z===-1.7}));
    let clearDepth;
    const samples=[];
    try{
        mechanics.draw=function(...args){
            gl.clear(gl.COLOR_BUFFER_BIT|(clearDepth?gl.DEPTH_BUFFER_BIT:0));
            return draw.apply(this,args);
        };
        for(const {x,z,crouching} of targets){
            const y=view.floorAt.heightAt(x,z);
            const player={id:'target',x,y,z,yaw:1.31,team:'cyan',modelId:'wayfinder',
                grounded:true,crouching,walkAmount:0,walkPhase:0,activeSlot:19};
            for(const tier of [1,.5,0]){
                const sample={tier,x,y,z,crouching:player.crouching};
                for(clearDepth of [false,true]){
                    renderer.environmentDetail=tier;
                    renderer.stillReady=false;renderer.lastView=null;
                    ctx.clearRect(0,0,canvas.width,canvas.height);
                    renderer.draw(ctx,camera,[player],camera.yaw,4500,337.5,1.33,[],view.floorAt.heightAt);
                    const data=ctx.getImageData(0,0,canvas.width,canvas.height).data;
                    let count=0;
                    for(let i=3;i<data.length;i+=4)if(data[i])count++;
                    sample[clearDepth?'silhouette':'visible']=count;
                }
                samples.push(sample);
            }
        }
    }finally{mechanics.draw=draw;}
    if(gl.getError())throw Error('WebGL error');
    return {camera,samples};
}"""


def compare(current, prior, output):
    output.mkdir(parents=True, exist_ok=True)
    views = [('workshop', .04, -4.94, -.36), ('rail', 2.86, -1.53, -1.5),
             ('ramp', -3, -4.5, 0)]
    with sync_playwright() as driver, driver.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page(), browser.new_page()]
        for page, url in zip(pages, [prior, current]):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
        photos = []
        for label, x, z, yaw in views:
            pose = dict(x=x, y=0, z=z, yaw=yaw)
            frame = dict(world='depot', pose=pose, software=False, updated=True)
            before, after = (page.evaluate(FRAME, frame) for page in pages)
            assert before['jpeg'] != after['jpeg']
            data = pages[1].evaluate(PAIR, [before['jpeg'], after['jpeg'], 'Switchyard'])
            image = 'switchyard-' + label + '.jpg'
            (output / image).write_bytes(base64.b64decode(data))
            photos.append(dict(image=image, pose=pose))
        counts = [page.evaluate(COVER) for page in pages]
        assert counts == [5, 6]
        original, final = [page.evaluate(ACTORS) for page in pages]
        assert original['camera'] == final['camera']
        assert len(original['samples']) == len(final['samples']) == 9
        for a, b in zip(original['samples'], final['samples'], strict=True):
            assert a['silhouette'] == b['silhouette'] > 0
            assert all(a[k] == b[k] for k in ('x', 'y', 'z', 'tier', 'crouching'))
            if b['crouching']:
                assert a['visible'] > 0 and b['visible'] == 0
            elif b['z'] == -3.8:
                assert 0 < b['visible'] < a['visible']
            else:
                assert b['visible'] == a['visible'] > 0
        print('All nine covered, edge and clear views passed.')
        controls = []
        for key in ('depot', 'salt-archive', 'yerevan'):
            for reverse in (False, True):
                pose, current_pose = [page.evaluate(APPROACH, [key, reverse]) for page in pages]
                assert pose == current_pose
                frame = dict(world=key, pose=pose, software=False, updated=True)
                old, new = [page.evaluate(FRAME, frame) for page in pages]
                hashes = [page.evaluate(PIXELS) for page in pages]
                if key != 'depot':
                    assert hashes[0] == hashes[1], (key, reverse)
                else:
                    assert hashes[0] != hashes[1]
                name = new['name']
                side = 'return' if reverse else 'first'
                image = 'approach-' + name.lower().replace(' ', '-') + '-' + side + '.jpg'
                data = pages[1].evaluate(PAIR, [old['jpeg'], new['jpeg'], name])
                (output / image).write_bytes(base64.b64decode(data))
                controls.append(dict(name=name, side=side, pose=pose, image=image, rgba=hashes,
                                     before=old['revision'], after=new['revision']))
        write(output / 'cabinet.json', dict(before=before['revision'], after=after['revision'],
              panels=counts, photos=photos, original=original, final=final, approaches=controls))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current')
    parser.add_argument('prior')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    compare(args.current, args.prior, args.output)
