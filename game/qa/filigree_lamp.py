"""Filigree. Test south upright gauges against recorded Cerulean Lift sight lines."""
import argparse
from hashlib import sha256
import json
from math import atan2
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from bluewake_lamp import (A3, HERE as BLUE, WICK, ROOT, OPEN, SOURCE, WORLD,
                           SOFTWARE, MODES_ALL, MODES_ORDER, prepare, roster,
                           crossings, sweep, broad_report, load, read, store,
                           encode, distinct, delta, extents, tests, extra_pair,
                           GAIT, actor, query, hook)
from bluewire_lamp import pass_through, f32

HERE=ROOT/'filigree/lamp'
WIDTHS=(8,12,14,16,20)
TICKS=(199,*range(211,227))
SAMPLE=[('c5','a8',t) for t in TICKS]
SAMPLE+=[('c5','a6',194),('c5','a7',236),('c7','a2',126),('c7','a5',123),
         ('c8','a7',37),('c7','a1',122),('c5','a8',210)]


def tracks():
    return {r['name']:r['samples'] for r in read(WICK/'native/after-cerulean-tracks.json.gz')['paths']}


def upright(page):
    paths=tracks()
    bank=load(WICK/'native/after-cerulean-contact.json')['rosterAtSpawn']
    native,client,cases={},{},{}
    for marks in ('AB','BA'):
        for cyan,amber,t in SAMPLE:
            pair=[]
            for seat,mark in zip((cyan,amber),marks):
                key=seat+'-'+mark
                if key not in native:
                    bot=actor(bank[seat])
                    frames=[dict(tick=s[0],actor=dict(bot,x=s[1],y=s[2],z=s[3],yaw=s[19],
                            isMoving=s[6]>.01,grounded=s[9],torsoY=s[2]+1.21)) for s in paths[key][:237]]
                    native[key]=[s['actor'] for s in frames]
                    client[key]=page.evaluate(GAIT,frames)
                pair.append((native[key][t],client[key][t]))
            for (eye,_),(target,gait) in (pair,pair[::-1]):
                cam=dict(eye,yaw=atan2(target['x']-eye['x'],target['z']-eye['z']))
                for kind,bot in [('20Hz',gait),('native',{**gait,**target})]:
                    key=f"post/{marks}/{eye['id']}/{target['id']}/{kind}/{t}"
                    cases[key]=query(cam,bot,t)
    assert len(cases)==192
    return cases


def neighbours(page):
    records=read(HERE.parent/'routes/post.json.gz')
    paths=tracks()
    bank=load(WICK/'native/after-cerulean-contact.json')['rosterAtSpawn']
    cases,gait={},{}
    for row in records:
        marks=row['label'].split()[1]
        tick=row['tick']
        cyan,amber=(actor(row[team]) for team in ('cyan','amber'))
        clear=bool(row['duel']['cyanRecipient'])
        central=(cyan['id'],amber['id'],tick) in SAMPLE
        assert not central or not clear
        for eye,rival,mark in ((cyan,amber,marks[1]),(amber,cyan,marks[0])):
            track=rival['id']+'-'+mark
            sample=paths[track][tick]
            assert [rival[k] for k in ('x','y','z','yaw')]==[sample[i] for i in (1,2,3,19)]
            yaw=atan2(rival['x']-eye['x'],rival['z']-eye['z'])
            assert abs(yaw-row[eye['team']+'To'+rival['team'].title()]['aimYaw'])<1e-9
            for room in ('duel','occupied'):
                assert row[room][eye['team']+'Recipient']==(rival['id'] if clear else None)
                if central or room=='occupied' and not clear:
                    continue
                if track not in gait:
                    samples=[dict(tick=s[0],actor=dict(rival,x=s[1],y=s[2],z=s[3],yaw=s[19],
                              isMoving=s[6]>.01,grounded=s[9],torsoY=s[2]+1.21)) for s in paths[track][:243]]
                    gait[track]=page.evaluate(GAIT,samples)
                pose=gait[track][tick]
                for kind,bot in [('20Hz',pose),('native',{**pose,**rival})]:
                    q=query(dict(eye,yaw=yaw),bot,tick)
                    if room=='occupied':
                        q['actors']=[bot if k==rival['id'] else actor(p)
                                     for k,p in bank.items() if k!=eye['id']]
                        assert len(q['actors'])==15
                    group='hit' if clear else 'side'
                    cases[f"{group}/{room}/{marks}/{eye['id']}/{rival['id']}/{kind}/{tick}"]=q
    assert len(cases)==1168
    return cases


def important(k):
    return k.startswith(('open/','tie/','post/','hit/')) or extra_pair(k)


def measure(page,poses,tag,folder,name,out,ref):
    for mode in MODES_ALL:
        prepare(page,mode if mode!='canvas' else '800-off')
        if mode=='canvas':
            page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFTWARE)
        group=out if name=='equipped' else out.setdefault(name,{})
        rows=group[mode]=distinct(page,poses)
        store(folder/(tag+'.json.gz'),out)
        print(tag,name,mode,len(rows),flush=True)
        if ref and mode in ref and (name=='equipped' or mode in ref.get(name,{})):
            old=ref[mode] if name=='equipped' else ref[name][mode]
            for key in ('post/','open/'):
                subset=lambda data:{k:v for k,v in data.items() if k.startswith(key)}
                print(key,delta(subset(old),subset(rows)),flush=True)


def run(tag,url,full):
    dst=HERE if full else HERE/'trial'
    dst.mkdir(parents=True,exist_ok=True)
    raw=urlopen(url+SOURCE).read()
    base=read(BLUE/'after.json.gz')
    if tag!='after':
        assert sha256(raw).hexdigest()==base['source']
    patch=tag not in ('before','after')
    if patch:
        assert raw.count(b'return frame;')==1
        line=f'box(frame,blue,x-.163,1.891,z-.21,.{int(tag):03d},.168,.006);'
        raw=raw.replace(b'return frame;',line.encode()+b'\n  return frame;')
    ref=read(dst/'before.json.gz') if tag!='before' and (dst/'before.json.gz').exists() else None
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        if patch:
            page.route('**/fanlight.js*',lambda r:r.fulfill(body=raw,content_type='text/javascript'))
        page.goto(url+'/health')
        rev=page.evaluate(OPEN.replace('gyumri',WORLD))
        frame=page.evaluate("view.scene.meshes.find(m=>m.id==='fanlight-frame')")
        assert len(frame['faces'])==(298 if tag=='before' else 304)
        poses={**upright(page),**tests(page,full)}
        if not full:
            poses={k:v for k,v in poses.items() if k.startswith(('post/','open/'))}
        out=dict(revision=rev,chrome=browser.version,source=sha256(raw).hexdigest(),frame=frame)
        print(tag,rev[:12],len(poses),flush=True)
        if full:
            poses.update(neighbours(page))
            cases,labels,focus=roster(page)
            poses.update(focus)
            poses.update(crossings(page))
            out['wide']=sweep(page,cases,labels,None)
            if tag=='before':
                for mode in MODES_ORDER:
                    assert out['wide'][mode]['digest']==base['wide'][mode]['digest']
            elif ref:
                print(broad_report(ref,out),flush=True)
        out['poses']=sha256(encode(poses)).hexdigest()
        measure(page,poses,tag,dst,'equipped',out,ref)
        page.close()
        if full:
            page=browser.new_page()
            page.route('**/loadout-model.js*',lambda r:hook(r,'body'))
            page.goto(url+'/health')
            assert page.evaluate(OPEN.replace('gyumri',WORLD))==rev
            bare={k:q for k,q in poses.items() if important(k)}
            assert len(bare)==824
            measure(page,bare,tag,dst,'unarmed',out,ref)
            page.close()

def channels(name):
    # Return sample label and tick for a selected upright sight line.
    _,marks,observer,target,_,tick=name.split('/')
    cyan,amber=sorted((observer,target),reverse=True)
    return f'{cyan.upper()}/{amber.upper()} {marks}',int(tick)


def geometry(original,candidate,mm):
    before,after=original['frame'],candidate['frame']
    assert before['id']==after['id']=='fanlight-frame' and after['decoration']
    assert before['vertices']==after['vertices'][:-8] and before['faces']==after['faces'][:-6]
    assert len(before['faces'])==298 and all(f['material']=='hoistGlaze' for f in after['faces'][-6:])
    vertices=after['vertices'][-8:]
    bounds=extents(vertices)
    assert len(set(map(tuple,vertices)))==8 and all(c in r for v in vertices for c,r in zip(v,bounds))
    expected=[[6.387-mm/2000,6.387+mm/2000],[1.807,1.975],[-20.313,-20.307]]
    assert all(abs(x-y)<1e-10 for r,e in zip(bounds,expected) for x,y in zip(r,e))
    packed=extents([list(map(f32,v)) for v in vertices])
    free={(name,t) for name,t,_,_,shaft,rail in read(BLUE.parent/'routes/lines.json.gz')['contacts78']
          if not shaft and not rail}
    contacts=set()
    for row in read(HERE.parent/'routes/post.json.gz'):
        a,b=([row[s][k] for k in ('x','torsoY','z')] for s in ('cyan','amber'))
        exact=pass_through(a,b,bounds)
        assert bool(exact)==bool(pass_through(a,b,packed))
        if exact:
            assert all(row[room][side+'Recipient'] is None for side in ('cyan','amber')
                       for room in ('duel','occupied'))
            key=row['label'],row['tick']
            if key in free:
                contacts.add(key)
    keys={(f'{c.upper()}/{a.upper()} {marks}',t) for c,a,t in SAMPLE for marks in ('AB','BA')
          if (a!='a1' or mm>=16) and (t!=210 or mm>=18)}
    assert keys==contacts,sorted(keys^contacts)
    return contacts,bounds


def stats(left,right):
    report=delta(left,right)
    report.update(lostRGB=[k for k in left if left[k]['onBody'] and not right[k]['onBody']],
                  fewerRGB=sum(left[k]['onBody']>right[k]['onBody'] for k in left),
                  visibleAfter=sum(r['body']>0 for r in right.values()),
                  colourAfter=sum(r['onBody']>0 for r in right.values()),
                  minimumVisible=min((r['body'] for r in right.values() if r['body']),default=0))
    return report


def sections(a,b,contacts):
    def groups(rows):
        out={}
        for key,row in rows.items():
            section=key.split('/')[0]
            if section=='post':
                section='marked' if channels(key) in contacts else 'adjacent'
            if section=='near' and extra_pair(key):
                section='tie'
            if section.startswith('c8'):
                section='focus'
            if section in ('A','B'):
                section='north'
            out.setdefault(section,{})[key]=row
        return out
    result={}
    for m in MODES_ALL:
        left,right=groups(a[m]),groups(b[m])
        assert left.keys()==right.keys()
        result[m]={k:stats(left[k],right[k]) for k in left}
        result[m]['pilotArea']=stats(*({k:v for k,v in side[m].items() if k.startswith('post/')}
                                       for side in (a,b)))
        def main_case(data):
            return {k:v for k,v in data[m].items() if k.startswith('post/')
                    and channels(k)[0].startswith('C5/A8 ') and channels(k)[1] in TICKS}
        result[m]['c5a8']=stats(main_case(a),main_case(b))
    return result


def pilots():
    trial=HERE/'trial'
    base=read(trial/'before.json.gz')
    result={}
    for mm in WIDTHS:
        sample=read(trial/f'{mm}.json.gz')
        assert all(sample[k]==base[k] for k in ('revision','chrome','poses'))
        keys,bounds=geometry(base,sample,mm)
        report=sections(base,sample,keys)
        for m in MODES_ALL:
            assert report[m]['open']['changed']==0
            for k,s in report[m].items():
                assert s['total']==s['visible']==s['visibleAfter']==s['colourAfter']
        result[mm]=dict(bounds=bounds,marked=len(keys),equipped=report)
    return result


def combine(table):
    result={}
    for key in {k for rows in table.values() for k in rows}:
        sample=[(m,values[key]) for m,values in table.items() if key in values]
        fields=('total','visible','visibleAfter','colourAfter','changed','fewer','fewerRGB')
        counts={field:sum(v[field] for _,v in sample) for field in fields}
        counts['minimumVisible']=min(v['minimumVisible'] for _,v in sample)
        counts['worst']=min((*v['worst'],m) for m,v in sample if v['worst'])
        for field in ('lostRGB','disappeared'):
            counts[field]=[f'{m}/{k}' for m,v in sample for k in v[field]]
        result[key]=counts
    return result


def compare(a,b):
    assert a['poses']==b['poses'] and a['chrome']==b['chrome']
    room=load(HERE.parent/'routes/comparison.json')
    assert room['frame']['widthMm']==14 and room['supplement']['intended']==72
    assert room['post']['intended']==152 and room['post']['matchedLampBoth']==40
    keys,bounds=geometry(a,b,14)
    assert len(keys)==room['post']['newlyMarked']==44
    prev=read(BLUE/'after.json.gz')
    assert a['source']==prev['source'] and a['frame']==prev['frame']
    for stage,data in (('before',a),('after',b)):
        assert data['revision']==room['editions'][stage]['mapRevision']
        pilot=read(HERE/'trial'/('before.json.gz' if stage=='before' else '14.json.gz'))
        assert pilot['frame']==data['frame'] and pilot['revision']==a['revision']
        for m in MODES_ALL:
            assert len(data[m])==2940 and len(data['unarmed'][m])==824
            assert all(data[m][k]==v for k,v in pilot[m].items())
            if stage=='before':
                assert all(data[m][k]==v for k,v in prev[m].items())
                assert all(data['unarmed'][m][k]==v for k,v in prev['unarmed'][m].items())
                if m in MODES_ORDER:
                    assert data['wide'][m]['digest']==prev['wide'][m]['digest']
    report=dict(chrome=b['chrome'],before=a['revision'],after=b['revision'],bounds=bounds,
                pilots=pilots(),wide=broad_report(a,b),occupiedA3={},
                equipped=sections(a,b,keys),body=sections(a['unarmed'],b['unarmed'],keys))
    totals=report['totals']={name:combine(report[name]) for name in ('equipped','body')}
    for name in totals:
        for k,v in sorted(totals[name].items()):
            print(name,k,v['visible'],v['visibleAfter'],v['fewer'],v['worst'],v['disappeared'],v['lostRGB'])
    groups=dict(marked=176,adjacent=16,hit=304,tie=184,open=144,pilotArea=192,c5a8=136)
    for m in MODES_ALL:
        if m in MODES_ORDER:
            assert not report['wide'][m]['wide']['disappeared']
            assert not report['wide'][m]['equipment']['changed']
        assert a[m][A3]['bodyHash']==b[m][A3]['bodyHash']
        report['occupiedA3'][m]=b[m][A3]['body']
        for branch in ('equipped','body'):
            sizes=dict(groups)
            if branch=='equipped':
                sizes.update(side=864,near=792,focus=132,north=328)
            results=report[branch][m]
            assert sizes=={k:v['total'] for k,v in results.items()}
            for k,r in results.items():
                if k in groups:
                    assert r['visible']==r['visibleAfter']==r['colourAfter']==r['total'],(branch,m,k,r)
                assert not r['lostRGB'] and not r['disappeared'],(branch,m,k,r)
    return report


def seal(verify):
    result=compare(*[read(HERE/(stage+'.json.gz')) for stage in ('before','after')])
    path=HERE/'comparison.json'
    payload=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
    if verify:
        assert load(path)==json.loads(payload)
    else:
        path.write_bytes(payload)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['before','after','pilot','seal','verify',*map(str,WIDTHS)])
    ap.add_argument('--url')
    ap.add_argument('--full',action='store_true')
    args=ap.parse_args()
    if args.stage=='after' and not args.full:
        ap.error('Use --full for the served release')
    if args.stage not in ('before','after','seal') and args.full:
        ap.error('Run isolated gauges without --full')
    if args.stage in ('seal','verify'):
        seal(args.stage=='verify')
        raise SystemExit
    for tag in (['before',*map(str,WIDTHS)] if args.stage=='pilot' else [args.stage]):
        run(tag,args.url or 'http://127.0.0.1:'+('7240' if tag=='after' else '5081'),args.full)
