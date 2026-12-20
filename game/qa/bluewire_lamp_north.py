"""A private post-release north bar trial. Never imported by the production comparison."""
from bluewire_lamp import (HERE, WICK, OPEN, SOURCE, MODES_ALL, SOFTWARE, WORLD,
                           segment, read, load, prepare, roster, sweep, distinct, store)
from lampline_check import actor, GAIT, query
from playwright.sync_api import sync_playwright
from urllib.request import urlopen
from hashlib import sha256
from math import atan2
import argparse
import json

OUT=HERE/'trial'


def crossings(page):
    # Use the original room waypoints and sample the game gait on the same clock.
    bank=load(WICK/'native/after-cerulean-contact.json')['rosterAtSpawn']
    records=read(WICK/'native/after-cerulean-tracks.json.gz')
    gaps={(name,t) for name,t,_,_,old,frame in read(WICK.parent/'fanlight/routes/after-lines.json.gz')['contacts78'] if not old and not frame}
    cases={}
    for mark,other in ('AB','BA'):
        poles={}
        for name,goal in [('c6',mark),('a6',other),('a8',other)]:
            samples=next(s['samples'] for s in records['paths'] if s['name']==name+'-'+goal)
            native=[]
            for t,x,y,z,*rest in samples[:435]:
                assert t==len(native)
                native.append(dict(actor(bank[name]),x=x,y=y,z=z,yaw=rest[15],torsoY=y+1.21,
                                   grounded=rest[5],isMoving=rest[2]>.01))
            gait=page.evaluate(GAIT,[dict(tick=i,actor=p) for i,p in enumerate(native)])
            poles[name]=(native,gait)
        for peer in ('a6','a8'):
            for t in range(397,435):
                pos=lambda n:poles[n][0][t]
                xyz=lambda s:(s['x'],s['torsoY'],s['z'])
                hits=[segment(xyz(pos('c6')),xyz(pos(peer)),(6.55,1.21,-19.89,.408,h,.006))
                      for h in (.002,.004,.008)]
                if not any(hits) or (f'C6/{peer.upper()} {mark}{other}',t) not in gaps:
                    continue
                assert all(hits)
                for observer,rival in [('c6',peer),(peer,'c6')]:
                    a,b=pos(observer),pos(rival)
                    cam=dict(a,yaw=atan2(b['x']-a['x'],b['z']-a['z']))
                    remote=poles[rival][1][t]
                    for kind,body in [('20Hz',remote),('native',{**remote,**b})]:
                        cases[f'{mark}/{observer}/{rival}/{kind}/{t}']=query(cam,body,t)
    assert len(cases)==328,len(cases)
    return cases


def run(url,mm,wide):
    out={}
    pub=read(HERE/'after/checks.json.gz')
    text=urlopen(url+SOURCE).read().decode()
    assert sha256(text.encode()).hexdigest()==pub['source']
    OUT.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        if mm:
            text=text.replace('return frame;',f'box(frame,blue,x,1.21,z+.21,.408,{mm/1000},.006);\n  return frame;')
            page.route('**/fanlight.js*',lambda r:r.fulfill(body=text,content_type='text/javascript'))
        page.goto(url+'/health')
        out['revision']=page.evaluate(OPEN.replace('gyumri',WORLD))
        assert out['revision']==pub['revision']
        assert page.evaluate("view.scene.meshes.find(m=>m.id==='fanlight-frame').faces.length")==286+6*bool(mm)
        cases,labels,poses=roster(page)
        extra=crossings(page)
        out['posesSha256']=sha256(json.dumps(extra,sort_keys=True).encode()).hexdigest()
        out['sourceSha256']=sha256(text.encode()).hexdigest()
        if wide:
            out['wide']=sweep(page,cases,labels,None)
        for mode in MODES_ALL:
            prepare(page,mode if mode!='canvas' else '800-off')
            if mode=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFTWARE)
            rows=distinct(page,{**poses,**extra})
            controls={k:rows[k] for k in poses}
            new={k:rows[k] for k in extra}
            if not mm:
                assert controls==pub['focus'][mode]
            out[mode]=dict(focus=controls,extra=new)
            print(mode,len(controls),len(new),'A3',rows['c8A-a6B/c8/occupied/a3/28']['body'],flush=True)
            store(OUT/f'band-{mm}mm.json.gz',out)



def delta(left,right):
    assert left.keys()==right.keys()
    keys=[k for k in left if left[k]['body']]
    return dict(total=len(left),visible=len(keys),
        changed=sum(left[k]['bodyHash']!=right[k]['bodyHash'] for k in left),
        fewer=sum(left[k]['body']>right[k]['body'] for k in keys),
        disappeared=[k for k in keys if not right[k]['body']],
        worst=min((round(right[k]['body']/left[k]['body'],5),k,left[k]['body'],right[k]['body'])
                  for k in keys) if keys else None)


def seal():
    from bluewire_lamp import ROOT, MODES_ORDER, aim_result
    baseline=read(OUT/'band-0mm.json.gz')
    pub=read(HERE/'after/checks.json.gz')
    old=read(WICK/'motion/pairs.json.gz')
    updates=read(ROOT/'fanlight/edges/wide-changes.json.gz')
    tracks={r['name']:r['samples'] for r in read(WICK/'native/after-cerulean-tracks.json.gz')['paths']}
    direct={(r['label'],r['tick']):r for r in read(HERE.parent/'routes/direct.json.gz')}
    expected=set()
    for label,t,_ in load(HERE.parent/'routes/isolated-north.json')['samples']:
        actual=direct[label,t]
        marks=label.split()[1]
        for team,bank in zip(('cyan','amber'),marks):
            rider=actual[team]
            point=tracks[rider['id']+'-'+bank][t]
            assert [point[i] for i in (1,2,3,19)]==[rider[k] for k in ('x','y','z','yaw')]
            assert all(actual[room][team+'Recipient'] is None for room in ('occupied','duel'))
            peer=actual['amber' if team=='cyan' else 'cyan']['id']
            for kind in ('20Hz','native'):
                expected.add(f"{marks[0]}/{rider['id']}/{peer}/{kind}/{t}")
    assert len(expected)==328 and baseline['canvas']['extra'].keys()==expected
    states={}
    for mm in [2,4,8]:
        file=OUT/f'band-{mm}mm.json.gz'
        trial=read(file)
        assert baseline['posesSha256']==trial['posesSha256']
        assert trial['revision']==pub['revision']==baseline['revision']
        result=states[mm]={}
        for mode in MODES_ALL:
            prior,new=baseline[mode],trial[mode]
            assert prior['extra'].keys()==expected and prior['focus']==pub['focus'][mode]
            item=result[mode]={'extra':delta(prior['extra'],new['extra']),'focus':delta(prior['focus'],new['focus'])}
            key='c8A-a6B/c8/occupied/a3/28'
            row=new['focus'][key]
            item['a3']=[row['body'],row['bodyHash']==prior['focus'][key]['bodyHash']]
            if mode in MODES_ORDER and 'wide' in trial:
                source=old[mode]
                control={k:updates[mode].get(k,s['before']) for k,s in source.items()}
                a={**control,**pub['wide'][mode]['changed']}
                b={**control,**trial['wide'][mode]['changed']}
                item['wide']=delta(a,b)
                only=lambda rows:{k:r for k,r in rows.items() if aim_result(k,source[k]['label'])}
                item['confirmed']=delta(only(a),only(b))
            print(mm,mode,item['extra'],item['a3'],item.get('wide',''))
    (OUT/'comparison.json').write_bytes((json.dumps(states,indent=2)+'\n').encode())


def views(url):
    import base64,io
    from PIL import Image, ImageChops
    from fanlight_views import OPEN as ART, LOAD, DRAW, pictures
    pos=pictures()['return']
    text=urlopen(url+SOURCE).read().decode()
    sizes=[(360,204),(960,540)]
    reference={}
    comparisons={}
    sheet=Image.new('RGB',(1280,512))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for col,mm in enumerate([0,2,4,8]):
            p=browser.new_page(viewport={'width':960,'height':540})
            if mm:
                code=text.replace('return frame;',f'box(frame,blue,x,1.21,z+.21,.408,{mm/1000},.006);\n  return frame;')
                p.route('**/fanlight.js*',lambda r:r.fulfill(body=code,content_type='text/javascript'))
            p.goto(url+'/health')
            p.evaluate(ART)
            revision=p.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
            assert revision==read(HERE/'after/checks.json.gz')['revision']
            for w,h in sizes:
                p.evaluate("([w,h])=>{view.canvas.style.cssText='display:block;width:'+w+'px;height:'+h+'px'}",[w,h])
                for mode in ['webgl','canvas']:
                    tag=f'{mode}-{w}'
                    raw=base64.b64decode(p.evaluate(DRAW,dict(p=pos,mode=mode)))
                    image=Image.open(io.BytesIO(raw)).convert('RGB')
                    assert image.size==(w,h)
                    l,t,ww,hh=(w//2-32,h//2-1,64,24) if w==360 else (w//2-80,h//2+2,160,60)
                    crop=image.crop((l,t,l+ww,t+hh)).resize((320,120),Image.Resampling.NEAREST)
                    sheet.paste(crop,(320*col,128*(sizes.index((w,h))*2+(mode=='canvas'))))
                    if not mm:
                        reference[tag]=image
                        continue
                    diff=ImageChops.difference(image,reference[tag])
                    r,g,b=diff.split()
                    hist=ImageChops.lighter(r,ImageChops.lighter(g,b)).histogram()
                    comparisons.setdefault(tag,{})[mm]=dict(box=diff.getbbox(),changed=sum(hist[1:]),
                              over16=sum(hist[17:]),peak=max(i for i,x in enumerate(hist) if x))
                    print(tag,mm,comparisons[tag][mm],flush=True)
            p.close()
    sheet.save(OUT/'return.png')
    (OUT/'views.json').write_bytes((json.dumps(dict(pose=pos,review=comparisons),indent=2)+'\n').encode())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mm',choices=('0','2','4','8','seal','views'))
    p.add_argument('--url',default='http://127.0.0.1:7221')
    p.add_argument('--wide',action='store_true')
    args=p.parse_args()
    if args.mm=='views':
        views(args.url)
    elif args.mm=='seal':
        seal()
    else:
        run(args.url,int(args.mm),args.wide)
