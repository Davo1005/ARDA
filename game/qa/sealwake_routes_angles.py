"""World-space receipt checks from playable flank positions and a synthetic rear camera."""
from base64 import b64decode
import json
import math
from pathlib import Path
from hashlib import sha256

from playwright.sync_api import sync_playwright

from tiller_views import OPEN,LOAD,player

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/sealwake/routes'
POSES={'west':(-10,-39),'east':(13,-39),'bank':(3,-37),'detail':(1.32,-62),'rear':(1.32,-82)}

READ="""async ({p,active,photo})=>{
    view.exploreMagnified=!active;
    const draw=flag=>{
        const me={...p,flaskTravel:1};if(flag)me.checkedSeal=true;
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
    const faceCount=(checkedSeal,flaskTravel)=>view.scene.viewFaces(p,1.33,{
        active,player:{...p,checkedSeal,flaskTravel}
    })?.length??0;
    const phases=[undefined,0,.5,.999999,1].map(t=>[faceCount(false,t),faceCount(true,t)]);
    const corners=[[-.51,-.56],[.51,-.56],[.51,.83],[-.51,.83]].map(([u,v])=>{
        const x=1.32+.83*.58*u,y=.83*(1.088+.58*v),z=-71-.83*1.287;
        const dx=x-p.x,dz=z-p.z,s=Math.sin(p.yaw),c=Math.cos(p.yaw);
        const distance=dx*s+dz*c,focal=Math.min(w*.77,h*1.25)*(active?1:2);
        return [w*.5+focal*(dx*c-dz*s)/distance,
                h*.5-focal*(y-(p.crouching?.95:1.33))/distance];
    });
    // One pixel of rasterisation tolerance at the projected edges.
    const [xs,ys]=[0,1].map(i=>corners.map(p=>p[i]));
    const inside=(x,y)=>x>=Math.min(...xs)-1 && x<=Math.max(...xs)+1 &&
                        y>=Math.min(...ys)-1 && y<=Math.max(...ys)+1;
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
    return {pixels,phases,drift,outside,clean:await hash(a),tagged:await hash(b),png};
}"""


def capture(stage,url):
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='reduce')
        page.goto(url+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'tideglass-works')
        data=dict(revision=revision,browser=browser.version,views={})
        for mode in ('webgl','canvas'):
            if mode=='canvas':
                page.evaluate('view.depot=null')
            for spot,(x,z) in POSES.items():
                for low in (False,True):
                    yaw=math.atan2(1.32-x,-72.06821-z)
                    eye=player('c1',(x,0,z,yaw),low)
                    for active in (False,True):
                        key=f"{mode}/{spot}/{'C' if low else 'S'}/{'active' if active else 'explore'}"
                        photo=stage=='after' and not active and not low and spot!='bank' and mode=='webgl'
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
