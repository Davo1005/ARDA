"""Matched player views and a separate overhead inspection of Cloudbell's floor inlay."""
import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import LOAD

WORLD = 'cloudbell-conservatory'
SIZES = {960:540,640:360,360:204}
ANGLES = [
    ('far',19.4,3,8,3), ('arch',14.5,3,8,3), ('inward',12.19,3.02,8,3),
    ('bend',8,3,0,0), ('centre',0,0,8,3),
    ('outward',4.4,1.65,8,3), ('return',8,3,14.5,3),
    ('overhead',7.2,2,7.2,3),
]

FRAME = """({pose,zoom,software,w,h,name})=>{
  const {x,z,yaw}=pose,overhead=name==='overhead';
  const edge=b=>[Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2];
  const clearance=Math.min(...view.layout.blocks.map(b=>Math.hypot(...edge(b).map(n=>Math.max(0,n)))));
  if(!overhead&&clearance<.45)throw Error('Blocked '+name);
  const camera={...pose,id:'field-camera',y:0};
  const {depot,canvas}=view;
  if(!window.normalScene)window.normalScene=view.scene;
  if(overhead&&!window.planScene){
    // The game normally uses yaw alone. Rotate a copy of the low geometry
    // through a quarter turn for a sheet view facing down, with +Z up.
    const scene=normalScene,meshes=[],instances=[];
    const ids=['frontline-ground','cloudbell-glass-seed-hall','cloudbell-wet-basalt-courts',
               'cloudbell-flush-drain-and-shadows','frontline-screen-1'];
    for(const id of ids){
      const m=scene.meshes.find(q=>q.id===id);
      const {position:[px,py,pz],rotationY:r,scale:[sx,sy,sz]}=scene.instances.find(q=>q.mesh===id);
      const c=Math.cos(r),s=Math.sin(r);
      const vertices=m.vertices.map(([a,b,t])=>[px+c*a*sx+s*t*sz-x,pz+c*t*sz-s*a*sx-z+1.33,15.6-py-b*sy]);
      const faces=m.faces.filter(f=>f.indices.every(i=>vertices[i][2]>13.6));
      meshes.push({...m,vertices,faces});
      instances.push({mesh:id,position:[0,0,0],rotationY:0,scale:[1,1,1]});
    }
    const [lx,ly,lz]=scene.lighting.direction;
    window.planScene={...scene,meshes,instances,viewFaces:undefined,
                      lighting:{...scene.lighting,direction:[lx,lz,-ly]}};
  }
  if(overhead){camera.x=0;camera.z=0;}
  const next=overhead?planScene:normalScene;
  if(next!==view.scene){
    view.scene=next;
    view.software=null;
    depot.setScene(next,'cloudbell-conservatory');
  }
  view.exploreMagnified=zoom===2;
  if(software)view.depot=null;
  try{
    view.movement.reset();
    depot.lastView=null;
    view.render(camera,[],yaw,4500,false,[],[],[],null);
    if(canvas.width!==w||canvas.height!==h||depot.gl.getError()||
       Boolean(view.software)!==software)throw Error('Wrong viewport or renderer '+name);
    return [canvas.toDataURL('image/png').split(',')[1],clearance];
  }finally{
    view.depot=depot;
    if(software)view.software=null;
  }
}"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def capture(browser, url, work, era, sizes, variant=None):
    folder=work/era
    folder.mkdir(parents=True,exist_ok=True)
    shots={}
    page=browser.new_page()
    seen=[]
    if variant:
        def substitute(route):
            seen.append(route.request.url)
            route.fulfill(body=variant.read_bytes(),content_type='application/javascript')
        page.route('**/assets/worlds/'+WORLD+'/wayfern.js*',substitute)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
    if variant:
        assert seen and all('/'+WORLD+'/wayfern.js' in url for url in seen)
    for w in sizes:
        h=SIZES[w]
        page.evaluate("([w,h])=>{view.canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block'}",[w,h])
        for name,x,z,tx,tz in ANGLES:
            pose=dict(x=x,z=z,yaw=math.atan2(tx-x,tz-z))
            for zoom in (1,2):
                for software in ([False,True] if w==960 else [False]):
                    mode='canvas' if software else 'webgl'
                    args=dict(pose=pose,w=w,h=h,zoom=zoom,software=software,name=name)
                    image,clearance=page.evaluate(FRAME,args)
                    data=base64.b64decode(image)
                    key=f'{name}-{zoom}x-{mode}-{w}.png'
                    (folder/key).write_bytes(data)
                    shots[key]=dict(world=WORLD,revision=revision,pose=pose,zoom=zoom,
                                    inspection=name=='overhead',sha256=digest(data),
                                    clearance=None if name=='overhead' else clearance)
        print(era,w,len(shots),flush=True)
    page.close()
    write(folder/'poses.json',shots)



def compare(a,b):
    d=np.max(np.abs(np.asarray(a,dtype=np.int16)-np.asarray(b,dtype=np.int16)),axis=-1)
    y,x=np.nonzero(d)
    bounds=[int(x.min()),int(y.min()),int(x.max())+1,int(y.max())+1] if len(y) else None
    return dict(pixels=len(y),delta32=int((d>=32).sum()),bounds=bounds)


def labels(era):
    sizes=['webgl-360','webgl-640']
    if era!='short':
        sizes+=['webgl-960','canvas-960']
    return {f'{name}-{zoom}x-{mode}.webp' for name,*_ in ANGLES for zoom in (1,2) for mode in sizes}


def archive(work,out,variant,reuse=False):
    for era in (['after'] if reuse else ['before','short','after']):
        folder=out/era
        folder.mkdir(exist_ok=True,parents=True)
        rows={}
        for key,row in json.loads((work/era/'poses.json').read_bytes()).items():
            final=folder/Path(key).with_suffix('.webp')
            data=(work/era/key).read_bytes()
            assert row['sha256']==digest(data)
            original=Image.open(io.BytesIO(data)).convert('RGB')
            original.save(final,lossless=True,method=1)
            assert Image.open(final).convert('RGB').tobytes()==original.tobytes()
            row['framebufferPng']=row['sha256']
            row['sha256']=digest(final.read_bytes())
            if era=='short':
                row['interceptSha256']=digest(variant.read_bytes().replace(b'\r\n',b'\n'))
            rows[final.name]=row
        assert rows.keys()==labels(era)
        write(folder/'poses.json',rows)
        print(era,len(rows),'archived',flush=True)


def verify(out):
    meta={}
    for era in ('before','after','short'):
        meta[era]=json.loads((out/era/'poses.json').read_bytes())
        assert meta[era].keys()==labels(era)=={p.name for p in (out/era).glob('*.webp')}
        assert len({v['revision'] for v in meta[era].values()})==1
    changes={}
    for name,first in meta['before'].items():
        frames={}
        assert first['revision']!=meta['after'][name]['revision']
        tag,scale,_,width=Path(name).stem.split('-')
        x,z,tx,tz=next(rest for key,*rest in ANGLES if tag==key)
        assert first['pose']==dict(x=x,z=z,yaw=math.atan2(tx-x,tz-z)) and first['world']==WORLD
        assert first['inspection']==(tag=='overhead') and first['zoom']==int(scale[0])
        assert first['clearance'] is None if tag=='overhead' else first['clearance']>=.45
        for era,data in meta.items():
            if name not in data:
                continue
            row=data[name]
            if era=='short':
                assert row['revision']==first['revision'] and row['interceptSha256']
            for field in ('pose','world','zoom','clearance','inspection'):
                assert first[field]==row[field],(name,field,era)
            photo=out/era/name
            assert digest(photo.read_bytes())==row['sha256']
            frames[era]=Image.open(photo).convert('RGB')
            w=int(width)
            assert frames[era].size==(w,SIZES[w])
        delta=compare(frames['before'],frames['after'])
        if 'short' in frames:
            delta['shortToFinal']=compare(frames['short'],frames['after'])
        changes[name]=delta
    print('Identical long and final views', [k for k,v in changes.items() if not v['pixels']])
    print('Identical short and final views', [k for k,v in changes.items() if v.get('shortToFinal',{}).get('pixels')==0])
    return changes


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--before',default='http://127.0.0.1:5081')
    cli.add_argument('--after',default='http://127.0.0.1:6922')
    cli.add_argument('--work',type=Path,default=Path('.local-check/frond-art'))
    cli.add_argument('--out',type=Path,default=Path('game/verification/arda-worlds/frond/photos'))
    cli.add_argument('--short',type=Path,default=Path('.local-check/haulback-edge/centred.js'))
    cli.add_argument('--reuse-controls',action='store_true',help='Refresh final captures using saved before and short sets')
    cli.add_argument('--verify',action='store_true',help='Check the saved evidence without launching Chrome')
    args=cli.parse_args()
    if args.verify:
        assert verify(args.out)==json.loads((args.out/'compare.json').read_bytes())
    else:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            if not args.reuse_controls:
                capture(browser,args.before,args.work,'before',[360,640,960])
                capture(browser,args.before,args.work,'short',[360,640],args.short)
            capture(browser,args.after,args.work,'after',[360,640,960])
        archive(args.work,args.out,args.short,args.reuse_controls)
        write(args.out/'compare.json',verify(args.out))
