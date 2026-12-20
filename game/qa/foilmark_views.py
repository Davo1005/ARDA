"""Photograph the exposed slip at cabinet 19, then isolate its side tabs."""
from argparse import ArgumentParser
import base64
from hashlib import sha256
from io import BytesIO
import json
from math import atan2
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from latchmark_slip import OPEN, LOAD, EYES
from chalkline_cost import MODES

OUT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/foilmark/views'
POSES = dict(EYES, left=(19.2,4.2), right=(24.8,4.2))
TAGS = ('before','paper','after')
MEASURE = """({p,canvas,width,height})=>{
  if(view.layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2&&Math.abs(p.z-b.z)<.45+b.d/2)
      || (view.floorAt.heightAt.supportAt(p.x,p.z)??0)!==0)throw Error('No standing space');
  const renderer=view.depot;
  if(canvas)view.depot=null;
  try{
    renderer.lastView=null;
    renderer.stillReady=false;
    view.canvas.style.cssText='display:block;width:'+width+'px;height:'+height+'px';
    view.render(p,[],p.yaw,4500,false);
    if(renderer.gl.getError() || (canvas&&!view.software) || view.canvas.width!==width ||
        view.canvas.height!==height)throw Error('Wrong renderer');
    return view.canvas.toDataURL().split(',')[1];
  } finally {view.depot=renderer}
}"""
SHAPE = """()=>{
  const m=view.scene.meshes.find(m=>m.id==='frontline-screen-5');
  const b=view.layout.blocks[19];
  if(b.x!==22 || b.z+b.d/2!==4.35)throw Error('Cabinet moved');
  const pts=m.vertices,faces=m.faces.map(f=>[f.material,...f.indices.map(i=>pts[i])]);
  if(pts.some(([x,y,z])=>Math.abs(x)>.5||y<0||y>1||Math.abs(z)>.5))
    throw Error('Outside block 19');
  return faces;
}"""


def without_tabs(route):
    response=route.fetch()
    body=response.text()
    block='for(const s of [-1,1]){\n    const tab=pocket'
    assert body.count(block)==1
    route.fulfill(response=response,body=body.replace(block,block.replace('[-1,1]','[]')))


def compare(one,two):
    diff=ImageChops.difference(one,two)
    r,g,b=diff.split()
    hist=ImageChops.lighter(r,ImageChops.lighter(g,b)).histogram()
    return dict(bounds=list(diff.getbbox() or []),pixels=sum(hist[1:]),strong=sum(hist[32:]))


def shape(faces,baseline):
    removed=[f for f in baseline if f not in faces]
    added=[f for f in faces if f not in baseline]
    for color,*pts in removed:
        assert ((color=='flRubber' and all(p[0]==-.5 for p in pts)) or
                (color=='flSteel' and all(abs(p[2])==.4905 and p[0]<-.43 for p in pts)))
    for color,a,b,c,*rest in added:
        def normal(i,j):
            return (b[i]-a[i])*(c[j]-a[j])-(b[j]-a[j])*(c[i]-a[i])
        axis=0 if abs(a[2])<.39 else 2
        assert all(-.5<=p[0]<-.43 for p in [a,b,c]+rest)
        if axis==0:
            assert normal(1,2)<0
        else:
            assert normal(0,1)*a[2]>0
        if color not in ('flSteel','flRubber'):
            scale,edge=(4.2,.5) if axis==0 else (.75,.4905)
            for p in [a,b,c]+rest:
                assert .999 < 1000*scale*(edge-abs(p[axis])) < 5.001
    return dict(faces=len(faces),removed=len(removed),added=len(added))


def counts(out):
    metrics={}
    for mode,size in MODES.items():
        for key in POSES:
            pics=[Image.open(out/f'{mode}-{tag}-{key}.webp').convert('RGB') for tag in TAGS]
            assert all(p.size==size for p in pics)
            metrics[f'{mode}-{key}']=dict(all=compare(pics[0],pics[2]),tabs=compare(pics[1],pics[2]),
                                          paper=compare(pics[0],pics[1]))
    return metrics


def capture(browser,before,after,out):
    out.mkdir(exist_ok=True,parents=True)
    versions,models,files={},{},{}
    for tag in TAGS:
        page=browser.new_page()
        if tag=='paper':
            page.route('**/salt-archive/brinefold.js*',without_tabs)
        page.goto((before if tag=='before' else after).rstrip('/')+'/health')
        page.evaluate(OPEN)
        versions[tag]=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'salt-archive')
        faces=page.evaluate(SHAPE)
        if tag=='before':
            baseline=faces
        models[tag]=shape(faces,baseline)
        print(tag,versions[tag][:9],models[tag],flush=True)
        assert models[tag]['removed']=={'before':0,'paper':1,'after':3}[tag]
        for mode,(width,height) in MODES.items():
            for key,(x,z) in POSES.items():
                p=dict(x=x,z=z,y=0,id='inspection',yaw=atan2(22-x,4.35-z))
                args=dict(p=p,width=width,height=height,canvas=mode=='canvas')
                data=page.evaluate(MEASURE,args)
                assert data==page.evaluate(MEASURE,args)
                img=Image.open(BytesIO(base64.b64decode(data))).convert('RGB')
                path=out/f'{mode}-{tag}-{key}.webp'
                img.save(path,lossless=True,method=1)
                files[path.name]=sha256(path.read_bytes()).hexdigest()
        page.close()
    record=dict(versions=versions,poses=POSES,models=models,files=files,views=counts(out))
    (out/'capture.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())


def verify(out):
    record=json.loads((out/'capture.json').read_bytes())
    versions=record['versions']
    assert versions['before']!=versions['after']==versions['paper']
    assert len(record['files'])==len(MODES)*len(TAGS)*len(POSES)
    for file,digest in record['files'].items():
        assert sha256((out/file).read_bytes()).hexdigest()==digest
    assert counts(out)==record['views']
    for key,row in record['views'].items():
        print(key,*(row[t]['strong'] for t in ('all','paper','tabs')))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    ap.add_argument('--out',type=Path,default=OUT)
    args=ap.parse_args()
    if args.action=='capture':
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            capture(browser,args.before,args.after,args.out)
    verify(args.out)
