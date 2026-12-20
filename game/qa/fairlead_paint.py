"""Compare two palette treatments on the existing clinic frame in isolated contexts."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

import fairlead_lift as first
from fairlead_lift import SIZES, MATCH, TRIAL, support, g

OUT=first.ARCHIVE/'paint'
WORK=first.OUT/'paint'
CHOICES={
    'amber':[(MATCH,TRIAL.replace(':red,',':"hlWhip",'))],
    'bands':[(MATCH,TRIAL),('[.49,.036,blue]','[.49,.036,"hlCut"]'),
             ('[3.14,.032,blue]','[3.14,.032,"hlCut"]')]
}


def variant(raw,name):
    if name=='live':
        return None
    for old,new in CHOICES[name]:
        assert raw.count(old.encode())==1
        raw=raw.replace(old.encode(),new.encode())
    return raw


def capture(url):
    WORK.mkdir(parents=True,exist_ok=True)
    raw=urlopen(url.rstrip('/')+g.f.SOURCE).read()
    prior=g.read(first.ARCHIVE/'run.json.gz')['live']
    assert sha256(raw).hexdigest()==prior['source']
    data={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for name in ('live',*CHOICES):
            source=variant(raw,name)
            page,revision,mesh=g.arm(browser,url,False,source)
            assert revision==prior['revision']
            row=data[name]=dict(revision=revision,chrome=browser.version,mesh=mesh,
                                source=sha256(source or raw).hexdigest(),photos={},masks={})
            poses={k:q for k,q in g.pose_set(page,False).items() if '/c6/' in k}
            assert len(poses)==200
            for key,meta in sorted(prior['photos'].items(),key=lambda p:list(SIZES).index(p[0].split('-')[0])):
                engine,eye,tick=key.split('-')
                rival='a1' if eye=='c6' else 'c6'
                q=poses[f'glass/AB/{eye}/{rival}/native/{tick}']
                assert q==meta['pose']
                w,h=SIZES[engine]
                _,encoded=page.evaluate(g.DRAW,dict(q=q,engine=engine,w=w,h=h))
                with Image.open(BytesIO(base64.b64decode(encoded))) as raw_image:
                    image=raw_image.convert('RGB')
                path=WORK/f'{name}-{key}.webp'
                image.save(path,lossless=True,method=1)
                row['photos'][key]=sha256(image.tobytes()).hexdigest()
            page.close()
            print(name,'photos ready',flush=True)
            page,rev,frame=g.arm(browser,url,False,source)
            assert revision==rev and frame==mesh
            for mode in ('800-off','360-off','canvas'):
                g.f.prepare(page,mode if mode!='canvas' else '800-off')
                if mode=='canvas':
                    page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",g.f.SOFTWARE)
                row['masks'][mode]=g.distinct(page,poses)
            page.close()
            g.store(WORK/'captures.json.gz',data)
            print(name,'masks ready',flush=True)


def pack():
    OUT.mkdir(exist_ok=True)
    data=g.read(WORK/'captures.json.gz')
    for name,row in data.items():
        row['delta']={}
        for key,digest in row['photos'].items():
            path=WORK/f'{name}-{key}.webp'
            image=Image.open(path).convert('RGB')
            assert sha256(image.tobytes()).hexdigest()==digest
            if key.startswith('narrow-') and key.endswith('-338'):
                (OUT/path.name).write_bytes(path.read_bytes())
            if name!='live':
                live=Image.open(WORK/f'live-{key}.webp').convert('RGB')
                paint=support(live,image)
                box=paint.getbbox()
                assert box
                row['delta'][key]=dict(box=box,raw=base64.b64encode(paint.crop(box).tobytes()).decode())
    g.store(OUT/'runs.json.gz',data)


def measure(data,key):
    frames={}
    counts={}
    for name in ('live',*CHOICES):
        row=data[name]
        if key.startswith('narrow-') and key.endswith('-338'):
            image=frames[name]=Image.open(OUT/f'{name}-{key}.webp').convert('RGB')
            assert sha256(image.tobytes()).hexdigest()==row['photos'][key]
        if name=='live':
            continue
        sample=row['delta'][key]
        x,y,u,v=sample['box']
        delta=Image.frombytes('L',(u-x,v-y),base64.b64decode(sample['raw']))
        if frames:
            paint=support(frames['live'],frames[name])
            assert list(paint.getbbox())==sample['box'] and paint.crop(paint.getbbox()).tobytes()==delta.tobytes()
        hist=delta.histogram()
        counts[name]=dict(changed=sum(hist[1:]),strong=sum(hist[32:]),peak=delta.getextrema()[1])
    return counts


def compare(verify):
    data=g.read(OUT/'runs.json.gz')
    original=g.read(first.ARCHIVE/'run.json.gz')
    old_masks=g.read(first.ARCHIVE/'masks.json.gz')['live']
    live=data['live']
    assert live['mesh']==original['live']['mesh'] and len(live['photos'])==30
    assert all(d==original['live']['photos'][k]['occupied'] for k,d in live['photos'].items())
    checks={}
    for name,row in data.items():
        assert row['revision']==original['live']['revision']
        changed=[]
        assert row['mesh']['vertices']==live['mesh']['vertices']
        for k,(a,b) in enumerate(zip(live['mesh']['faces'],row['mesh']['faces'],strict=True)):
            assert a['indices']==b['indices']
            if a!=b:
                changed.append(k)
        checks[name]=dict(painted=len(changed),masks=0)
        for mode,items in row['masks'].items():
            assert items.keys()==old_masks[mode].keys() and len(items)==200
            assert all(items[k][p]==old_masks[mode][k][p] for k in items for p in ('bodyHash','body','onBody'))
            checks[name]['masks']+=len(items)
        assert checks[name]['masks']==600
    metrics={}
    for key in live['photos']:
        sample=original['trial']['photos'][key]['delta']
        raw=base64.b64decode(sample['bytes'])
        previous=dict(changed=sum(bool(v) for v in raw),strong=sum(v>=32 for v in raw),peak=max(raw))
        metrics[key]=dict(trial=previous,**measure(data,key))
    report=dict(choices=CHOICES,checks=checks,samples=metrics)
    path=OUT/'results.json'
    if verify:
        assert json.loads(g.encode(report))==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Checked',checks)
    for engine in SIZES:
        for eye in ('c6','a1'):
            print(engine,eye,[[metrics[f'{engine}-{eye}-{step}'][name]['strong'] for step in first.TICKS]
                              for name in ('trial',*CHOICES)])
    print(metrics['narrow-a1-338'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','pack','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action=='capture':
        capture(args.url)
    if args.action!='verify':
        pack()
    compare(args.action=='verify')
