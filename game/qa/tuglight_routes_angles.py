"""World-space receipt checks from playable flank positions and a synthetic rear camera."""
from base64 import b64decode
import json
import math
from pathlib import Path
from hashlib import sha256

from playwright.sync_api import sync_playwright

from tiller_views import OPEN,LOAD,player

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/tuglight/routes'
POSES={'port':(-13.6,-10.8),'starboard':(-5.65,-10.8),'hose':(-9.1,-5),'rear':(-9.962,-25)}

READ="""async ({p,active,photo})=>{
    view.exploreMagnified=!active;
    const draw=flag=>{
        const me={...p};if(flag)me.tugWater=true;
        view.movement.reset();
        view.render(me,[me],p.yaw,4500,active);
        return view.ctx.getImageData(0,0,view.canvas.width,view.canvas.height).data;
    };
    const w=640,h=360;
    draw(false);draw(false);
    const a=draw(false),b=draw(true);
    const png=photo?view.canvas.toDataURL('image/webp',.95):null;
    const c=draw(false);
    if(view.canvas.width!==w||view.canvas.height!==h)throw Error('Unexpected viewport');
    const mesh=view.scene.meshes.find(m=>m.id==='frontline-folio');
    const corners=mesh.faces[459].indices.map(i=>{
        const [x,y,z]=mesh.vertices[i],dx=x-p.x,dz=z-p.z,s=Math.sin(p.yaw),c=Math.cos(p.yaw);
        const distance=dx*s+dz*c,focal=Math.min(w*.77,h*1.25)*(active?1:2);
        return [w*.5+focal*(dx*c-dz*s)/distance,
                h*.5-focal*(y-(p.crouching?.95:1.33))/distance];
    });
    const inside=(x,y)=>{
        const sides=corners.map(([a,b],j)=>{
            const [m,n]=corners[(j+1)%4];
            return (m-a)*(y-b)-(n-b)*(x-a);
        });
        return sides.every(v=>v>=0)||sides.every(v=>v<=0);
    };
    let pixels=0,drift=0,outside=0;
    for(let i=0;i<a.length;i+=4){
        if(a[i]!==c[i]||a[i+1]!==c[i+1]||a[i+2]!==c[i+2])drift++;
        if(a[i]===b[i]&&a[i+1]===b[i+1]&&a[i+2]===b[i+2])continue;
        pixels++;
        if(!inside((i/4)%w+.5,Math.floor(i/4/w)+.5))outside++;
    }
    async function hash(data){
       const digest=await crypto.subtle.digest('SHA-256',data);
       return Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
    }
    return {pixels,drift,outside,clean:await hash(a),tagged:await hash(b),png};
}"""


def capture(stage,url):
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='reduce')
        page.goto(url+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')
        data=dict(revision=revision,browser=browser.version,views={})
        for mode in ('webgl','canvas'):
            if mode=='canvas':
                page.evaluate('view.depot=null')
            for spot,(x,z) in POSES.items():
                for low in (False,True):
                    yaw=math.atan2(-9.962-x,-16.9765-z)
                    eye=player('c1',(x,0,z,yaw),low)
                    for active in (False,True):
                        key=f"{mode}/{spot}/{'C' if low else 'S'}/{'active' if active else 'explore'}"
                        photo=stage=='after' and not active and not low and spot!='hose' and mode=='webgl'
                        result=page.evaluate(READ,dict(p=eye,active=active,photo=photo))
                        image=result.pop('png')
                        if photo:
                            name=f'{spot}.webp'
                            raw=b64decode(image.split(',')[1])
                            (OUT/name).write_bytes(raw)
                            result.update(file=name,sha256=sha256(raw).hexdigest())
                        data['views'][key]=dict(result,eye=eye)
                        if result['pixels'] or result['drift']:
                            print(stage,key,result['pixels'],result['outside'],result['drift'],flush=True)
        (OUT/f'{stage}-angles.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
