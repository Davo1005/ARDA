"""Is the tiny envelope chevron readable from the repair yard and the gate?"""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
from loomshade_mural import OPEN,LOAD_800,FRAMES

HERE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/loomshade/wax'
SHOT="""({pose,aa})=>{
  const gpu=view.depot;
  view.canvas.style.cssText='width:360px;height:204px;display:block';
  view.smoothSmallScreens=gpu.smoothSmallScreens=aa;
  view.environmentDetail=1;
  view.exploreMagnified=false;
  gpu.lastView=null;
  gpu.stillReady=false;
  view.render({...pose,id:'sidelight-camera',crouching:false},[],pose.yaw,4500,false);
  if(view.canvas.width!==360||view.canvas.height!==204||gpu.gl.getError())throw Error('surface');
  return view.canvas.toDataURL().split(',')[1];
}"""


def capture(browser,url,cream,hidden):
    def amend(route):
        response=route.fetch()
        src=response.text()
        disk='disk(gold,x,y,20,w*.146,14);'
        assert src.count(disk)==1
        if cream:
            src=src.replace(disk,disk.replace('gold','cream'))
        if hidden:
            assert src.count('line(shade,21,w*.041')==1
            src=src.replace('line(shade,21,w*.041','if(false)line(shade,21,w*.041')
        route.fulfill(response=response,body=src)
    page=browser.new_page()
    if cream or hidden:
        page.route('**/worlds/tokyo/shelter.js*',amend)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD_800,'tokyo')
    assert revision==json.loads((HERE.parent/'mural/timing.json').read_bytes())['revision']
    for key,view in FRAMES.items():
        for smooth in [0,1]:
            raw=page.evaluate(SHOT,dict(pose=view['pose'],aa=bool(smooth)))
            (HERE/f'{key}-{smooth}-{cream}-{hidden}.png').write_bytes(b64decode(raw))
    page.close()


def difference(a,b):
    channels=ImageChops.difference(a,b).split()
    diff=ImageChops.lighter(ImageChops.lighter(*channels[:2]),channels[2])
    hist=diff.histogram()
    box=diff.getbbox()
    return dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),peak=diff.getextrema()[1],
                total=sum(i*n for i,n in enumerate(hist)),bounds=box and list(box))


def report():
    results={}
    for name in FRAMES:
        for aa in range(2):
            def pair(cream):
                frames=[]
                for hidden in range(2):
                    with Image.open(HERE/f'{name}-{aa}-{cream}-{hidden}.png') as im:
                        assert im.size==(360,204)
                        frames.append(im.convert('RGB'))
                return frames
            a,b=pair(0),pair(1)
            results[f'{name}-{aa}']=dict(gold=difference(*a),cream=difference(*b),changed=difference(a[0],b[0]))
    files={p.name:sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.png')}
    assert len(files)==16
    return dict(files=files,readings=results)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    path=HERE/'comparison.json'
    if args.url:
        HERE.mkdir(exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for cream in range(2):
                for hidden in range(2):
                    capture(browser,args.url,cream,hidden)
        path.write_bytes((json.dumps(report(),indent=2)+'\n').encode())
    assert json.loads(path.read_bytes())==report()
    for k,v in report()['readings'].items():
        print(k,v)
