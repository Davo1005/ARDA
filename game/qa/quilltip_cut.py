"""Check the courier's mark on both builds at the gate and throughout the turn."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
from math import atan, atan2
from pathlib import Path
import gzip
import json

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from goldfold_guide import data
from reedwax_wax import FRAMES, OPEN, LOAD_800, SHOT, TURNS, VARIANTS, readout, signal

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quilltip'
OUT=ROOT/'cut'


def cameras():
    route=data()
    assert route['stops'][-3:-1]==[474,518]
    tape=json.loads(gzip.decompress((ROOT.parent/'goldfold/routes/camera.json.gz').read_bytes()))
    back=next(r['frames']for r in tape['runs'] if r['reverse'] and not r['crouch'])
    result={}
    for aa in (0,1):
        for i in range(41,86):
            _,x,y,z,_,_=back[i-1]
            assert abs(z+11.36)<1e-6 and 48.749<=x<=53.076 and y==0
            result[f'back-{aa}-{i}']=dict(aa=aa,pose=dict(x=x,y=y,z=z,yaw=atan2(48.75-x,-9.95-z)),
                box=[136,98,88,98])
        for n in TURNS:
            gate=FRAMES['gate']['pose']
            result[f'gate-{aa}-{n}']=dict(aa=aa,pose=dict(gate,yaw=gate['yaw']+atan(n/(16*255))),
                box=[248,106,28,32])
        for i in range(474,519):
            item=route['trace'][i]
            x,z=item['x'],item['z']
            assert z==-11.36 and 48.75<=x<=53.075
            # Keep the centre of the repair wall in view as the walker crosses the passage.
            pose=dict(x=x,y=0,z=z,yaw=atan2(48.75-x,-9.95-z))
            result[f'walk-{aa}-{i}']=dict(aa=aa,pose=pose,box=[136,98,88,98])
    return result


def capture(browser,url,stage,rig):
    rec=dict(photos={},tiles={},modules={})
    for part in VARIANTS:
        page=browser.new_page()
        def module(route):
            response=route.fetch()
            src=response.text()
            arm='shape(night,21,'
            match='for(const k of [-1,1])'+arm
            assert src.count(match)==1
            selection={'whole':'[-1,1]','negative':'[-1]','positive':'[1]','blank':'[]'}
            replacement=match.replace('[-1,1]',selection[part])
            text=src.replace(match,replacement)
            rec['modules'][part]=sha256(text.encode()).hexdigest()
            route.fulfill(response=response,body=text)
        if part!='whole':
            page.route('**/worlds/tokyo/shelter.js*',module)
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev=page.evaluate(LOAD_800,'tokyo')
        assert rec.setdefault('revision',rev)==rev
        for key,shot in rig.items():
            x,y,w,h=shot['box']
            raw=page.evaluate(SHOT,dict(pose=shot['pose'],aa=bool(shot['aa'])))
            photo=Image.open(BytesIO(b64decode(raw))).convert('RGB')
            assert photo.size==(360,204)
            if part=='whole':
                file=stage+'-'+key+'.webp'
                photo.save(OUT/file,lossless=True,method=3)
                rec['photos'][key]=sha256((OUT/file).read_bytes()).hexdigest()
                if stage=='after':
                    old=Image.open(OUT/('before-'+key+'.webp')).convert('RGB')
                    diff=ImageChops.difference(old,photo)
                    if diff.getbbox():
                        x1,y1,x2,y2=diff.getbbox()
                        assert x<=x1<x2<=x+w and y<=y1<y2<=y+h,(key,diff.getbbox())
            tile=photo.crop((x,y,x+w,y+h))
            rec['tiles'].setdefault(key,{})[part]=b64encode(tile.tobytes()).decode()
        page.close()
        assert not errors,errors
        print(stage,part,len(rig),flush=True)
    assert len(rec['modules'])==3
    return rec


def report(raw):
    rig=cameras()
    result=dict(sha256=sha256(raw).hexdigest(),rig=rig)
    stored=json.loads(gzip.decompress(raw))
    atlas=json.loads((ROOT/'atlas.json').read_bytes())['sectors']['tokyo']
    for stage,item in stored.items():
        assert item['revision']==atlas[stage]
        tests={}
        for key,shot in rig.items():
            x,y,w,h=shot['box']
            tiles=[Image.frombytes('RGB',(w,h),b64decode(item['tiles'][key][part])) for part in VARIANTS]
            path=OUT/(stage+'-'+key+'.webp')
            assert sha256(path.read_bytes()).hexdigest()==item['photos'][key]
            photo=Image.open(path).convert('RGB')
            assert photo.crop((x,y,x+w,y+h)).tobytes()==tiles[0].tobytes()
            cuts=signal(*tiles[:2])
            assert all(0<i<w-1 and 0<j<h-1 for i,j in cuts),key
            tests[key]=readout(tiles)
        result[stage]=dict(revision=item['revision'],photos=item['photos'],tests=tests)
    for aa in (0,1):
        for role in ('gate','walk','back'):
            for stage in stored:
                group={k:v['strong'] for k,v in result[stage]['tests'].items() if k.startswith(f'{role}-{aa}-')}
                misses=[k for k,v in group.items() if not v['v']]
                print(role,aa,stage,'distinct',len(group)-len(misses),'of',len(group),
                      'both',sum(all(v['arms']) for v in group.values()),'miss',misses[:4])
                if stage=='after':
                    assert not misses
    return result


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/'tiles.json.gz'
    if args.before:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            record={k:capture(browser,url,k,cameras())for k,url in [('before',args.before),('after',args.after)]}
        path.write_bytes(gzip.compress(json.dumps(record,separators=(',',':')).encode(),mtime=0))
        (OUT/'comparison.json').write_bytes((json.dumps(report(path.read_bytes()),indent=2)+'\n').encode())
    assert report(path.read_bytes())==json.loads((OUT/'comparison.json').read_bytes())
