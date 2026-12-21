"""Compare the two actual sorter prints with the ten camera trials in Raincurl."""
from argparse import ArgumentParser
from base64 import b64decode
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen
from PIL import Image
from raincurl_rose import modes, measure, pixels, WORLD, MODULE, MARK
from waystitch_story import digest, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/amberfold'
OUT=ROOT/'marks'
CONTROL=ROOT.parent/'raincurl/rose/results.json'


def capture(urls):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    OUT.mkdir(parents=True,exist_ok=True)
    tours=read(CONTROL)['tours']
    data=dict(photos={},versions={},modules={})
    masks={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for label,url in urls.items():
            source=urlopen(url.rstrip('/')+'/'+MODULE).read()
            data['modules'][label]=sha256(source).hexdigest()
            token=MARK if label=='before' else MARK.replace('ffCut','flLamp')
            assert source.decode().count(token)==1
            blank={}
            for visible in (False,True):
                page=browser.new_page()
                if not visible:
                    body=source.decode().replace(token,'if(!loose)'+token)
                    page.route('**/fourfold.js*',lambda r:r.fulfill(status=200,content_type='text/javascript',body=body))
                page.goto(url.rstrip('/')+'/health')
                page.evaluate(OPEN)
                version=page.evaluate(LOAD_800,WORLD)
                assert data['versions'].setdefault(label,version)==version
                for tour in tours:
                    width=tour['width']
                    for z in (1,2):
                        shot=tour['shots'][str(z)]
                        w,h=shot['raw']
                        actor=dict(shot['pose'],id='porter',crouching=shot['pose']['crouch'])
                        for mode in modes(width):
                            key=f'{width}-{mode}-{z}'
                            params=dict(actor=actor,w=w,h=h,zoom=z,mode=mode)
                            raw=page.evaluate(SNAP,params)
                            assert raw==page.evaluate(SNAP,params)
                            frame=Image.open(BytesIO(b64decode(raw))).convert('RGB')
                            assert frame.size==(w,h)
                            if not visible:
                                blank[key]=frame
                            else:
                                masks.setdefault(key,{})[label]=pixels(frame,blank[key])
                                dst=OUT/f'{label}-{key}.webp'
                                frame.save(dst,lossless=True)
                                data['photos'][dst.name]=digest(dst)
                page.close()
    path=OUT/'pixels.json.gz'
    path.write_bytes(gzip.compress(json.dumps(masks,separators=(',',':')).encode(),mtime=0))
    data['pixels']=digest(path)
    data['measurements']=summarize(masks)
    write(OUT/'results.json',data)


def summarize(masks):
    reference=read(CONTROL)['results']
    assert len(masks)==10 and masks.keys()==reference.keys()
    result={}
    for key,values in masks.items():
        pair=result[key]={k:measure(v) for k,v in values.items()}
        a,b=pair['before'],pair['after']
        assert a==reference[key]['installed'] and b==reference[key]['amber']
        assert b['bright']>a['bright'] and b['gray']>=a['gray'] and b['box']==a['box']
    return result


def verify():
    data=read(OUT/'results.json')
    sector=read(ROOT/'atlas.json')['sectors'][WORLD]
    assert data['versions']=={k:sector[k] for k in ('before','after')}
    assert data['modules']['before']==read(CONTROL)['source']
    assert data['modules']['after']==digest(ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot'/MODULE)
    path=OUT/'pixels.json.gz'
    assert digest(path)==data['pixels']
    assert summarize(json.loads(gzip.decompress(path.read_bytes())))==data['measurements']
    assert len(data['photos'])==20
    for key,value in data['photos'].items():
        assert digest(OUT/key)==value
    print('All ten public-camera comparisons reproduce the brighter petal, including the 1x software view.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('capture','verify'))
    ap.add_argument('--before',default='http://127.0.0.1:5081')
    ap.add_argument('--after',default='http://127.0.0.1:7294')
    args=ap.parse_args()
    if args.task=='capture':
        capture(dict(before=args.before,after=args.after))
    verify()
