"""Cerulean Lift. Compare the Keelturn lamp with two private gauges and the actual served build."""
import argparse
from hashlib import sha256
from math import atan2
from urllib.request import urlopen
import json

from playwright.sync_api import sync_playwright
from northreed_lamp import (A3, HERE as NORTH, WICK, ROOT, OPEN, SOURCE, WORLD, SOFTWARE,
                            MODES_ALL, MODES_ORDER, prepare, roster, crossings, sweep,
                            broad_report, load, read, store, encode, distinct, delta, extents)
from lampline_check import GAIT, actor, query
from brassline_edges import hook

HERE=ROOT/'bluewake/lamp'
INPUT=NORTH.parent/'routes'


def tests(page,full):
    contacts={tuple(item) for item in load(INPUT/'isolated-south.json')['contacts']}
    bank=load(WICK/'native/after-cerulean-contact.json')['rosterAtSpawn']
    tracks={r['name']:r['samples'] for r in read(WICK/'native/after-cerulean-tracks.json.gz')['paths']}
    gait={}
    cases={}
    for row in read(INPUT/'supplement.json.gz'):
        label,t=row['label'],row['tick']
        marks=label.split()[1]
        blocked=(label,t) in contacts
        clear=bool(row['duel']['cyanRecipient'])
        group='open' if clear else 'tie' if blocked else 'near'
        if not full and group=='near':
            continue
        path={}
        for team,mark in zip(('cyan','amber'),marks):
            p=actor(row[team])
            key=p['id']+'-'+mark
            points=tracks[key]
            assert [p[k] for k in ('x','y','z','yaw')]==[points[t][i] for i in (1,2,3,19)]
            if key not in gait:
                trail=[dict(tick=s[0],actor=dict(p,x=s[1],y=s[2],z=s[3],yaw=s[19],isMoving=s[6]>.01,
                                                      grounded=s[9],torsoY=s[2]+1.21)) for s in points[:440]]
                gait[key]=page.evaluate(GAIT,trail)
            path[team]=p,gait[key][t]
        for eye,target in (('cyan','amber'),('amber','cyan')):
            a=path[eye][0]
            b,rival=path[target]
            yaw=atan2(b['x']-a['x'],b['z']-a['z'])
            assert abs(yaw-row[eye+'To'+target.title()]['aimYaw'])<1e-9
            cam=dict(a,yaw=yaw)
            for room in ('duel','occupied'):
                answer=row[room][eye+'Recipient']
                assert answer==(b['id'] if clear else None)
                if room=='occupied' and not clear:
                    continue
                for kind,bot in [('20Hz',rival),('native',{**rival,**b})]:
                    q=query(cam,bot,t)
                    if room=='occupied':
                        q['actors']=[bot if k==b['id'] else actor(v) for k,v in bank.items() if k!=a['id']]
                        assert len(q['actors'])==15
                    cases[f"{group}/{room}/{marks}/{a['id']}/{b['id']}/{kind}/{t}"]=q
    assert len(cases)==(1120 if full else 320)
    return cases


def diff(left,right):
    out={}
    for group in ('open/duel','open/occupied','tie','near'):
        take=lambda rows:{k:r for k,r in rows.items() if k.startswith(group+'/')}
        a,b=take(left),take(right)
        if a:
            stats=out[group]=delta(a,b)
            stats['lostRGB']=[k for k in a if a[k]['onBody'] and not b[k]['onBody']]
    return out


def extra_pair(k):
    return k.startswith('near/') and '/a8/' in k and k.endswith('/395')


def trial(stage,url,full):
    patch=stage in ('five','six','ten')
    gauge_m={'five':'.005','six':'.006','ten':'0.01'}.get(stage)
    dst=HERE if full else HERE/'trial'
    dst.mkdir(parents=True,exist_ok=True)
    raw=urlopen(url+SOURCE).read()
    if stage!='after':
        assert sha256(raw).hexdigest()==read(NORTH/'after/checks.json.gz')['source']
    if patch:
        assert raw.count(b'return frame;')==1
        raw=raw.replace(b'return frame;',f'box(frame,blue,x,1.212,z-.21,.408,{gauge_m},.006);\n  return frame;'.encode())
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page()
        if patch:
            p.route('**/fanlight.js*',lambda r:r.fulfill(body=raw,content_type='text/javascript'))
        p.goto(url+'/health')
        rev=p.evaluate(OPEN.replace('gyumri',WORLD))
        frame=p.evaluate("view.scene.meshes.find(m=>m.id==='fanlight-frame')")
        assert len(frame['faces'])==(292 if stage=='before' else 298)
        poses=tests(p,full)
        out=dict(revision=rev,chrome=browser.version,source=sha256(raw).hexdigest(),
                 poses=sha256(encode(poses)).hexdigest(),frame=frame)
        print(stage,rev[:12],len(poses),flush=True)
        ref=read(dst/'before.json.gz') if stage!='before' else None
        if full:
            cases,labels,focus=roster(p)
            extra=crossings(p)
            out['wide']=sweep(p,cases,labels,None)
            if stage=='before':
                orig=read(NORTH/'after/checks.json.gz')
                for mode in MODES_ORDER:
                    assert out['wide'][mode]['digest']==orig['wide'][mode]['digest']
            else:
                print(broad_report(ref,out),flush=True)
            store(dst/(stage+'.json.gz'),out)
            poses.update(focus)
            poses.update(extra)
        for mode in MODES_ALL:
            prepare(p,mode if mode!='canvas' else '800-off')
            if mode=='canvas':
                p.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFTWARE)
            rows=out[mode]=distinct(p,poses)
            store(dst/(stage+'.json.gz'),out)
            print(stage,mode,len(rows),sum(r['body']>0 for r in rows.values()),flush=True)
            if ref and mode in ref:
                print(diff(ref[mode],rows),flush=True)
        p.close()
        if full:
            p=browser.new_page()
            p.route('**/loadout-model.js*',lambda r:hook(r,'body'))
            p.goto(url+'/health')
            assert p.evaluate(OPEN.replace('gyumri',WORLD))==rev
            important={k:q for k,q in poses.items() if k.startswith(('open/','tie/')) or extra_pair(k)}
            assert len(important)==328
            bare=out['unarmed']={}
            for mode in MODES_ALL:
                prepare(p,mode if mode!='canvas' else '800-off')
                if mode=='canvas':
                    p.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFTWARE)
                bare[mode]=distinct(p,important)
                print(stage,'no gear',mode,sum(r['body']>0 for r in bare[mode].values()),flush=True)
                store(dst/(stage+'.json.gz'),out)
            p.close()


def details(a,b):
    report=delta(a,b)
    report.update(lostRGB=[k for k in a if a[k]['onBody'] and not b[k]['onBody']],
                  fewerRGB=sum(a[k]['onBody']>b[k]['onBody'] for k in a),
                  minimumVisible=min((r['body'] for r in b.values() if r['body']),default=0))
    assert not report['lostRGB'] and not report['disappeared']
    return report


def summary(a,b,mm):
    group=lambda rows,filterfn:{k:r for k,r in rows.items() if filterfn(k)}
    standard={
        'open': lambda k:k.startswith('open/'),
        'tie': lambda k:k.startswith('tie/') or mm>=10 and extra_pair(k),
        'other':lambda k:k.startswith('near/') and not extra_pair(k),
        'focus':lambda k:k.startswith('c8'),
        'north':lambda k:k.startswith(('A/','B/'))
    }
    def count(x,y):
        return {name:details(group(x,check),group(y,check)) for name,check in standard.items()
                if any(check(k) for k in x)}
    return {m:count(a[m],b[m]) for m in MODES_ALL}


def gauge(before,after,mm):
    from bluewire_lamp import pass_through, f32
    old,new=before['frame'],after['frame']
    assert old['id']==new['id']=='fanlight-frame' and new['decoration']
    assert old['faces']==new['faces'][:-6] and old['vertices']==new['vertices'][:-8]
    assert all(f['material']=='hoistGlaze' for f in new['faces'][-6:])
    vertices=new['vertices'][-8:]
    bounds=extents(vertices)
    assert len(set(map(tuple,vertices)))==8 and all(lo==n or n==hi for p in vertices for n,(lo,hi) in zip(p,bounds))
    assert all(abs(y-x)<1e-9 for r,axis in zip(bounds,[(6.346,6.754),(1.212-mm/2000,1.212+mm/2000),
                                                      (-20.313,-20.307)]) for x,y in zip(r,axis))
    packed=extents([list(map(f32,v)) for v in vertices])
    samples=read(INPUT/'supplement.json.gz')
    gaps={(n,t) for n,t,_,_,shaft,rail in read(INPUT/'lines.json.gz')['contacts78'] if not shaft and not rail}
    hits=set()
    minimum=1e6
    for sample in samples:
        p,q=[[sample[team][c] for c in ('x','torsoY','z')] for team in ('cyan','amber')]
        exact=pass_through(p,q,bounds)
        single=pass_through(p,q,packed)
        assert bool(exact)==bool(single)
        if not exact:
            continue
        assert not any(sample[room][side+'Recipient'] for room in ('duel','occupied') for side in ('cyan','amber'))
        if (sample['label'],sample['tick']) not in gaps:
            continue
        hits.add((sample['label'],sample['tick']))
        for point in (single['entry'],single['exit']):
            minimum=min(minimum,*(min(v-lo,hi-v)*1000 for v,(lo,hi) in zip(point[:2],packed)))
    expected={tuple(c) for c in load(INPUT/'isolated-south.json')['contacts']}
    if mm>=10:
        expected.update([('C6/A8 AB',395),('C6/A8 BA',395)])
    assert hits==expected,sorted(hits^expected)
    return dict(contacts=len(hits),bounds=bounds,packedEdgeMm=round(minimum,7))


def seal():
    a,b=[read(HERE/(tag+'.json.gz')) for tag in ('before','after')]
    assert a['poses']==b['poses'] and a['chrome']==b['chrome']
    room=load(HERE.parent/'routes/comparison.json')
    assert room['frame']['heightMm']==12 and room['frame']['after']['newBlocks']==0
    assert room['supplement']['intended']==72 and not room['supplement']['intercepted']
    assert room['frame']['after']['marked']-room['frame']['before']['marked']==46
    for stage,data in [('before',a),('after',b)]:
        assert data['revision']==room['editions'][stage]['mapRevision']
        for mode in MODES_ALL:
            assert len(data[mode])==1580 and len(data['unarmed'][mode])==328
            for batch in (data[mode],data['unarmed'][mode]):
                assert all(row['body']>0 and row['onBody']>0 for k,row in batch.items()
                           if k.startswith(('open/','tie/')) or extra_pair(k))
    baseline=read(NORTH/'after/checks.json.gz')
    assert a['frame']==baseline['frame'] and a['revision']==baseline['revision']
    out=dict(chrome=b['chrome'],before=a['revision'],after=b['revision'],gauge=gauge(a,b,12),
             wide=broad_report(a,b),equipped=summary(a,b,12),body=summary(a['unarmed'],b['unarmed'],12),
             pilots={},occupiedA3={})
    for m in MODES_ALL:
        assert a[m][A3]['bodyHash']==b[m][A3]['bodyHash']
        out['occupiedA3'][m]=b[m][A3]['body']
        for name,n in [('open',144),('tie',184),('north',328),('other',792),('focus',132)]:
            info=out['equipped'][m][name]
            assert info['total']==n,(m,name,info)
            if name in ('open','tie','north'):
                assert info['visible']==n
        if m in MODES_ORDER:
            assert not out['wide'][m]['wide']['disappeared']
            assert not out['wide'][m]['equipment']['changed']
        original={**baseline[m]['extra'],**baseline[m]['focus']}
        assert all(a[m][k]==v for k,v in original.items())
    pilot=HERE/'trial'
    origin=read(pilot/'before.json.gz')
    assert origin['source']==a['source'] and origin['frame']==a['frame']
    for m in MODES_ALL:
        assert all(a[m][k]==v for k,v in origin[m].items())
    for label,mm in [('five',5),('six',6),('ten',10)]:
        t=read(pilot/(label+'.json.gz'))
        assert t['poses']==origin['poses'] and t['revision']==a['revision']
        out['pilots'][mm]=dict(gauge=gauge(origin,t,mm),equipped=summary(origin,t,mm))
    for m in MODES_ALL:
        print(m,[(k,r['fewer'],r['worst']) for k,r in out['equipped'][m].items()])
    (HERE/'comparison.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['before','five','six','ten','after','pilot','seal'])
    ap.add_argument('--url')
    ap.add_argument('--full',action='store_true')
    args=ap.parse_args()
    if args.stage=='after' and not args.full:
        ap.error('Use --full for the served release')
    if args.stage not in ('before','after','seal') and args.full:
        ap.error('Run the isolated gauges without --full')
    if args.stage=='seal':
        seal()
        raise SystemExit
    for stage in (['before','five','six','ten'] if args.stage=='pilot' else [args.stage]):
        trial(stage,args.url or 'http://127.0.0.1:'+('7240' if stage=='after' else '5081'),args.full)
