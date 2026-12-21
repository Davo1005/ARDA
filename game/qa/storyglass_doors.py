"""Photograph a continuous walk from each revised indoor entrance through its own door."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json

from glint_capture import FRAME, LOAD, OPEN, sync_playwright

SECTORS={'salt-archive':(12,-5),'reedline-conservatory':(-10,-9)}
GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/storyglass'
WALK="""async ({key,x,z,changed,opening})=>{
    const {lobbyLandmarkPose}=await import('/assets/lobby-look/landmark-poses.js');
    const {SoloCamera}=await import('/solo-camera.js');
    const arena=await (await fetch('/api/arena?world='+key)).json();
    const pose=lobbyLandmarkPose(arena.mapId) || opening;
    const camera=new SoloCamera(arena,pose);
    const pressed=new Set(['ArrowUp']);
    const initial=camera.step(0,pressed);
    if(!changed)return [initial];
    const d=Math.hypot(pose.x-x,pose.z-z);
    const pictures=[initial];
    for(const distance of [d*.50,d-.9,d+1.25]){
      let left=distance-Math.hypot(camera.x-pose.x,camera.z-pose.z);
      while(left>1e-7){
        const delta=Math.min(.10,left);
        const tick=camera.step(delta/6,pressed);
        left-=delta;
        const progress=Math.hypot(tick.x-pose.x,tick.z-pose.z);
        if(Math.abs(progress+left-distance)>.000001 || tick.y!==0)throw Error("Door blocked");
        if(left<1e-7)pictures.push(tick);
      }
    }
    return pictures;
}"""


def photograph(browser,url,changed,folder):
    page=browser.new_page(viewport=dict(width=960,height=540))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('width:640px;height:360px','width:960px;height:540px')
    load=load.replace('view.art.skyline','view.art?.skyline')
    headings=json.loads((ROOT/'routes.json').read_bytes())['headings']
    views={}
    for key,(x,z) in SECTORS.items():
        rev=page.evaluate(load,key)
        opening=headings[key]['before']
        poses=page.evaluate(WALK,dict(key=key,x=x,z=z,changed=changed,opening=opening))
        assert len(poses)==(4 if changed else 1)
        assert all(abs(poses[0][k]-v)<1e-8 for k,v in headings[key]['after' if changed else 'before'].items())
        frames=[]
        for i,pose in enumerate(poses):
            img,colours=page.evaluate(FRAME,dict(pose=pose,modern=True))
            data=b64decode(img)
            assert data[8:12]==b'WEBP' and colours>20
            name=f"{key}-{i if changed else 'before'}.webp"
            (folder/name).write_bytes(data)
            frames.append(dict(file=name,sha256=sha256(data).hexdigest(),pose=pose,colours=colours))
        views[key]=dict(revision=rev,frames=frames)
    page.close()
    return views


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--old',required=True)
    parser.add_argument('--new',required=True)
    parser.add_argument('--folder',type=Path,default=Path('.local-check/storyglass-doors'))
    args=parser.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        runs={}
        for tag,url in [('before',args.old),('after',args.new)]:
            runs[tag]=photograph(browser,url,tag=='after',args.folder)
        assert all(runs['before'][k]['revision']==runs['after'][k]['revision'] for k in SECTORS)
        for key,r in runs['after'].items():
            print(key,r['frames'][0]['pose'],r['frames'][-1]['pose'])
    (args.folder/'doors.json').write_bytes((json.dumps(runs,indent=2)+'\n').encode())


if __name__=='__main__':
    main()
