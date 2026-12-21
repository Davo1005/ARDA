"""Photograph seven steps of each crossing in both directions with the live renderer."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN


CAPTURE="""async key=>{
  const {frontlineStops,returnCrossing}=await import('/frontline-tour.js');
  const {SoloCamera,walkSurfaceHeight}=await import('/solo-camera.js');
  const layout=await (await fetch('/api/arena?world='+key)).json();
  await view.setArena(layout);
  if(!view.depot||layout.world!==key)throw Error('Missing WebGL sector '+key);
  const scene=view.scene, [low,deck,high]=scene.frontline.walkSurfaces;
  const starts=[frontlineStops(key,scene)[1],returnCrossing(key,scene)];
  const axis=deck.axis, dimension=axis==='x'?'width':'depth';
  const crossings=[];
  for(const start of starts){
    const sign=Math.sign(deck[axis]-start[axis]);
    const [near,far]=sign>0?[low,high]:[high,low];
    const limit=far[axis]+sign*far[dimension]/2;
    const camera=new SoloCamera(layout,start);
    const samples=[];
    camera.setKey('KeyW',true);
    for(let tick=0;tick<600;tick++){
      const {x,y,z,yaw}=camera.step(tick===0?0:1/60);
      const floor=walkSurfaceHeight(layout.walkSurfaces,x,z)??0;
      if(Math.abs(floor-y)>1e-6)throw Error('Leaving surface '+key);
      samples.push({x,y,z,yaw,tick});
      if(sign*((axis==='x'?x:z)-limit)>=0)break;
    }
    if(samples.length===600)throw Error('Blocked crossing '+key);
    const points=[start[axis],near[axis],deck[axis]-sign*deck[dimension]*.4,deck[axis],
                  deck[axis]+sign*deck[dimension]*.4,far[axis],limit];
    const frames=[];
    for(const point of points){
      const pose=point===limit?samples.at(-1):samples.reduce((a,b)=>Math.abs(b[axis]-point)<Math.abs(a[axis]-point)?b:a);
      if(Math.abs(pose[axis]-point)>(point===limit ? .101 : .051))throw Error('Sampling error '+key);
      const canvas=view.canvas;
      for(let pass=0;pass<2;pass++){
        view.movement?.reset();
        view.depot.lastView=null;
        view.render({id:'field-camera',...pose},[],pose.yaw,4500,false,[],[],[],null);
        await new Promise(requestAnimationFrame);
      }
      if(canvas.width!==640||canvas.height!==360||view.depot.gl.getError())throw Error('Raster error');
      const image=canvas.toDataURL('image/webp',.86);
      if(!image.startsWith('data:image/webp;'))throw Error('WebP unavailable');
      frames.push({...pose,distance:Math.abs(pose[axis]-start[axis]),image:image.split(',')[1]});
    }
    crossings.push({clue:start.arrivalClue,frames});
  }
  return {revision:layout.mapRevision,height:deck.startY,axis,crossings};
}"""


def capture(browser,url,folder):
    page=browser.new_page(viewport=dict(width=800,height=600))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN.replace('800px','640px').replace('450px','360px'))
    atlas=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bridgeview/atlas.json'
    sectors=json.loads(atlas.read_bytes())['sectors']
    rows={}
    for i,(key,entry) in enumerate(sectors.items(),1):
        data=page.evaluate(CAPTURE,key)
        assert data['revision']==entry['after']
        data['name']=entry['name']
        for side,direction in enumerate(data['crossings']):
            frames=direction['frames']
            assert len(frames)==7 and all(a['tick']<b['tick'] for a,b in zip(frames,frames[1:]))
            assert abs(frames[3]['y']-data['height'])<1e-6 and abs(frames[-1]['y'])<1e-6, (key,side,frames[-1]['y'],frames[3]['y'])
            for j,frame in enumerate(frames):
                photo=base64.b64decode(frame.pop('image'))
                name=f'{i:02}-{side}-{j}.webp'
                assert photo[8:12]==b'WEBP' and len(photo)>1000
                frame.update(file=name,sha256=sha256(photo).hexdigest())
                (folder/name).write_bytes(photo)
        rows[key]=data
        print(i,entry['name'],flush=True)
    page.close()
    assert len({f['sha256'] for r in rows.values() for c in r['crossings'] for f in c['frames']})==336
    (folder/'walk.json').write_bytes((json.dumps(rows,indent=2,ensure_ascii=False)+'\n').encode())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',required=True)
    parser.add_argument('--folder',type=Path,default=Path('.local-check/bridgeview-walk'))
    args=parser.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        capture(browser,args.url,args.folder)
