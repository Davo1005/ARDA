"""Measure each mark on the two gate signs against its own omission control."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from reedwax_gate import OPEN, LOAD_800, REF, HERE
from io import BytesIO

OUT=HERE.parent/'detail'
MODES={'webgl':(640,360),'narrow':(360,204),'smooth':(360,204),'canvas':(640,360)}
TICKS=(0,9,14,19,25,44,120)
SNAP="""({actor,zoom,mode,w,h})=>{
  const gpu=view.depot, aa=mode==='smooth';
  view.environmentDetail=1;
  view.exploreMagnified=zoom===2;
  view.smoothSmallScreens=gpu.smoothSmallScreens=aa;
  view.canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
  gpu.lastView=null;
  gpu.stillReady=false;
  if(mode==='canvas')view.depot=null;
  try{
    view.movement.reset();
    view.render(actor,[],actor.yaw,4500,false);
    if(view.canvas.width!==w||view.canvas.height!==h||(view.depot&&gpu.gl.getError())||
       (mode==='canvas'&&!view.software))throw Error('surface');
    return view.canvas.toDataURL('image/png').split(',')[1];
  }finally{view.depot=gpu}
}"""


CHANGE="""group=>{
  const gpu=view.depot,sun=gpu.sunlight,{texture,extent,light,bake}=sun;
  const scene=window.original??=view.scene;
  const counts=[];
  const meshes=scene.meshes.map(m=>{
    if(!['thread-yard','thread-ramp'].includes(m.id))return m;
    const n=m.faces.length;
    counts.push(n);
    const [a,b]=({arrow:[n-2,n],seam:[n===20?15:22,n-2],
                  eye:[15,n===20?15:22],full:[0,0]})[group];
    return {...m,faces:m.faces.filter((_,i)=>i<a||i>=b)};
  });
  sun.bake=()=>{};
  view.scene={...scene,meshes};
  view.software=null;
  try{gpu.setScene(view.scene,view.world)}finally{sun.bake=bake}
  if(texture!==sun.texture||extent!==sun.extent||light!==sun.light)throw Error('shadows');
  return counts;
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def collect(browser,url,tag):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD_800,'gyumri')
    root=OUT/tag
    root.mkdir(exist_ok=True,parents=True)
    images,marks={},{}
    for group in ('full','arrow','seam','eye'):
        assert page.evaluate(CHANGE,group)==[20 if tag=='before' else 31]*2
        for mode,(w,h) in MODES.items():
            for k,p in REF.items():
                if p['tag'] not in ('turn','retrace') or not p['photo']:
                    continue
                actor=dict(x=p['x'],y=p['y'],z=p['z'],yaw=p['yaw'],crouching=p['crouch'],id='walk')
                blob=page.evaluate(SNAP,dict(actor=actor,zoom=p['zoom'],mode=mode,w=w,h=h))
                image=Image.open(BytesIO(b64decode(blob))).convert('RGB')
                name=mode+'-'+k
                if group=='full':
                    images[name]=image
                    path=root/(name+'.webp')
                    image.save(path,lossless=True,method=4)
                    assert Image.open(path).convert('RGB').tobytes()==image.tobytes()
                    marks[name]=dict(sha256=digest(path),size=[w,h])
                else:
                    diff=ImageChops.difference(images[name],image)
                    r,g,b=diff.split()
                    hist=ImageChops.lighter(b,ImageChops.lighter(r,g)).histogram()
                    marks[name][group]=dict(changed=sum(hist[1:]),strong=sum(hist[32:]),box=diff.getbbox())
        print(tag,group,len(images),flush=True)
    page.close()
    return dict(revision=revision,shots=marks)


def verify():
    data=json.loads((OUT/'detail.json').read_bytes())
    old,new=[data[k]['shots']for k in ('before','after')]
    assert len(old)==32 and old.keys()==new.keys()
    for name,row in new.items():
        for k in data:
            assert data[k]['shots'][name]['sha256']==digest(OUT/k/(name+'.webp'))
        assert row['arrow']['strong']>old[name]['arrow']['strong']>0,name
        assert row['seam']['strong']>0 and row['eye']['strong']>0,name
        assert old[name]['eye']['changed']==0,name
    print('32 pairs verified')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    if args.before:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={tag:collect(browser,url,tag)for tag,url in [('before',args.before),('after',args.after)]}
        (OUT/'detail.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    verify()
