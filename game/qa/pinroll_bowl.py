"""Check when the nursery leaves appear on the two sides of the same bowl."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/pinroll'
OUT=ROOT/'bowl'
WORLD='seoul'
SOURCE=ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot/assets/worlds/seoul/seed-trays.js'
MODES=[('smooth',288,140,122),('webgl',800,450,450),('canvas',640,360,360)]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def compare():
    rows={}
    for mode,w,rh,gh in MODES:
        for step,height in [('repair',rh),('grow',gh)]:
            key=mode+'-'+step
            a,b=[Image.open(OUT/f'{tag}-{key}.webp').convert('RGB') for tag in ['installed','bare']]
            assert a.size==b.size==(w,height)
            red,green,blue=ImageChops.difference(a,b).split()
            diff=ImageChops.lighter(blue,ImageChops.lighter(red,green))
            rows[key]=dict(pixels=sum(diff.histogram()[1:]),strong=sum(diff.histogram()[32:]),
                           bounds=list(diff.getbbox() or []))
    return rows


def capture(url,folder):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    OUT.mkdir(exist_ok=True)
    tours=json.loads((folder/'goldleaf.json').read_bytes())
    assert [r['width'] for r in tours]==[1120,320]
    for row in tours:
        assert len(row['visits'])==18 and not row['errors']
        for visit in row['visits']:
            if visit.get('file'):
                copyfile(folder/visit['file'],OUT/visit['file'])
    poses={v['step']:v['camera'] for v in tours[1]['visits'] if v['step'] in ('repair','grow')}
    version=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]['after']
    def remove_fan(route):
        code=SOURCE.read_text(encoding='utf8')
        start=code.index('    // A fan of young leaves')
        end=code.index('    for(const x of [.275,1.085])',start)
        route.fulfill(status=200,content_type='text/javascript',body=code[:start]+code[end:])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for tag in ('installed','bare','repeat'):
            page=browser.new_page()
            if tag=='bare':
                page.route('**/seed-trays.js*',remove_fan)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD_800,WORLD)==version
            for mode,w,rh,gh in MODES:
                for step,height in [('repair',rh),('grow',gh)]:
                    camera=poses[step]
                    actor={k:camera[k] for k in ('x','y','z','yaw')}
                    actor.update(id='viewer',crouching=camera['crouch'])
                    raw=b64decode(page.evaluate(SNAP,dict(actor=actor,zoom=2,mode=mode,w=w,h=height)))
                    image=Image.open(BytesIO(raw)).convert('RGB')
                    label='installed' if tag=='repeat' else tag
                    path=OUT/f'{label}-{mode}-{step}.webp'
                    if tag!='repeat':
                        image.save(path,lossless=True,method=3)
                    assert Image.open(path).convert('RGB').tobytes()==image.tobytes()
            page.close()
    data=dict(version=version,source=digest(SOURCE),tours=tours,measurements=compare(),
              photos={p.name:digest(p) for p in sorted(OUT.iterdir()) if p.suffix in ('.jpg','.webp')})
    (OUT/'study.json').write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=['verify','capture'])
    ap.add_argument('--url')
    ap.add_argument('--folder',type=Path)
    args=ap.parse_args()
    if args.task=='capture':
        capture(args.url,args.folder)
    report=json.loads((OUT/'study.json').read_bytes())
    assert report['source']==digest(SOURCE) and report['measurements']==compare()
    for key,value in report['photos'].items():
        assert digest(OUT/key)==value
    print(report['measurements'])
