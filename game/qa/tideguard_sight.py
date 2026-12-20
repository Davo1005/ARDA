"""Tideguard. Replay the two loft rails, open angles and two-way ramp approaches."""
import argparse
import base64
from hashlib import sha256
import io
import math
from struct import pack

from PIL import Image
from playwright.sync_api import sync_playwright

from sailcloth_sight import (HERE as SAIL, WORLD, SCREEN, MODES, FRAME, OPEN, SOFTWARE,
                            player, poses, query, prepare, distinct, load, read, store, encode, write)

HERE=SAIL.parent.parent/'tideguard/sight'
RAILS=('quay-rail','market-rail')
DOORS=('quay-door','market-door','inside')
SOFT=SOFTWARE.replace('640','360').replace('h!==360','h!==204')


def cases():
    ledger=read(SAIL.parent/'routes/rays.json.gz')['rays']
    rows={(v['name'],v['reverse'],v['low'],v['otherLow']):v for v in ledger}
    assert len(rows)==len(ledger)==1360
    keys={}
    tests={}
    for (tag,rev,lo,other),row in rows.items():
        counterpart=rows[tag,not rev,other,lo]
        s,t=row['start'],counterpart['start']
        assert abs(math.hypot(t[0]-s[0],t[2]-s[2])-row['range'])<1e-6
        yaw=math.atan2(t[0]-s[0],t[2]-s[2])
        def role(amber,point,low,angle):
            x,y,z=point
            return player('a1' if amber else 'c1',(x,y-(.83 if low else 1.21),z,angle),low)
        observer=role(rev,s,lo,yaw)
        target=role(not rev,t,other,yaw+math.pi)
        key=f"{tag}-{int(rev)}-{'C' if lo else 'S'}{'C' if other else 'S'}"
        tests[key]=query(observer,target,0)
        keys[key]=dict(name=tag,block=row['faces'],open=row['visible'],room=row['roomTest'],
                       recipient=row['recipient'])
        if row['roomTest']:
            assert (row['recipient']==target['id'])==row['visible']
    assert sum(t['open'] for t in keys.values())==112
    assert sum(t['room'] for t in keys.values())==72
    return tests,keys


def save_photo(k):
    return k.startswith(RAILS) or (k.endswith('-SS') and k.startswith((*DOORS,'lane-window')))


GEOMETRY="""async()=>{
    const {worldScene:s}=await import('/assets/worlds/cape-town/scene.js');
    const old='cape-quay-sail-loft',ids=['quay-tide-guards','quay-tide-gauge'];
    const original=[s.meshes.filter(m=>m.id!==old&&!ids.includes(m.id)),s.instances.filter(i=>!ids.includes(i.mesh))];
    const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(original)));
    return {other:Array.from(new Uint8Array(digest)),loft:s.meshes.find(m=>m.id===old),
      added:s.meshes.filter(m=>ids.includes(m.id)).map(m=>[m.id,m.faces.length,m.faces.reduce((n,f)=>n+f.indices.length-2,0)])};
}"""


def capture(phase,url):
    folder=HERE/phase
    folder.mkdir(parents=True,exist_ok=True)
    test,keys=cases()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=360,height=204))
        p.goto(url+'/health')
        rev=p.evaluate(OPEN.replace('gyumri',WORLD))
        print(phase,rev,flush=True)
        moves={k:v for k,v in poses(p).items() if k.startswith(('uphill-','gallery-'))}
        assert len(moves)==368
        digest=lambda x:sha256(encode(x)).hexdigest()
        doc=dict(revision=rev,chrome=browser.version,static=digest(test),moving=digest(moves),modes={},geometry=p.evaluate(GEOMETRY))
        for mode in MODES:
            canvas=mode=='canvas'
            prepare(p,'360-off' if canvas else mode)
            photos={}
            if mode!='360-on':
                for name,q in test.items():
                    if not save_photo(name):continue
                    raw=p.evaluate(FRAME,dict(**q,soft=canvas))
                    im=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
                    assert im.size==SCREEN
                    im.save(folder/(mode+'-'+name+'.webp'),method=1,lossless=True)
                    photos[name]=sha256(im.tobytes()).hexdigest()
            if canvas:
                p.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFT)
            results=distinct(p,test)
            travel=distinct(p,moves)
            doc['modes'][mode]=dict(still=results,walk=travel,photos=photos)
            store(folder/'data.json.gz',doc)
            print(mode,'room rails',[(n,v['body']) for n,v in results.items() if n.startswith(RAILS) and n.endswith('SS')],
                  'clear',sum(bool(results[k]['body']) for k,t in keys.items() if t['open']),
                  'moving',sum(v['body']>0 for v in travel.values()),flush=True)


def stats(left,right,names):
    assert all(left[k]['body']>=0 and right[k]['body']>=0 for k in names)
    visible=[k for k in names if left[k]['body']]
    ratios=[(round(right[k]['body']/left[k]['body'],6),k,left[k]['body'],right[k]['body']) for k in visible]
    return dict(total=len(names),before=len(visible),
                after=sum(right[k]['body']>0 for k in names),
                colourAfter=sum(right[k]['onBody']>0 for k in names),
                changed=sum(left[k]['bodyHash']!=right[k]['bodyHash'] for k in names),
                smaller=sum(left[k]['body']>right[k]['body'] for k in names),
                larger=sum(left[k]['body']<right[k]['body'] for k in names),
                beforePixels=sum(left[k]['body'] for k in names),
                afterPixels=sum(right[k]['body'] for k in names),
                lost=[k for k in visible if not right[k]['body']],
                minimum=min(right[k]['body'] for k in names),
                worst=min(ratios) if ratios else None)


def post_trim(prior,current):
    a,b=prior['geometry'],current['geometry']
    assert a['other']==b['other'] and not a['added']
    assert {k for k,_,_ in b['added']}=={'quay-tide-guards','quay-tide-gauge'}
    left,right=a['loft'],b['loft']
    assert left['faces']==right['faces']
    changed={}
    packedSame=[]
    for i,(p,q) in enumerate(zip(left['vertices'],right['vertices'],strict=True)):
        if p==q: continue
        if math.dist(p,q)<1e-10:
            assert pack('<3f',*p)==pack('<3f',*q)
            assert p[:2]==q[:2] and min(abs(p[2]-z) for z in (-23.949,-23.942))<1e-10
            packedSame.append(i)
            continue
        assert p[:2]==q[:2] and abs(q[2]+24)<1e-10
        for width in (.051,.058):
            if abs(p[2]+24+width)<1e-10: break
        else: raise AssertionError(p)
        centre=-20.235 if p[0]<-19 else -17.765
        assert abs(abs(p[0]-centre)-width)<1e-10
        lo,hi=(0,.94) if width==.051 else (.885,.935)
        assert min(abs(p[1]-lo),abs(p[1]-hi))<1e-10
        changed[i]=(p,q)
    assert len(changed)==16 and len(packedSame)==8
    touched=[i for i,f in enumerate(left['faces']) if changed.keys() & set(f['indices'])]
    assert len(touched)==20
    return dict(vertices={str(i):v for i,v in changed.items()},faces=touched,rounded=packedSame,added=b['added'])


def verify(offline):
    records=[read(HERE/s/'data.json.gz') for s in ('before','after')]
    test,keys=cases()
    prior,current=records
    assert prior['static']==current['static']==sha256(encode(test)).hexdigest()
    assert prior['moving']==current['moving']
    original=read(SAIL/'after/readings.json.gz')
    assert prior['revision']==original['revision']!=current['revision']
    builds=load(HERE.parent/'routes/comparison.json')['builds']
    assert all(r['revision']==builds[n]['revision'] for r,n in zip(records,['Sailcloth','Tideguard']))
    pairs={k:{**keys[k],'pose':q} for k,q in test.items() if save_photo(k)}
    report=dict(before=prior['revision'],after=current['revision'],modes={},shots=pairs,
                geometry=post_trim(prior,current))
    for mode in MODES:
        a,b=[r['modes'][mode] for r in records]
        historical=original['modes'][mode]
        left,right=a['still'],b['still']
        assert all(a['walk'][k]['bodyHash']==historical['masks'][k]['bodyHash'] for k in a['walk'])
        assert all(left[k]['bodyHash']==row['bodyHash'] for k,row in historical['windows'].items())
        assert left.keys()==right.keys()==keys.keys()
        assert a['walk'].keys()==b['walk'].keys() and len(a['walk'])==368
        groups={'all':list(keys),'clear':[k for k,v in keys.items() if v['open']],
                'roomHits':[k for k,v in keys.items() if v['recipient']],
                'offsetClear':[k for k,v in keys.items() if v['open'] and not v['room']],
                'doorHits':[k for k,v in keys.items() if v['name'] in ('quay-door','market-door')],
                'roomBlocked':[k for k,v in keys.items() if v['room'] and not v['open']]}
        for site in (*RAILS,*DOORS,'lane-window'):
            groups[site]=[k for k,v in keys.items() if v['name']==site]
        for idx in (71,72,73,74,75,76,79):
            groups[str(idx)]=[k for k,v in keys.items() if idx in v['block']]
        groups['railTest']=[k for k,v in keys.items() if any(idx in range(71,77) or idx==79 for idx in v['block'])]
        groups['blockedOther']=[k for k,v in keys.items() if v['block'] and k not in groups['railTest']]
        metrics=report['modes'][mode]={g:stats(left,right,names) for g,names in groups.items()}
        metrics['ramp']=stats(a['walk'],b['walk'],list(a['walk']))
        for kind in ('uphill','gallery'):
            metrics[kind]=stats(a['walk'],b['walk'],[k for k in a['walk'] if k.startswith(kind)])
        for tag in ('clear','roomHits','ramp'):
            value=metrics[tag]
            assert value['total']==value['after']==value['colourAfter']==value['before'],(mode,tag,value)
        assert len(groups['clear'])==112 and len(groups['roomHits'])==24
        assert not metrics['ramp']['changed'] and not metrics['roomHits']['changed']
        assert all(not keys[k]['open'] for k in metrics['all']['lost'])
        assert a['photos'].keys()==b['photos'].keys()
        assert all(a['photos'][k]==h for k,h in historical['windowRgb'].items())
        assert len(a['photos'])==(0 if mode=='360-on' else len(pairs))
        for k,shot in pairs.items():
            pair=[]
            for stage,data in zip(('before','after'),(a,b)):
                row=data['still'][k]
                item={f:row.get(f) for f in ('body','onBody','alpha','unobstructed')}
                if k in data['photos']:
                    rel=f'{stage}/{mode}-{k}.webp'
                    im=Image.open(HERE/rel).convert('RGB')
                    assert im.size==SCREEN and sha256(im.tobytes()).hexdigest()==data['photos'][k]
                    item.update(path=rel,rgb=data['photos'][k])
                pair.append(item)
            shot[mode]=pair
        print(mode,'open',metrics['clear'],'ramp',metrics['ramp'],'lost blocked',len(metrics['all']['lost']))
    if offline:
        assert encode(load(HERE/'comparison.json'))==encode(report)
    else:
        write(HERE/'comparison.json',report)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=['before','after','compare','verify'])
    cli.add_argument('--url')
    args=cli.parse_args()
    if args.action in ('compare','verify'):
        verify(args.action=='verify')
    else:
        capture(args.action,args.url or 'http://127.0.0.1:'+('5081' if args.action=='before' else '7240'))
