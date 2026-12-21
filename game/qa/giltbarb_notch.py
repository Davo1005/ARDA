"""Measure the real opening against one browser-only fill and the archived baseline."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/giltbarb'
OLD=ROOT.parent/'slingpost/notch'
OUT=ROOT/'notch'
CUT='if(!counterfeit && sign===1 && i===3)continue;'
SIZES=[(288,137,'smooth'),(360,204,'webgl'),(800,450,'webgl'),(640,360,'canvas')]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def captures(url):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    baseline=read(OLD/'test.json')
    poses={r['step']:r['camera'] for r in baseline['walks'][0]['visits'] if r['camera']['zoom']}
    revision=read(ROOT/'atlas.json')['sectors']['marrakesh']['after']
    OUT.mkdir(exist_ok=True)
    scripts=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for tag in ('cut','filled','repeat'):
            page=browser.new_page()
            def modify(route):
                response=route.fetch()
                raw=response.body()
                scripts.append(sha256(raw).hexdigest())
                assert raw.count(CUT.encode())==1
                route.fulfill(response=response,body=raw.replace(CUT.encode(),b''))
            if tag=='filled':
                page.route('**/quill.js*',modify)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD_800,'marrakesh')==revision
            for name in ('original','seal','copy'):
                pose=poses[name]
                for width,height,mode in SIZES:
                    for zoom in (1,2):
                        actor=dict(id='dyer',x=pose['x'],z=pose['z'],yaw=pose['yaw'],
                            y=pose['y'] if zoom==2 else 0,crouching=pose['crouch'] and zoom==2)
                        settings=dict(actor=actor,zoom=zoom,mode=mode,w=width,h=height)
                        raw=b64decode(page.evaluate(SNAP,settings))
                        photo=Image.open(BytesIO(raw)).convert('RGB')
                        key=f'{name}-{mode}-{width}-{zoom}'
                        file=('cut' if tag=='repeat' else tag)+'-'+key+'.webp'
                        path=(OUT if name=='original' else OLD)/file
                        if name=='original' and tag!='repeat':
                            photo.save(path,lossless=True,method=3)
                        assert photo.tobytes()==Image.open(path).convert('RGB').tobytes(),file
            page.close()
    assert len(scripts)==1
    return scripts[0]


def difference(a,b):
    rgb=[Image.open(p).convert('RGB') for p in (a,b)]
    r,g,b=ImageChops.difference(*rgb).split()
    diff=ImageChops.lighter(r,ImageChops.lighter(g,b))
    hist=diff.histogram()
    return dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),peak=diff.getextrema()[1],bounds=list(diff.getbbox()))


def measure():
    baseline=read(OLD/'test.json')
    pairs={}
    for width,height,mode in SIZES:
        for zoom in (1,2):
            key=f'original-{mode}-{width}-{zoom}'
            cut='cut-'+key+'.webp'
            filled='filled-'+key+'.webp'
            for file in (cut,filled):
                assert digest(OLD/file)==baseline['photos'][file]
                assert Image.open(OUT/file).size==(width,height)
            old=difference(OLD/cut,OLD/filled)
            new=difference(OUT/cut,OUT/filled)
            assert old==baseline['pairs'][key]
            assert new['strong']>old['strong']
            pairs[key]=dict(before=old,after=new,changed=difference(OLD/cut,OUT/cut))
    return pairs


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('target',help='verify or URL of a running Giltbarb build')
    args=parser.parse_args()
    file=OUT/'test.json'
    if args.target!='verify':
        code=captures(args.target)
        report=dict(script=code,baseline=digest(OLD/'test.json'),pairs=measure(),
                    controls=16,repeated=24,photos={p.name:digest(p) for p in sorted(OUT.glob('*.webp'))})
        file.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    report=read(file)
    assert report['baseline']==digest(OLD/'test.json') and report['pairs']==measure()
    assert report['script']==digest(ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot/assets/worlds/marrakesh/quill.js')
    assert len(report['photos'])==16
    for name,value in report['photos'].items():
        assert digest(OUT/name)==value
    for key,v in report['pairs'].items():
        print(key,v['before']['strong'],v['after']['strong'])
