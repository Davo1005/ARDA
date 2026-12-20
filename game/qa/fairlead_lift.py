"""Isolated colour study on existing Cerulean Lift post faces."""
import argparse
import base64
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import urlopen
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import glasswing_lamp as g

OUT=Path('.local-check/fairlead-lift')
ARCHIVE=g.f.ROOT/'fairlead/lift'
SIZES={'webgl':(800,450),'narrow':(360,204),'canvas':(640,360)}
TICKS=(329,334,338,340,349)
MATCH='box(frame,iron,u,1.76,v,.014,2.8,.014);'
TRIAL='box(frame,i<0?"hlCut":red,u,1.76,v,.014,2.8,.014);'


def capture(url):
    OUT.mkdir(parents=True,exist_ok=True)
    raw=urlopen(url.rstrip('/')+g.f.SOURCE).read()
    assert raw.count(MATCH.encode())==1
    assert sha256(raw).hexdigest()==g.read(g.OUT/'after.json.gz')['source']
    record={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for name,override in (('live',None),('trial',raw.replace(MATCH.encode(),TRIAL.encode()))):
            page,rev,mesh=g.arm(browser,url,False,override)
            poses=g.pose_set(page,False)
            data=record[name]=dict(mesh=mesh,revision=rev,chrome=browser.version,photos={},
                                   source=sha256(override or raw).hexdigest())
            for engine,(w,h) in SIZES.items():
                for eye,rival in [('c6','a1'),('a1','c6')]:
                    for tick in TICKS:
                        key=f'{engine}-{eye}-{tick}'
                        q=poses[f'glass/AB/{eye}/{rival}/native/{tick}']
                        png=page.evaluate(g.DRAW,dict(q=q,engine=engine,w=w,h=h))
                        frames={}
                        for layer,encoded in zip(('empty','occupied'),png):
                            image=Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')
                            path=OUT/f'{name}-{key}-{layer}.webp'
                            image.save(path,lossless=True,method=1)
                            frames[layer]=sha256(image.tobytes()).hexdigest()
                        data['photos'][key]=dict(pose=q,**frames)
                print(name,engine,rev[:12],flush=True)
            page.close()
    g.store(OUT/'run.json.gz',record)


def masks(url):
    raw=urlopen(url.rstrip('/')+g.f.SOURCE).read()
    result={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for name,override in (('live',None),('trial',raw.replace(MATCH.encode(),TRIAL.encode()))):
            page,rev,mesh=g.arm(browser,url,False,override)
            poses={k:q for k,q in g.pose_set(page,False).items() if '/c6/' in k}
            assert len(poses)==200
            data=result[name]={}
            for mode in ('800-off','360-off','canvas'):
                g.f.prepare(page,mode if mode!='canvas' else '800-off')
                if mode=='canvas':
                    page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",g.f.SOFTWARE)
                data[mode]=g.distinct(page,poses)
                print(name,mode,len(data[mode]),flush=True)
            page.close()
    g.store(OUT/'masks.json.gz',result)

def support(left,right):
    r,g,b=ImageChops.difference(left,right).split()
    return ImageChops.lighter(r,ImageChops.lighter(g,b))


def pack():
    ARCHIVE.mkdir(parents=True,exist_ok=True)
    record=g.read(OUT/'run.json.gz')
    for key in record['live']['photos']:
        frames={}
        for name in record:
            path=OUT/f'{name}-{key}-occupied.webp'
            frames[name]=Image.open(path).convert('RGB')
            if key.endswith('-340'):
                (ARCHIVE/path.name).write_bytes(path.read_bytes())
        paint=support(frames['trial'],frames['live'])
        box=paint.getbbox()
        assert box
        record['trial']['photos'][key]['delta']=dict(
            box=box,bytes=base64.b64encode(paint.crop(box).tobytes()).decode())
    g.store(ARCHIVE/'run.json.gz',record)
    g.store(ARCHIVE/'masks.json.gz',g.read(OUT/'masks.json.gz'))


def compare(verify):
    record=g.read(ARCHIVE/'run.json.gz')
    masks=g.read(ARCHIVE/'masks.json.gz')
    a,b=(record[k] for k in ('live','trial'))
    assert a['revision']==b['revision'] and a['chrome']==b['chrome']
    assert a['mesh']==g.read(g.OUT/'after.json.gz')['frame']
    assert a['mesh']['vertices']==b['mesh']['vertices']
    changed=[]
    for i,(l,r) in enumerate(zip(a['mesh']['faces'],b['mesh']['faces'],strict=True)):
        assert l['indices']==r['indices']
        if l!=r:
            assert l['material']=='hlSling' and r['material'] in ('hlCut','hlLock')
            changed.append(i)
    assert len(changed)==24 and len(a['photos'])==30
    totals={}
    for key,meta in a['photos'].items():
        assert meta['pose']==b['photos'][key]['pose']
        data=b['photos'][key]['delta']
        x,y,u,v=data['box']
        delta=Image.frombytes('L',(u-x,v-y),base64.b64decode(data['bytes']))
        hist=delta.histogram()
        totals[key]=dict(paint=sum(hist[1:]),strong=sum(hist[32:]),box=data['box'])
        if key.endswith('-340'):
            frames={}
            for name in record:
                path=ARCHIVE/f'{name}-{key}-occupied.webp'
                image=frames[name]=Image.open(path).convert('RGB')
                assert image.size==SIZES[key.split('-')[0]]
                assert sha256(image.tobytes()).hexdigest()==record[name]['photos'][key]['occupied']
            paint=support(frames['trial'],frames['live'])
            assert list(paint.getbbox())==data['box'] and paint.crop(data['box']).tobytes()==delta.tobytes()
    checks={}
    for mode in ('800-off','360-off','canvas'):
        base,trial=(masks[s][mode] for s in ('live','trial'))
        assert base.keys()==trial.keys() and len(base)==200
        assert all(base[k][p]==trial[k][p] for k in base for p in ('bodyHash','body','onBody'))
        checks[mode]=dict(pairs=len(base),minPixels=min(row['body'] for row in base.values()))
    result=dict(changedFaces=changed,samples=totals,match=MATCH,trial=TRIAL,identicalMasks=checks)
    path=ARCHIVE/'comparison.json'
    if verify:
        assert result==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(len(totals),'image pairs',checks)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','pack','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action=='capture':
        capture(args.url)
        masks(args.url)
    if args.action!='verify':
        pack()
    compare(args.action=='verify')
