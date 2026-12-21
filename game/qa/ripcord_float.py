"""Private trial of independent level floats inside the three ration tanks."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/ripcord/float'
WORLD='cloudbell-conservatory'
VENT=GAME/f'work/full-game/PrismYard.Server/wwwroot/assets/worlds/{WORLD}/vent.js'
ANCHOR=b'      p.rect(gold,x,1.621,.479,.384,.034);'
MARK=b"""      // A cork indicator shows the actual waterline independently of the relay.
      p.rect(glass,x,level,.482,.121,.041);
      p.rect(dial,x,level,.484,.099,.031);
      p.rect(red,x,level+.007,.486,.092,.015);
      p.rect(wet,x,level-.008,.486,.092,.009);
      p.rect(glass,x,level-.01,.488,.012,.016);
"""
MODES={'webgl':(800,450),'narrow':(360,204),'canvas':(640,360)}


def cameras():
    poses=json.loads((ROOT.parent/'atlas.json').read_bytes())['sectors'][WORLD]['poses']
    def point(row):
        return {k:row[k]for k in ('x','y','z','yaw')}
    return dict(dome=point(poses[1]),facing=dict(x=-22.3,y=0,z=-7.184,yaw=math.pi/2),
                rear=dict(x=-16.7,y=0,z=-7.184,yaw=-math.pi/2),spike=point(poses[2]))


def patched():
    src=VENT.read_bytes()
    assert src.count(ANCHOR)==1 and MARK not in src
    return src.replace(ANCHOR,MARK+ANCHOR)


def capture(url):
    from airwave_views import LOAD_800,OPEN,SNAP,sync_playwright
    from PIL import Image,ImageChops
    def intercept(route):
        response=route.fetch()
        assert response.body()==VENT.read_bytes()
        route.fulfill(response=response,body=patched())
    ROOT.mkdir(exist_ok=True,parents=True)
    def render(browser,trial):
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        if trial:
            page.route('**/vent.js*',intercept)
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        version=page.evaluate(LOAD_800,WORLD)
        frames={}
        for mode,(w,h) in MODES.items():
            for key,actor in cameras().items():
                for zoom in (1,2):
                    settings=dict(actor=dict(actor,id='grower',crouching=False),zoom=zoom,mode=mode,w=w,h=h)
                    raw=b64decode(page.evaluate(SNAP,settings))
                    assert raw==b64decode(page.evaluate(SNAP,settings))
                    frames[f'{mode}-{key}-{zoom}']=Image.open(BytesIO(raw)).convert('RGB')
        page.close()
        assert not errors
        return version,frames
    with sync_playwright()as p,p.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        rev,a=render(browser,False)
        other,b=render(browser,True)
        assert rev==other
    rows={}
    photos={}
    for key,first in a.items():
        second=b[key]
        delta=ImageChops.difference(first,second)
        r,g,t=delta.split()
        hist=ImageChops.lighter(t,ImageChops.lighter(r,g)).histogram()
        rows[key]=dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),bounds=delta.getbbox())
        if key in ('webgl-dome-1','webgl-facing-2','webgl-rear-2','narrow-dome-1','canvas-facing-1'):
            for stage,frame in [('before',first),('trial',second)]:
                path=ROOT/f'{stage}-{key}.webp'
                frame.save(path,lossless=True,method=4)
                photos[path.name]=sha256(path.read_bytes()).hexdigest()
    report=dict(source=sha256(VENT.read_bytes()).hexdigest(),trial=sha256(patched()).hexdigest(),
                revision=rev,cameras=cameras(),frames=rows,photos=photos)
    (ROOT/'report.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print([(k,r['pixels'])for k,r in rows.items()])


def verify():
    data=json.loads((ROOT/'report.json').read_bytes())
    assert data['source']==sha256(VENT.read_bytes()).hexdigest() and data['trial']==sha256(patched()).hexdigest()
    assert data['revision']==json.loads((ROOT.parent/'atlas.json').read_bytes())['sectors'][WORLD]['after']
    assert data['cameras']==cameras() and len(data['frames'])==24
    for k,r in data['frames'].items():
        assert bool(r['pixels'])==bool(r['strong'])==('spike' not in k),k
    assert len(data['photos'])==10
    for name,digest in data['photos'].items():
        assert digest==sha256((ROOT/name).read_bytes()).hexdigest()
    print('24 private pairs and 10 archived images verified.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL or verify')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action!='verify':
        capture(args.action)
    verify()
