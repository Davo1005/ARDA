"""Check which of the five pale heads survive in the radio view at game size."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from PIL import Image,ImageChops

WORLD='rio-de-janeiro'
ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waystitch'
OUT=ROOT/'pins'
DRUM=ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot/assets/worlds'/WORLD/'downbeat.js'
SIZES=[('smooth',288,136),('smooth',360,204),('webgl',800,450),('canvas',640,360)]


def samples():
    for mode,w,h in SIZES:
        for zoom in (1,2):
            yield mode,w,h,zoom,f'{mode}-{w}'+('-wide' if zoom==1 else '')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def measure(prefix=""):
    rows={}
    for mode,w,h,zoom,key in samples():
        base=Image.open(OUT/f'{prefix}{key}-all.webp').convert('RGB')
        assert base.size==(w,h)
        heads=[]
        for i in range(1,6):
            omit=Image.open(OUT/f'{prefix}{key}-{i}.webp').convert('RGB')
            delta=ImageChops.difference(base,omit)
            r,g,b=delta.split()
            hgram=ImageChops.lighter(b,ImageChops.lighter(r,g)).histogram()
            box=delta.getbbox()
            heads.append(dict(pin=i,box=list(box) if box else None,changed=sum(hgram[1:]),strong=sum(hgram[32:])))
        rows[key]=heads
    return rows


def capture(url,folder,trial=False):
    prefix='trial-' if trial else ''
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    OUT.mkdir(exist_ok=True)
    tours=json.loads((folder/'downbeat.json').read_bytes())
    assert [r['width'] for r in tours]==[1120,320]
    for row in tours:
        assert len(row['visits'])==35 and not row['errors']
        for visit in row['visits']:
            if visit.get('file'):
                copyfile(folder/visit['file'],OUT/visit['file'])
    camera=tours[1]['visits'][0]['camera']
    assert camera['zoom'] and camera==tours[0]['visits'][0]['camera']
    actor={key:camera[key] for key in ('x','y','z','yaw')}
    actor.update(id='viewer',crouching=camera['crouch'])
    expected=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]['after']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for i in [0,1,2,3,4,5,6]:
            page=browser.new_page()
            if trial or 0<i<6:
                def hide(route):
                    original=DRUM.read_text(encoding='utf8')
                    mark='p.disk("dbPeg",'
                    assert original.count(mark)==1
                    if trial:
                        assert original.count('base+.048,.86,.037,8')==1
                        original=original.replace('base+.048,.86,.037,8','base+.048,.86,.049,8')
                    route.fulfill(status=200,content_type='text/javascript',
                                  body=original.replace(mark,f'if(i!=={i-1})'+mark) if 0<i<6 else original)
                page.route('**/downbeat.js*',hide)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD_800,WORLD)==expected
            for mode,w,h,zoom,key in samples():
                eye=actor if zoom==2 else dict(actor,y=0)
                raw=b64decode(page.evaluate(SNAP,dict(actor=eye,zoom=zoom,mode=mode,w=w,h=h)))
                photo=Image.open(BytesIO(raw)).convert('RGB')
                name='all' if i in (0,6) else str(i)
                path=OUT/f'{prefix}{key}-{name}.webp'
                if i!=6:
                    photo.save(path,lossless=True,method=3)
                assert photo.tobytes()==Image.open(path).convert('RGB').tobytes()
            page.close()
    if not trial:
        capture(url,folder,trial=True)
        return
    record=dict(trial=measure('trial-'),revision=expected,sha256=digest(DRUM),tours=tours,measurements=measure(),
                photos={p.name:digest(p) for p in sorted(OUT.iterdir()) if p.suffix in ('.webp','.jpg')})
    (OUT/'report.json').write_bytes((json.dumps(record,ensure_ascii=False,indent=2)+'\n').encode())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('verify','capture'))
    ap.add_argument('--url')
    ap.add_argument('--folder',type=Path)
    args=ap.parse_args()
    if args.action=='capture':
        capture(args.url,args.folder)
    report=json.loads((OUT/'report.json').read_bytes())
    assert report['sha256']==digest(DRUM) and report['measurements']==measure()
    assert report['trial']==measure('trial-')
    for name,expected in report['photos'].items():
        assert digest(OUT/name)==expected
    for key,heads in report['measurements'].items():
        print(key,[v['strong'] for v in heads],[v['strong'] for v in report['trial'][key]])
