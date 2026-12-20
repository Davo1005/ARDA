"""Coil Market. Privately test the gold envelope seal and both chevron arms."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
import gzip
import io
import json
from math import atan, hypot
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from loomshade_wax import HERE as OLD, FRAMES, OPEN, LOAD_800, SHOT

OUT=OLD.parents[1]/'reedwax/wax'
# Fractions of the width of the envelope. The V uses two quads sharing an
# edge on the centre line. The two much larger winged seals remain intact.
WAX={
    'original':None,
    'medium':(.188,.132,.067,-.077,.065,'shade'),
    'broad':(.230,.176,.084,-.098,.078,'shade'),
    'ink':(.230,.176,.084,-.098,.078,'night'),
    'deep':(.258,.202,.095,-.125,.104,'night'),
    'oval':(.219,.233,.082,-.107,.092,'night'),
}
PHOTOS={('oval','gate',0,'whole'),('oval','gate',1,'whole'),
        ('oval','shelter',0,'whole'),('deep','shelter',0,'whole')}
REGIONS={'gate':(248,106,28,32),'shelter':(145,139,62,52)}
TURNS=range(-8,9)
VARIANTS=('whole','blank','negative','positive')
STAMP="""disk(bronze,x,y-.022*w,19,w*.167,14);
  disk(gold,x,y,20,w*.146,14);
  for(const k of [-1,1])line(shade,21,w*.041,[x,y-.046*w],[x+k*.088*w,y+.042*w]);"""


def override(src,name,variant):
    assert src.count(STAMP)==1
    mark=STAMP
    if name!='original':
        r,u,top,tip,stroke,dye=WAX[name]
        rx=.305 if name=='oval' else r
        assert r+.022+.022<.31 and hypot(u/rx,(top+stroke/2)/r)<1 and abs(tip)+stroke/2<r
        mark=f"""disk(bronze,x,y-.022*w,19,w*{r+.022:.4f},14);
  disk(gold,x,y,20,w*{r},14);
  for(const k of [-1,1])shape({dye},21,[x,y+({tip+stroke/2:.4f})*w],
    [x+k*{u}*w,y+{top+stroke/2:.4f}*w],[x+k*{u}*w,y+{top-stroke/2:.4f}*w],
    [x,y+({tip-stroke/2:.4f})*w]);"""
        if name=='oval':
            mark="""const oval=(mat,d,rx,ry,cy)=>shape(mat,d,...Array.from({length:14},(_,i)=>[
    x+w*rx*Math.cos(i*Math.PI/7),cy+w*ry*Math.sin(i*Math.PI/7)]));
  oval(bronze,19,.327,.241,y-.022*w);
  oval(gold,20,.305,.219,y);
  """+mark[mark.index('for(const k'):]
    arms={'whole':'[-1,1]','blank':'[]','negative':'[-1]','positive':'[1]'}
    return src.replace(STAMP,mark.replace('[-1,1]',arms[variant]))


def capture(browser,url,root,name,variant,record):
    def amend(route):
        response=route.fetch()
        src=response.text().replace('\r\n','\n')
        key=sha256(src.encode()).hexdigest()
        assert record.setdefault('source',key)==key
        edited=override(src,name,variant)
        record['modules'][name+'/'+variant]=sha256(edited.encode()).hexdigest()
        route.fulfill(response=response,body=edited)
    page=browser.new_page(viewport={'width':800,'height':450},reduced_motion='no-preference')
    if (name,variant)!=('original','whole'):
        page.route('**/worlds/tokyo/shelter.js*',amend)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD_800,'tokyo')
    assert record.setdefault('revision',rev)==rev
    assert rev==json.loads((OLD.parent/'mural/timing.json').read_bytes())['revision']
    samples=record['samples'][name+'/'+variant]={}
    for pos,view in FRAMES.items():
        x,y,w,h=REGIONS[pos]
        for smooth in (0,1):
            for n in (TURNS if pos=='gate' else [0]):
                pose=dict(view['pose'],yaw=view['pose']['yaw']+atan(n/(16*255)))
                raw=b64decode(page.evaluate(SHOT,dict(pose=pose,aa=bool(smooth))))
                label=f'{pos}-{smooth}/{n}'
                image=Image.open(io.BytesIO(raw)).convert('RGB')
                assert image.size==(360,204)
                tile=image.crop((x,y,x+w,y+h))
                if n==0:
                    if name=='original' and variant in ('whole','blank'):
                        ref=Image.open(OLD/f'{pos}-{smooth}-0-{int(variant=="blank")}.png').convert('RGB')
                        assert image.tobytes()==ref.tobytes()
                    # Only the seal may differ from the unaltered photo.
                    ref=Image.open(OLD/f'{pos}-{smooth}-0-0.png').convert('RGB')
                    bounds=ImageChops.difference(image,ref).getbbox()
                    if bounds:
                        assert x<=bounds[0]<bounds[2]<=x+w and y<=bounds[1]<bounds[3]<=y+h,bounds
                    if (name,pos,smooth,variant) in PHOTOS:
                        filename=f'{name}-{pos}-{smooth}-{variant}.png'
                        (root/filename).write_bytes(raw)
                        record['photos'][filename]=sha256(raw).hexdigest()
                samples[label]=b64encode(tile.tobytes()).decode()
    page.close()


def signal(a,b):
    diff=ImageChops.difference(a,b)
    pixels=diff.get_flattened_data() if hasattr(diff,'get_flattened_data') else diff.getdata()
    return {(i%a.width,i//a.width):max(c) for i,c in enumerate(pixels) if max(c)}


def readout(tiles):
    whole,blank,neg,pos=tiles
    cuts=signal(whole,blank)
    # Remove one arm at a time. Count its contrast where the full V also
    # contrasts with the plain gold. Neither arm may borrow the other's pixel.
    minus,plus=signal(whole,pos),signal(whole,neg)
    def test(level):
        lit={p for p,d in cuts.items() if d>=level}
        def arm(a,b):
            return {(x,y)for x,y in lit if a.get((x,y),0)>=level>b.get((x,y),0)}
        left,right=arm(minus,plus),arm(plus,minus)
        extent={}
        for x,y in lit:
            low,high=extent.get(x,(y,y))
            extent[x]=min(low,y),max(high,y)
        def lower(centre,end):
            return extent[centre][0]>extent[end][0] and extent[centre][1]>extent[end][1]
        v=any(min(i,j)<x<max(i,j) and lower(x,i) and lower(x,j)
              for i in {a for a,b in left} for j in {a for a,b in right} for x in extent)
        return dict(pixels=len(lit),columns=len(extent),arms=[len(left),len(right)],v=v)
    return dict(peak=max(cuts.values(),default=0),raw=test(1),strong=test(32))


def report(root,record):
    assert len(record['samples'])==4*len(WAX) and len(record['modules'])==4*len(WAX)-1
    assert record['revision']==json.loads((OLD.parent/'mural/timing.json').read_bytes())['revision']
    for filename,expected in record['photos'].items():
        assert sha256((root/filename).read_bytes()).hexdigest()==expected
    samples=record['samples']
    readings={}
    for name in WAX:
        for pos in FRAMES:
            x,y,w,h=REGIONS[pos]
            for smooth in (0,1):
                entries=[]
                turns=TURNS if pos=='gate' else [0]
                for n in turns:
                    tiles=[]
                    for variant in VARIANTS:
                        value=samples[name+'/'+variant][f'{pos}-{smooth}/{n}']
                        raw=b64decode(value)
                        assert len(raw)==3*w*h
                        photo=f'{name}-{pos}-{smooth}-{variant}.png'
                        if n==0 and photo in record['photos']:
                            with Image.open(root/photo) as full:
                                assert full.crop((x,y,x+w,y+h)).convert('RGB').tobytes()==raw
                        if n==0 and name=='original' and variant in ('whole','blank'):
                            with Image.open(OLD/f'{pos}-{smooth}-0-{int(variant=="blank")}.png') as full:
                                assert full.crop((x,y,x+w,y+h)).convert('RGB').tobytes()==raw
                        tiles.append(Image.frombytes('RGB',(w,h),raw))
                    entries.append(readout(tiles))
                centre=entries[len(entries)//2]
                passes={k:sum(t[k]['v'] for t in entries)for k in ('raw','strong')}
                readings[f'{name}/{pos}-{smooth}']=dict(centre=centre,passes=passes,tests=len(entries),
                    bothArms=sum(all(v['strong']['arms']) for v in entries),
                    peak=[v['peak'] for v in entries],v32=[n for n,v in zip(turns,entries) if v['strong']['v']])
    assert readings['original/gate-0']['centre']['peak']==34
    assert readings['original/gate-1']['centre']['peak']==23
    return dict(revision=record['revision'],chrome=record['chrome'],source=record['source'],tests=readings,
                trials=WAX,photos=record['photos'],digest=sha256((root/'tiles.json.gz').read_bytes()).hexdigest())


def transform(record):
    # Each tile has the same extent as the corresponding unmodified frame.
    # Bytewise XOR is its own inverse. The published control is stored in full.
    samples=record['samples']
    baseline=samples['original/whole']
    def combine(name,tiles):
        if name=='original/whole':
            return tiles
        return {k:b64encode(bytes(a^b for a,b in zip(b64decode(v),b64decode(baseline[k]),strict=True))).decode()
                for k,v in tiles.items()}
    return dict(record,samples={name:combine(name,tiles) for name,tiles in samples.items()})


def save(root,data):
    blob=transform(data)
    assert transform(blob)==data
    (root/'tiles.json.gz').write_bytes(gzip.compress(json.dumps(blob,separators=(',',':')).encode(),mtime=0))
    (root/'comparison.json').write_bytes((json.dumps(report(root,data),indent=2)+'\n').encode())


def run(url,root):
    root.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data=dict(photos={},samples={},modules={},chrome=browser.version)
        for name in WAX:
            for variant in VARIANTS:
                capture(browser,url,root,name,variant,data)
            print(name,'captured',flush=True)
    save(root,data)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    ap.add_argument('--output',type=Path,default=OUT)
    args=ap.parse_args()
    if args.url:
        run(args.url,args.output)
    raw=transform(json.loads(gzip.decompress((args.output/'tiles.json.gz').read_bytes())))
    actual=json.loads(json.dumps(report(args.output,raw)))
    assert json.loads((args.output/'comparison.json').read_bytes())==actual
    for k,v in actual['tests'].items():
        print(k,v['centre']['peak'],v['centre']['strong'],v['passes'])
