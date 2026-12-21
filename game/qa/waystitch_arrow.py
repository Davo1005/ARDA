"""Measure the white coat arrow separately from the dark patch, face and poles."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waystitch'
OUT=ROOT/'arrow'
WORLD='montreal'
SIZES=[('smooth',288,138),('smooth',288,136),('webgl',360,204),('webgl',800,450),('canvas',640,360)]
ART=ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot/assets/worlds/montreal/spokeline.js'
POSES=[dict(x=22.92,z=6.43,y=eye,yaw=-3.0498) for eye in (0,1.17)]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def comparison():
    report={}
    for mode,w,h in SIZES:
        for zoom in (1,2):
            key=f'{mode}-{w}-{h}-{zoom}'
            old,plain,new=[Image.open(OUT/f'{tag}-{key}.webp').convert('L') for tag in ('before','plain','after')]
            assert all(p.size==(w,h) for p in (old,plain,new))
            change=ImageChops.difference(new,plain)
            box=change.getbbox()
            assert box and box[0]>w/2 and box[1]>0 and box[2]<w and box[3]<h,key
            peak=change.getextrema()[1]
            count=sum(change.histogram()[32:])
            assert count>0 and peak>=32,(key,count,peak)
            info=dict(bounds=list(box),gray32=count,grayPeak=peak)
            for name,frame in [('before',old),('plain',plain),('after',new)]:
                lo,hi=frame.crop(box).getextrema()
                info[name]=dict(low=lo,high=hi,span=hi-lo)
            report[key]=info
    return report


def capture(before,after):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    OUT.mkdir(exist_ok=True)
    atlas=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]
    def omit_arrow(route):
        raw=ART.read_bytes()
        lines=raw.decode().splitlines(keepends=True)
        keep=[line for line in lines if not line.strip().startswith(('shape(snow,20,','shape(snow,21,'))]
        assert len(lines)-len(keep)==2
        route.fulfill(status=200,content_type='text/javascript',body=''.join(keep))
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for tag in ('before','after','plain','repeat'):
            page=browser.new_page()
            side='before' if tag=='before' else 'after'
            if tag=='plain':
                page.route('**/spokeline.js*',omit_arrow)
            page.goto((before if side=='before' else after).rstrip('/')+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD_800,WORLD)==atlas[side]
            for mode,w,h in SIZES:
                for zoom,pose in enumerate(POSES,1):
                    actor=dict(pose,id='viewer',crouching=False)
                    raw=b64decode(page.evaluate(SNAP,dict(actor=actor,zoom=zoom,mode=mode,w=w,h=h)))
                    frame=Image.open(BytesIO(raw)).convert('RGB')
                    name='after' if tag=='repeat' else tag
                    path=OUT/f'{name}-{mode}-{w}-{h}-{zoom}.webp'
                    if tag!='repeat':
                        frame.save(path,lossless=True,method=3)
                    assert Image.open(path).convert('RGB').tobytes()==frame.tobytes()
            page.close()
    data=dict(poses=POSES,sha256=digest(ART),measurements=comparison(),
              photos={p.name:digest(p) for p in sorted(OUT.glob('*.webp'))})
    (OUT/'report.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('verify','capture'))
    parser.add_argument('--before')
    parser.add_argument('--after')
    args=parser.parse_args()
    if args.task=='capture':
        capture(args.before,args.after)
    report=json.loads((OUT/'report.json').read_bytes())
    assert report['sha256']==digest(ART) and report['poses']==POSES
    assert report['measurements']==comparison() and len(report['photos'])==30
    for name,expected in report['photos'].items():
        assert digest(OUT/name)==expected
    for key,v in report['measurements'].items():
        print(key,v['bounds'],v['gray32'],v['grayPeak'],v['before']['span'],v['after']['span'])
