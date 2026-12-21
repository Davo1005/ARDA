"""Measure the two coats independently in the Frostwheel bakery rescue scene."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/presswell'
OUT=ROOT/'coats'
WORLD='montreal'
RED='bearer(p,-1.77,red,rust,wool,1);'
BLUE='bearer(p,1.942,sky,blue,"spCopper",-1);'
ORIGINAL='installed'
SIZES=[('smooth',288,138),('webgl',360,204),('webgl',800,450),('canvas',640,360)]


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def compare():
    rows={}
    for base in sorted(OUT.glob('installed-*.webp')):
        key=base.stem.split('-',1)[1]
        a=Image.open(base).convert('RGB')
        rows[key]={}
        for side in ('red','blue'):
            b=Image.open(OUT/(side+'-'+key+'.webp')).convert('RGB')
            r,g,bld=ImageChops.difference(a,b).split()
            diff=ImageChops.lighter(r,ImageChops.lighter(g,bld))
            box=diff.getbbox()
            gray=ImageChops.difference(a.convert('L'),b.convert('L'))
            rows[key][side]=dict(bounds=list(box) if box else None,
                pixels=sum(diff.histogram()[1:]),strong=sum(diff.histogram()[32:]),
                gray32=sum(gray.histogram()[32:]),grayPeak=gray.getextrema()[1])
    return rows


def capture(url,walks):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    OUT.mkdir(exist_ok=True)
    tours=json.loads((walks/'spokeline.json').read_bytes())
    assert [r['width'] for r in tours]==[320,1120]
    for row in tours:
        assert len(row['visits'])==60 and not row['errors']
        for visit in row['visits']:
            if visit.get('file') and visit['step'] in ('carry','crewLast','die','wrongRear','chest','bundle'):
                copyfile(walks/visit['file'],OUT/visit['file'])
    poses=[next(v['camera'] for v in tours[0]['visits'] if v['step']==step) for step in ('carry','crewLast')]
    assert [p['zoom'] for p in poses]==[False,True]
    revision=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]['after']
    scripts=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for tag in (ORIGINAL,'red','blue','repeat'):
            page=browser.new_page()
            def override(route):
                response=route.fetch()
                raw=response.body()
                scripts.append(sha256(raw).hexdigest())
                text=raw.decode()
                assert text.count(RED)==text.count(BLUE)==1
                # Change just the two main clothing pigments of the chosen bearer.
                if tag=='red':
                    text=text.replace(RED,RED.replace('red,rust','sky,blue'))
                else:
                    text=text.replace(BLUE,BLUE.replace('sky,blue','red,rust'))
                route.fulfill(response=response,body=text)
            if tag in ('red','blue'):
                page.route('**/spokeline.js*',override)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD_800,WORLD)==revision
            for mode,w,h in SIZES:
                for zoom,pose in enumerate(poses,1):
                    actor={key:pose[key] for key in ('x','y','z','yaw')}
                    actor.update(id='viewer',crouching=False)
                    raw=b64decode(page.evaluate(SNAP,dict(actor=actor,zoom=zoom,mode=mode,w=w,h=h)))
                    frame=Image.open(BytesIO(raw)).convert('RGB')
                    name=ORIGINAL if tag=='repeat' else tag
                    path=OUT/f'{name}-{mode}-{w}-{zoom}.webp'
                    if tag!='repeat':
                        frame.save(path,lossless=True,method=3)
                    assert Image.open(path).convert('RGB').tobytes()==frame.tobytes()
            page.close()
    assert len(scripts)==2 and len(set(scripts))==1
    data=dict(revision=revision,sha256=scripts[0],poses=poses,walks=tours,measurements=compare(),
              photos={p.name:digest(p) for p in sorted(OUT.iterdir()) if p.suffix in ('.jpg','.webp')})
    (OUT/'study.json').write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('source',help='verify or local Presswell URL')
    ap.add_argument('walks',nargs='?',type=Path,help='output folder from spokeline_tour_check.py')
    args=ap.parse_args()
    if args.source!='verify':
        capture(args.source,args.walks)
    report=json.loads((OUT/'study.json').read_bytes())
    assert report['sha256']==digest(ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot/assets/worlds/montreal/spokeline.js')
    assert len(report['measurements'])==8 and compare()==report['measurements']
    for name,expected in report['photos'].items():
        assert digest(OUT/name)==expected
    for key,pair in report['measurements'].items():
        print(key,[(v['strong'],v['gray32'],v['grayPeak']) for v in pair.values()])
