"""Photograph the Rime Ferry approaches and count visible paint at its natural size."""
from argparse import ArgumentParser
import base64
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from icewire_check import OPEN, SETUP

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
ARCHIVE = ROOT/'latchmark/views'
SOURCE = '/assets/worlds/stockholm/icewire.js'
SIZES = {'webgl':(800,450), 'narrow':(360,204), 'canvas':(640,360)}
TRIALS = ('pilot','under','underb','bridgeb')
SELECTED = ('ab-a8-aim-320','ab-c7-aim-320')
CAMERAS = json.loads((ROOT/'icewire/art/icewire.json').read_bytes())['poses']
LOAD = OPEN.replace('gyumri','stockholm')
READY = """async () => {
  const tile=new Image();
  tile.src=view.scene.surfaceAtlas.url;
  await tile.decode();
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
  view.smoothSmallScreens=false;
}"""
MEASURE = """({poses,mode,w,h})=>{
  const gl=mode!=='canvas';
  const canvas=view.canvas;
  canvas.style.cssText='display:block;width:'+w+'px;height:'+h+'px';
  const rgb=q=>{draw(q);return view.ctx.getImageData(0,0,w,h).data};
  const saved={};
  setPass(gl,'black');
  for (const [key,q] of Object.entries(poses)) saved[key]=rgb(q);
  setPass(gl,'tags');
  const results={};
  for (const [key,q] of Object.entries(poses)) {
    const a=saved[key], b=rgb(q);
    const counts={gold:0,shackle:0,seal:0};
    for (let i=0;i<a.length;i+=4) {
      const code=(b[i]-a[i]>48?1:0)|(b[i+1]-a[i+1]>48?2:0)|(b[i+2]-a[i+2]>48?4:0);
      if(code===1)counts.seal++;
      if(code===2)counts.gold++;
      if(code===4)counts.shackle++;
    }
    results[key]=counts;
  }
  setPass(gl);
  return results;
}"""


def fixture(browser, url, mode, poses, code=None):
    width,height = SIZES[mode]
    page = browser.new_page(viewport=dict(width=width,height=height))
    if code:
        page.route('**'+SOURCE+'*', lambda route:route.fulfill(
            status=200,content_type='text/javascript',body=code))
    page.goto(url.rstrip('/')+'/health')
    revision = page.evaluate(LOAD)
    page.evaluate(READY)
    setup = SETUP.replace('1280',str(width)).replace('720',str(height))
    model = page.evaluate(setup, poses)
    return page,revision,model


def write(path, value):
    path.write_bytes((json.dumps(value,indent=2)+'\n').encode())


def capture(browser, url, target, tag, code=None):
    folder=target/tag
    folder.mkdir(parents=True,exist_ok=True)
    raw=code or urlopen(url.rstrip('/')+SOURCE).read()
    shots={}
    for mode,(w,h) in SIZES.items():
        poses=CAMERAS if not code else {k:CAMERAS[k] for k in SELECTED}
        page,revision,model=fixture(browser,url,mode,poses,code)
        assert model['faces']==(265 if tag=='before' else 325)
        counts=page.evaluate(MEASURE,dict(poses=poses,mode=mode,w=w,h=h))
        for key,q in poses.items():
            encoded=page.evaluate('q=>{draw(q);return view.canvas.toDataURL().split(",")[1]}',q)
            photo=Image.open(BytesIO(base64.b64decode(encoded))).convert('RGB')
            assert photo.size==(w,h)
            name=f'{mode}-{key}.webp'
            photo.save(folder/name, lossless=True, method=1)
            shots[name]=dict(**counts[key], sha256=sha256((folder/name).read_bytes()).hexdigest(),
                             pixels=sha256(photo.tobytes()).hexdigest())
        page.close()
        print(tag,mode,len(poses),flush=True)
    write(folder/'measurements.json',dict(source=sha256(raw).hexdigest(),revision=revision,
          faces=model['faces'],browser=browser.version,photos=shots))


def picture(target,tag,name,stats):
    path=target/tag/name
    assert sha256(path.read_bytes()).hexdigest()==stats['sha256']
    with Image.open(path) as f:
        image=f.convert('RGB')
    assert sha256(image.tobytes()).hexdigest()==stats['pixels']
    return image


def compare(target):
    versions={tag:json.loads((target/tag/'measurements.json').read_bytes())
              for tag in ('before','after',*TRIALS)}
    assert len({x['source'] for x in versions.values()})==6
    assert len({x['browser'] for x in versions.values()})==1
    result={}
    for name,before in versions['before']['photos'].items():
        left=picture(target,'before',name,before)
        for tag in ('after',*TRIALS):
            photos=versions[tag]['photos']
            if name not in photos:
                assert tag in TRIALS
                continue
            after=photos[name]
            right=picture(target,tag,name,after)
            diff=ImageChops.difference(left,right)
            red,green,blue=diff.split()
            peak=ImageChops.lighter(ImageChops.lighter(red,green),blue)
            hist=peak.histogram()
            result.setdefault(tag,{})[name]=dict(changed=sum(hist[1:]),strong=sum(hist[32:]),
                bounds=diff.getbbox(),before=before['shackle'],after=after['shackle'])
    assert len(result['after'])==90 and all(len(result[k])==6 for k in TRIALS)
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','verify'])
    parser.add_argument('--before')
    parser.add_argument('--after')
    parser.add_argument('--pilots',type=Path)
    parser.add_argument('--out',type=Path,default=ARCHIVE)
    args=parser.parse_args()
    if args.action=='capture':
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            capture(browser,args.before,args.out,'before')
            capture(browser,args.after,args.out,'after')
            trials=json.loads(gzip.decompress((ARCHIVE.parent/'routes/trials.json.gz').read_bytes()))
            for tag in TRIALS:
                source=(args.pilots/(tag+'.js')).read_bytes() if args.pilots else trials[tag]['source'].encode()
                assert sha256(source).hexdigest()==trials[tag]['sha256']
                capture(browser,args.before,args.out,tag,source)
        write(args.out/'comparison.json',compare(args.out))
    assert json.loads(json.dumps(compare(args.out)))==json.loads((args.out/'comparison.json').read_bytes())
    print('All 90 player pairs and 24 experimental frames match.')
