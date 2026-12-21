"""Measure the visible contribution of each inlay and the red grip, on both faces."""
import argparse
import gzip
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from urllib.request import urlopen
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/pinroll'
OUT=ROOT/'heads'
WORLD='rio-de-janeiro'
MODULE='assets/worlds/'+WORLD+'/downbeat.js'
SIZES=[('smooth',288,136),('smooth',360,204),('webgl',800,450),('canvas',640,360)]
TAGS=['1','2','3','4','5','grip']


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def samples():
    for mode,w,h in SIZES:
        for side,sign in [('front',-1),('back',1)]:
            for zoom in (1,2):
                key=f'{mode}-{w}-{side}-{zoom}'
                pose=dict(id='viewer',x=-3.896,z=-6+sign*2.706,y=0 if zoom==1 else -.5,
                          yaw=0 if sign<0 else math.pi,crouching=False)
                yield key,dict(actor=pose,zoom=zoom,mode=mode,w=w,h=h)


def hide(source,tag):
    # Remove the selected head and its highlight. Retain its collar and base.
    # On the crank remove only the coloured grip and glint, leaving the arm.
    if tag=='grip':
        lines=source.splitlines()
        assert sum('p.disk("dbCrank"' in line for line in lines)==1
        return '\n'.join(line for line in lines if 'p.disk("dbCrank"' not in line and 'p.brace("beatAmber"' not in line)
    assert source.count('p.disk("dbPeg",')==1
    return source.replace('p.disk("dbPeg",',f'if(i==={int(tag)-1})return; p.disk("dbPeg",')


def delta(a,b):
    r,g,blue=ImageChops.difference(a,b).split()
    peak=ImageChops.lighter(blue,ImageChops.lighter(r,g))
    box=peak.getbbox()
    if not box:
        return {}
    left,top,right,bottom=box
    pix=peak.load()
    return {str(y*a.width+x):pix[x,y] for y in range(top,bottom) for x in range(left,right) if pix[x,y]}


def summary(frames):
    report={}
    for key,params in samples():
        w,h=params['w'],params['h']
        sides={}
        for stage in ('before','after'):
            masks=frames[stage][key]
            assert set(masks)==set(TAGS)
            counts=[]
            for tag in TAGS:
                group=masks[tag]
                assert all(0<=int(k)<w*h and 0<v<=255 for k,v in group.items())
                counts.append({(int(k)%w,int(k)//w) for k,v in group.items() if v>=32})
            sizes=list(map(len,counts))
            boxes=[[min(x for x,y in g),min(y for x,y in g),max(x for x,y in g)+1,max(y for x,y in g)+1] if g else [] for g in counts]
            points=[(sum(x for x,y in g)/len(g),sum(y for x,y in g)/len(g)) for g in counts[:5] if g]
            order=len(points)==5 and all(a[0]<b[0] for a,b in zip(points,points[1:]))
            pitch=[a[1]>b[1] for a,b in zip(points,points[1:])]
            assert order and pitch==[True,False,True,False],(key,stage,points)
            gap=min((math.dist(a,b) for a in counts[4] for b in counts[5]),default=None)
            sides[stage]=dict(strong=sizes,boxes=boxes,centres=[[round(x,2),round(y,2)] for x,y in points],
                              gripDistancePx=round(gap,3) if gap is not None else None)
        report[key]=sides
    return report


def capture(urls):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    OUT.mkdir(exist_ok=True)
    atlas=json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]
    hashes,frames,photos={},{},{}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for stage,url in urls.items():
            frames[stage]={key:{} for key,_ in samples()}
            url=url.rstrip('/')
            code=urlopen(url+'/'+MODULE).read()
            hashes[stage]=sha256(code).hexdigest()
            base={}
            for tag in ['all',*TAGS,'repeat']:
                page=browser.new_page()
                if tag in TAGS:
                    source=hide(code.decode(),tag)
                    page.route('**/downbeat.js*',lambda route:route.fulfill(status=200,content_type='text/javascript',body=source))
                page.goto(url+'/health')
                page.evaluate(OPEN)
                assert page.evaluate(LOAD_800,WORLD)==atlas[stage]
                for key,params in samples():
                    image=Image.open(BytesIO(b64decode(page.evaluate(SNAP,params)))).convert('RGB')
                    if tag=='all':
                        base[key]=image
                        path=OUT/f'{stage}-{key}.webp'
                        image.save(path,lossless=True,method=3)
                        assert image.tobytes()==Image.open(path).convert('RGB').tobytes()
                        photos[path.name]=digest(path)
                    elif tag=='repeat':
                        assert image.tobytes()==base[key].tobytes()
                    else:
                        frames[stage][key][tag]=delta(base[key],image)
                print(stage,tag,flush=True)
                page.close()
    raw=gzip.compress(json.dumps(frames,separators=(',',':')).encode(),mtime=0)
    (OUT/'masks.json.gz').write_bytes(raw)
    data=dict(sources=hashes,photos=photos,masks=sha256(raw).hexdigest(),measurements=summary(frames))
    (OUT/'report.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


def verify():
    data=json.loads((OUT/'report.json').read_bytes())
    assert digest(ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot'/MODULE)==data['sources']['after']
    masks=(OUT/'masks.json.gz').read_bytes()
    assert sha256(masks).hexdigest()==data['masks']
    measurements=summary(json.loads(gzip.decompress(masks)))
    assert measurements==data['measurements']
    assert len(data['photos'])==32
    for name,value in data['photos'].items():
        assert digest(OUT/name)==value
    for key,rows in measurements.items():
        old,new=rows['before']['strong'],rows['after']['strong']
        print(key,old,new,rows['after']['gripDistancePx'])
        assert all(a<b for a,b in zip(old[:5],new[:5])),key
        assert new[5]>0 and rows['after']['gripDistancePx']>1,key


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['capture','verify'])
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    if args.action=='capture':
        capture(dict(before=args.before,after=args.after))
    verify()
