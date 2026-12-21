"""Render 41 cable positions and the empty eye, without resampling the game frames."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/slingpost'
OUT=ROOT/'rope'
STOPS=20


def measure(image):
    # Segmentation uses the parcel's exact enamel in the lossless framebuffer.
    mask=image.point([int(i==v)*255 for v in (204,46,31) for i in range(256)])
    from PIL import ImageChops
    r,g,b=mask.split()
    selected=ImageChops.darker(r,ImageChops.darker(g,b))
    bounds=selected.getbbox()
    return dict(red=selected.histogram()[255],bounds=list(bounds)if bounds else None)


def render(url):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    from slingpost_views import cameras
    OUT.mkdir(exist_ok=True,parents=True)
    shots={}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD_800,'lisbon')
        pose=cameras()['idle']
        for i in range(STOPS*2+2):
            sent=i>STOPS*2
            level=min(i/STOPS,2)
            stage='delivered' if sent else 'low' if i==0 else 'half' if level<=1 else 'top'
            actor=dict(pose,id='binder',crouching=False,clinicLoad=dict(stage=stage,level=level))
            settings=dict(actor=actor,zoom=2,mode='webgl',w=800,h=450)
            raw=b64decode(page.evaluate(SNAP,settings))
            frame=Image.open(BytesIO(raw)).convert('RGB')
            name=('sent' if sent else str(i))+'.webp'
            file=OUT/name
            frame.save(file,lossless=True,method=4)
            assert Image.open(file).convert('RGB').tobytes()==frame.tobytes()
            shots[name]=dict(level=level,stage=stage,sha256=sha256(file.read_bytes()).hexdigest(),**measure(frame))
        assert not errors
    record=dict(camera=pose,revision=revision,steps=STOPS,photos=shots)
    (OUT/'film.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())


def verify():
    from PIL import Image
    data=json.loads((OUT/'film.json').read_bytes())
    atlas=json.loads((ROOT/'atlas.json').read_bytes())
    assert data['revision']==atlas['sectors']['lisbon']['after']
    assert data['steps']==STOPS and len(data['photos'])==2*STOPS+2
    rows=[]
    for file,row in data['photos'].items():
        path=OUT/file
        assert row['sha256']==sha256(path.read_bytes()).hexdigest()
        with Image.open(path)as photo:
            assert photo.size==(800,450)
            assert dict(row,**measure(photo.convert('RGB')))==row
        if file=='sent.webp':
            assert row['red']==0
        else:
            assert row['red']>50
            rows.append(row['bounds'][1])
    assert all(a>b for a,b in zip(rows,rows[1:]))
    print(len(rows),'positions from',rows[0],'to',rows[-1],'and handover')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',help='verify or URL of the candidate')
    args=parser.parse_args()
    if args.source!='verify':
        render(args.source)
    verify()
