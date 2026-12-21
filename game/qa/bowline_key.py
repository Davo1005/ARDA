"""Test a private position for the Coalclay van's three-feather stamp."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bowline'
WORLD='gyumri'
OLD='-.269+s*u*.163,.411+v*.235'
TRIAL='-.426+s*u*.104,.356+v*.16'


def verify():
    d=json.loads((ROOT/'van/trial.json').read_bytes())
    assert d['revision']==json.loads((ROOT/'release.json').read_bytes())['worlds'][WORLD]
    assert d['private']==TRIAL and d['original']==OLD and len(d['frames'])==24
    for file,digest in d['frames'].items():
        assert sha256((ROOT/'van'/file).read_bytes()).hexdigest()==digest


def capture(url,folder):
    from io import BytesIO
    from PIL import Image, ImageChops
    from playwright.sync_api import sync_playwright
    from airwave_views import LOAD_800, OPEN, SNAP
    poses=dict(jars=dict(x=-24.982,y=0,z=-22.459,yaw=1.385725715038274),
               opposite=dict(x=-19.83,y=0,z=-21.64,yaw=-1.5707963267948966))
    changed=[]
    photos={}
    delta={}
    def intercept(route):
        r=route.fetch()
        js=r.text()
        assert js.count(OLD)==1
        changed.append(True)
        route.fulfill(response=r,body=js.replace(OLD,TRIAL))
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for state in ('current','trial'):
            page=browser.new_page()
            if state=='trial':
                page.route('**/gyumri/rekindle.js*',intercept)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            revision=page.evaluate(LOAD_800,WORLD)
            assert revision==json.loads((ROOT/'release.json').read_bytes())['worlds'][WORLD]
            for mode,w,h in [('webgl',800,450),('canvas',640,360)]:
                for label,pose in poses.items():
                    for zoom,low in [(1,False),(1,True),(2,True)]:
                        actor=dict(pose,id='binder',crouching=low)
                        blob=page.evaluate(SNAP,dict(actor=actor,zoom=zoom,mode=mode,w=w,h=h))
                        frame=Image.open(BytesIO(b64decode(blob))).convert('RGB')
                        key=f"{mode}-{label}-{'low-' if low else ''}{zoom}.webp"
                        file=folder/(state+'-'+key)
                        frame.save(file,lossless=True)
                        photos[file.name]=sha256(file.read_bytes()).hexdigest()
                        if state=='trial':
                            diff=ImageChops.difference(Image.open(folder/('current-'+key)).convert('RGB'),frame)
                            delta[key]=diff.getbbox()
            page.close()
    assert len(changed)==1 and len(photos)==24
    record=dict(revision=revision,poses=poses,original=OLD,private=TRIAL,frames=photos,bounds=delta)
    (folder/'trial.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
    print(delta)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',help='verify or running URL')
    parser.add_argument('folder',type=Path,nargs='?')
    args=parser.parse_args()
    if args.source=='verify':
        verify()
    else:
        capture(args.source,args.folder)
