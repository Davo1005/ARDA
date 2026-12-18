"""Compare a moving server target at the ferry screen with depth-tested WebGL geometry."""

import argparse
import base64
import json
from pathlib import Path
import subprocess
import tempfile

from playwright.sync_api import sync_playwright
from frontline_load_check import local_build


CHECK = """async ({key,mapRevision,samples})=>{
    const {ArenaView}=await import('/arena.js');
    const {eyeHeight}=await import('/movement-stance.js');
    const canvas=document.createElement('canvas');
    canvas.style.cssText='width:800px;height:450px';
    canvas.width=800;
    canvas.height=450;
    document.body.replaceChildren(canvas);
    const view=new ArenaView(canvas), layout=await(await fetch('/api/arena?world='+key)).json();
    if(layout.mapRevision!==mapRevision)throw Error('Server and render fixtures disagree');
    await view.setArena(layout);
    const scene=view.depot, gl=scene.gl, ctx=view.ctx;
    const draw=gl.drawArrays.bind(gl);
    const mechanics=scene.mechanics.draw.bind(scene.mechanics);
    let draws=0,rig=false,omit=false;
    scene.mechanics.draw=(...args)=>{
        rig=true;
        try{return mechanics(...args)}finally{rig=false}
    };
    gl.drawArrays=(...args)=>{
        if(rig && omit)return;
        if(rig)draws++;
        draw(...args);
    };
    const row=[], shots={};
    const still=document.createElement('canvas');
    still.width=1600;
    still.height=450;
    const pair=still.getContext('2d');
    const cameraYaw=Math.PI/2;
    for(const sample of samples){
        const {viewer,target,tick,end}=sample;
        const now=1000+tick*1000/60;
        function pixels(hidden){
            omit=hidden;
            ctx.clearRect(0,0,800,450);
            if(!scene.draw(ctx,viewer,[target],cameraYaw,now,562.5,eyeHeight(viewer),[],view.floorAt.heightAt))
                throw Error('Missing WebGL frame');
            return ctx.getImageData(0,0,800,450).data;
        }
        const counts=[];
        for(const tier of [1,.5,0]){
            scene.environmentDetail=tier;
            draws=0;
            const full=pixels(false);
            if(!draws)throw Error('Character was culled');
            if(tier===1 && (tick===0||end)){
                view.render(viewer,[target],cameraYaw,now,false);
                pair.drawImage(canvas,end?800:0,0);
                if(end)shots[target.crouching?'crouch':'walk']=still.toDataURL('image/jpeg',.91).split(',')[1];
            }
            const bare=pixels(true);
            let changed=0;
            for(let i=0;i<full.length;i+=4){
                if(Math.max(Math.abs(full[i]-bare[i]),Math.abs(full[i+1]-bare[i+1]),
                    Math.abs(full[i+2]-bare[i+2]),Math.abs(full[i+3]-bare[i+3]))>=2)changed++;
            }
            counts.push(changed);
        }
        row.push({tick,crouching:target.crouching,z:target.z,torsoHit:sample.hit,
            botSight:sample.sees,actorPixels:counts,end});
    }
    if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL failure');
    return {row,shots};
}"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    project=Path(__file__).resolve().parent/"BotNavigationChecks"
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'poses.json'
        subprocess.run(['dotnet','run','--project',str(project),'-c','Release','--no-restore','--',
                        '--ferry-cover',str(args.package.resolve()/'wwwroot'),str(path)],check=True)
        poses=json.loads(path.read_bytes())
    with local_build(args.package) as origin, sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        page=browser.new_page()
        page.goto(origin+'/health')
        frames=page.evaluate(CHECK,poses)
        version=browser.version
    rows=frames['row']
    for row in rows:
        counts=row['actorPixels']
        print(row['tick'], row['crouching'],row['torsoHit'],counts)
        assert row['torsoHit']==row['botSight']
        if row['torsoHit']:
            assert min(counts)>0, row
        if row['end']:
            assert max(counts)==0, row
        assert (max(counts)>0)==(min(counts)>0), row
        assert max(counts)-min(counts)<=max(2,.01*max(counts)), row
    assert len(frames['shots'])==2
    args.output.mkdir(parents=True,exist_ok=True)
    for name,data in frames['shots'].items():
        (args.output/f'ferry-{name}.jpg').write_bytes(base64.b64decode(data))
    report=dict(browser=version,sector='Rime Ferry',mapRevision=poses['mapRevision'],
                method='Real server movement at 60 Hz. Cyan holds a fixed east-facing camera. A separate targeted pulse follows Amber at each sample. Character pixels compare the WebGL pass with and without the rig at 800 × 450. The pose is static at each sample. A limb can remain visible after the torso passes behind cover.',
                tiers=['High','Balanced','Low'],samples=rows)
    (args.output/'ferry.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')


if __name__=='__main__':
    main()
