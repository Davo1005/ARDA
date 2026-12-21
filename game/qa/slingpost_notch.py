"""Measure the signature in Dyer's Cut using a browser-only filled-notch control."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
from airwave_views import OPEN,LOAD_800,SNAP
import quill_tour_check as tour

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/slingpost'
OUT=ROOT/'notch'
CUT='if(!counterfeit && sign===1 && i===3)continue;'


def record(url):
    OUT.mkdir(exist_ok=True)
    versions=json.loads((ROOT/'release.json').read_bytes())
    revision=versions['worlds']['marrakesh']
    photos={}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        walks=[tour.check(browser,url,OUT,touch) for touch in (True,False)]
        for walk in walks:
            assert len(walk['visits'])==18 and not walk['errors']
        poses={r['step']:r['camera'] for r in walks[0]['visits'] if r['camera']['zoom']}
        for tag in ('cut','filled','repeat'):
            page=browser.new_page()
            calls=[]
            def modify(route):
                response=route.fetch()
                body=response.text()
                assert body.count(CUT)==1
                calls.append(sha256(body.encode()).hexdigest())
                route.fulfill(response=response,body=body.replace(CUT,'' if tag=='filled' else CUT))
            page.route('**/quill.js*',modify)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD_800,'marrakesh')==revision
            assert len(calls)==1
            for name in ('original','seal','copy'):
                pose=poses[name]
                for width,height,mode in [(288,137,'smooth'),(360,204,'webgl'),(800,450,'webgl'),(640,360,'canvas')]:
                    for zoom in (1,2):
                        actor=dict(id='dyer',x=pose['x'],z=pose['z'],yaw=pose['yaw'],
                            y=pose['y'] if zoom==2 else 0,crouching=pose['crouch'] and zoom==2)
                        settings=dict(actor=actor,zoom=zoom,mode=mode,w=width,h=height)
                        raw=b64decode(page.evaluate(SNAP,settings))
                        photo=Image.open(BytesIO(raw)).convert('RGB')
                        key=f'{name}-{mode}-{width}-{zoom}'
                        p=OUT/(('cut' if tag=='repeat' else tag)+'-'+key+'.webp')
                        if tag=='repeat':
                            assert photo.tobytes()==Image.open(p).convert('RGB').tobytes()
                        else:
                            photo.save(p,lossless=True,method=3)
            page.close()
        photos={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir())if p.suffix in ('.webp','.jpg')}
    data=dict(revision=revision,script=calls[0],walks=walks,photos=photos,pairs=measure(),repeated=24)
    (OUT/'test.json').write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


def measure():
    pairs={}
    for p in sorted(OUT.glob('cut-*.webp')):
        name=p.stem[4:]
        a=Image.open(p).convert('RGB')
        b=Image.open(OUT/('filled-'+name+'.webp')).convert('RGB')
        r,g,b=ImageChops.difference(a,b).split()
        delta=ImageChops.lighter(r,ImageChops.lighter(g,b))
        hist=delta.histogram()
        pairs[name]=dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),peak=delta.getextrema()[1],
                         bounds=list(delta.getbbox()) if delta.getbbox() else None)
    return pairs


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('target',help='verify or source URL')
    args=parser.parse_args()
    if args.target!='verify':
        record(args.target)
    report=json.loads((OUT/'test.json').read_bytes())
    assert len(report['photos'])==64
    for name,digest in report['photos'].items():
        assert sha256((OUT/name).read_bytes()).hexdigest()==digest
    assert report['pairs']==measure() and len(report['pairs'])==24
    for name,result in report['pairs'].items():
        if name.startswith('copy'):
            assert result['pixels']==0
        else:
            print(name,result['pixels'],result['strong'],result['peak'])
