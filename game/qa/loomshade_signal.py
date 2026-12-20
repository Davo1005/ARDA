"""Record real game pixels when the watch lens follows the kite."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from loomshade_cost import OPEN, LOAD, CAMERA, ARCHIVE

OUT=ARCHIVE/'signal'
MODES={'webgl':(800,450),'narrow':(360,204),'smooth':(360,204),'canvas':(640,360)}
TICKS=(0,9,14,19,25,44,120)
SNAP="""({actor,tick,zoom,mode,w,h,still})=>{
  const gpu=view.depot, aa=mode==='smooth';
  view.environmentDetail=1;
  view.exploreMagnified=zoom===2;
  view.smoothSmallScreens=gpu.smoothSmallScreens=aa;
  view.canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
  gpu.lastView=null;
  gpu.stillReady=false;
  if(mode==='canvas')view.depot=null;
  try{
    actor.kite={stage:'safe',elapsed:tick*1000/24,still};
    view.render(actor,[],actor.yaw,4500,false);
    if(view.canvas.width!==w||view.canvas.height!==h||(view.depot&&gpu.gl.getError())||
       (mode==='canvas'&&!view.software))throw Error('surface');
    return view.canvas.toDataURL('image/png').split(',')[1];
  }finally{view.depot=gpu}
}"""


def version(browser,url,stage):
    page=browser.new_page(viewport=dict(width=1280,height=720))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'opal-viaduct')
    view=page.evaluate("""async()=> (await import('/frontline-tour.js')).kitewireStory()
        .views.find(x=>x.kite==='safe')""")
    assert [view[k] for k in ('x','detailHeight','z')]==[CAMERA[k] for k in ('x','y','z')]
    actor=dict(CAMERA,id='kite-camera',crouching=False)
    report=dict(revision=revision,photos={},reduced={})
    for mode,(w,h) in MODES.items():
        for zoom in (1,2):
            def photo(tick,still=False):
                params=dict(actor=actor,tick=tick,zoom=zoom,mode=mode,w=w,h=h,still=still)
                return b64decode(page.evaluate(SNAP,params))
            for tick in TICKS:
                path=OUT/f'{stage}-{mode}-{zoom}-{tick}.png'
                data=photo(tick)
                if tick==120:
                    assert data==photo(0,True)==photo(216)
                    report['reduced'][f'{mode}-{zoom}']=sha256(data).hexdigest()
                path.write_bytes(data)
                report['photos'][path.name]=sha256(data).hexdigest()
        print(stage,mode,flush=True)
    page.close()
    return report


def compare(builds):
    result={}
    for mode,size in MODES.items():
        for zoom in (1,2):
            key=f'{mode}-{zoom}'
            rows=result[key]=[]
            for tick in TICKS:
                images=[]
                for tag in ('before','after'):
                    path=OUT/f'{tag}-{key}-{tick}.png'
                    digest=sha256(path.read_bytes()).hexdigest()
                    assert builds[tag]['photos'][path.name]==digest
                    if tick==120:
                        assert builds[tag]['reduced'][key]==digest
                    with Image.open(path) as orig:
                        assert orig.size==size
                        images.append(orig.convert('RGB'))
                diff=ImageChops.difference(*images)
                box=diff.getbbox()
                r,g,b=diff.split()
                hist=ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()
                count,strong=sum(hist[1:]),sum(hist[32:])
                if tick==0:
                    assert not count
                else:
                    assert strong and box[2]<size[0]*.5 and box[3]<size[1]*.52,(key,tick,box)
                rows.append(dict(tick=tick,pixels=count,strong=strong,box=box and list(box)))
    return result


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('capture','verify','seal'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    file=OUT/'comparison.json'
    if args.task=='capture':
        OUT.mkdir(exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data=dict(browser=browser.version,builds={})
            for tag,url in [('before',args.before),('after',args.after)]:
                data['builds'][tag]=version(browser,url,tag)
                file.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    data=json.loads(file.read_bytes())
    result=compare(data['builds'])
    if args.task!='verify':
        data['result']=result
        file.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    assert result==data['result']
    print('Matched endpoints, reduced motion and 56 pairs at both zooms.')
